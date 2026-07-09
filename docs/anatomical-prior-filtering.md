# Anatomical Prior Filtering (Approach 1)

Clinical triage feature that applies **Bayesian body-zone priors** to Run 004 softmax outputs **without retraining** the EfficientNet-B0 classifier. This addresses anatomically implausible top predictions (for example, fungal ringworm dominating facial scans where acne, rosacea, or atopic dermatitis are far more likely).

**Status:** Implemented (June 2026) — backend, API, iOS post-capture picker, Grad-CAM, and scan persistence metadata.

Related: [`image-verification-instruction.md`](image-verification-instruction.md) · [`mobile-ios-unity-integration.md`](mobile-ios-unity-integration.md) · [`TODO-list.md`](TODO-list.md)

---

## Problem

Run 004 achieves **~97% test accuracy** on held-out DermNet clinical photos, but live phone/AR captures can show:

- **Domain shift** — consumer lighting, distance, and JPEG compression differ from training images.
- **Missing anatomical context** — the CNN sees pixels only; it does not know whether the lesion is on the face, trunk, or legs.
- **Low-confidence spreads** — when the model is uncertain, several classes compete and anatomically unlikely labels can win.

Field observation: **Fungal Ringworm** was frequently returned as the top label regardless of body site. Anatomical priors correct this at the application layer while preserving the frozen Run 004 weights.

---

## Design (Approach 1)

| Principle | Detail |
|-----------|--------|
| Model unchanged | `run004.weights.h5` and inference graph are not modified. |
| Post-softmax adjustment | `posterior_i ∝ softmax_i × prior_i`, then renormalised to a valid distribution. |
| Soft priors | Boosts ~1.1–1.3; suppressions ~0.4–0.8. Image evidence still dominates. |
| Melanoma safety | Class **10** (Melanoma / skin cancer / nevi / moles) is **never suppressed** on any body part. |
| Audit trail | API returns both `raw_predicted_label` (pre-prior) and adjusted `predicted_label`. |

Approaches **not** used in this release:

- **Approach 2** — Multi-input Keras model (image + one-hot body part) requires HPC retraining and body-site labels on training data.
- **Approach 3** — Mixture-of-experts per body zone quadruples memory and fragments the dataset.

See supervisor rationale in [`supervisor-progress-report.md`](supervisor-progress-report.md) (Week 6, 8–25 Jun 2026).

---

## Body-part zones

| `body_part` value | Display name | Clinical intent |
|-------------------|--------------|-----------------|
| `face` | Face | Favour acne/rosacea, atopic; disfavour ringworm, cellulitis on face |
| `scalp` | Scalp | Favour psoriasis/lichen, atopic |
| `trunk` | Trunk | Favour psoriasis, ringworm (tinea corporis), urticaria |
| `arms_hands` | Arms / Hands | Favour ringworm, psoriasis, atopic |
| `legs_feet` | Legs / Feet | Favour ringworm (tinea pedis), cellulitis, psoriasis |
| `groin` | Groin | Favour STDs, ringworm (tinea cruris), scabies |
| `unspecified` | Not sure | No prior applied (raw softmax renormalised only) |

Prior matrix: `backend/app/ml/anatomical_priors.py` (`_ZONE_PRIOR_OVERRIDES`). Tune from production logs comparing `raw_predicted_label` vs adjusted results.

---

## End-to-end flow

### Static capture (anatomical priors applied)

> **iOS app (Jul 2026):** `ScanFeatureFlags.isBodyPartSelectionEnabled` is **`false`** — the picker is skipped and uploads omit `body_part` (raw model only). `BodyPartSelectionView` and prior logic remain in source for re-enable.

```text
Unity AR Capturing → JPEG to Swift
       ↓
User selects body part (BodyPartSelectionView)
       ↓
POST /api/v1/scans/verify  (multipart: image + body_part)
       ↓
EfficientNet-B0 inference → raw softmax (10 classes)
       ↓
apply_anatomical_prior(raw_probs, body_part)
       ↓
Top-3 adjusted predictions + low-confidence flag (threshold 45%)
       ↓
Grad-CAM on adjusted top class → gradcam_image_base64
       ↓
iOS ScanResultView: original image, Grad-CAM overlay, diagnosis, top-3, warning
```

Authenticated uploads persist `body_part` and `scan_mode=static_capture` on `scan_records`.

### Live AR Scan (raw model only — no priors)

For supervisor demonstrations of Run 004 **without** body-zone context, Unity **Live AR Scan** polls verify every ~2 s with **image only** (no `body_part`). The API returns identical raw and adjusted fields when priors are not applied.

**Two-stage live overlay (Jul 2026):**

1. **YOLO** (`train_tight/weights/best.pt`) — localizes a region; returns normalized box coordinates on the 224×224 frame.
2. **EfficientNet-B0** — crops each YOLO box, resizes to 224×224, and classifies **what is inside the box**. `detections[].label` and `confidence (%)` are classifier outputs on the crop (not YOLO class-head labels).

The Unity status line shows the **full-frame** raw classifier (`Full image: …`). The orange overlay shows the **in-box** classifier (`In box: …`). **Stop & Save** persists the session best via `POST /api/v1/scans/live-session` (`scan_mode=live_ar`, no image file). See [`LIVE_SCAN.md`](../mobile-ios/UnityProject/Assets/AR-DermX/LIVE_SCAN.md).

---

## API contract

### Request

`POST /api/v1/scans/verify` — `multipart/form-data`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `image` | file | Yes | JPEG/PNG skin scan |
| `body_part` | string | No | One of the zone values above; omit or `unspecified` for no prior |

### Response (key fields)

| Field | Description |
|-------|-------------|
| `predicted_label` + `confidence (%)` | Top class **after** anatomical prior |
| `raw_predicted_label` + `raw confidence (%)` | Top class from **raw** softmax (may differ from adjusted) |
| `body_part` | Echo of request zone |
| `anatomical_prior_applied` | `true` when a zone other than `unspecified` was used |
| `low_confidence` | `true` when top adjusted confidence &lt; 45% — advise professional review |
| `top_predictions` | Up to 3 `{ label, confidence (%) }` after prior adjustment |
| `gradcam_image_base64` | JPEG overlay (base64, no data-URL prefix) when heatmap is non-empty |
| `heatmap_summary` | `{ shape, min_value, max_value, mean_value }` for the saliency map |
| `detections[]` | **Live AR only** (`X-Live-Scan-Poll: 1`): YOLO box coords + EfficientNet label/confidence on each crop |

### Live AR `detections[]` (two-stage)

When `live_poll=true` (header `X-Live-Scan-Poll: 1`), the response may include:

```json
"detections": [
  {
    "label": "Healthy",
    "confidence (%)": 71.2,
    "x_center": 0.52,
    "y_center": 0.48,
    "width": 0.35,
    "height": 0.28
  }
]
```

- **Box geometry** — from YOLO on the full 224×224 frame (display-clamped server-side).
- **`label` / `confidence (%)`** — from EfficientNet-B0 on the **cropped region** (raw softmax, no anatomical prior).
- Grad-CAM is **not** generated on live polls (YOLO + crop classify instead).

### Example (cURL)

```bash
curl -X POST "http://localhost:8000/api/v1/scans/verify" \
  -F "image=@assets/sample_scans/sample_scan_02(P).png" \
  -F "body_part=trunk"
```

---

## Grad-CAM (explainability)

Implemented in `backend/app/ml/gradcam.py`:

- Target layer: EfficientNet-B0 spatial output (`top_activation`, 7×7×1280).
- Gradients: pre-softmax **logits** (not softmax) via a shared forward pass — avoids zero gradients and Keras nested-layer wiring issues.
- Overlay: JET colormap blended 55/45 on the 224×224 RGB scan; returned as `gradcam_image_base64`.

iOS displays **Original scan** and **Grad-CAM explainability** in `ScanResultView`. Swift decodes `gradcam_image_base64` with implicit `CodingKeys` under `convertFromSnakeCase` (explicit `= "gradcam_image_base64"` breaks decoding).

---

## Source files

| Area | Path |
|------|------|
| Prior matrix + adjustment | `backend/app/ml/anatomical_priors.py` |
| Verify orchestration | `backend/app/services/scan_verification_service.py` |
| API schema | `backend/app/schemas/scan.py` |
| Endpoint | `backend/app/api/v1/scan.py` |
| Grad-CAM | `backend/app/ml/gradcam.py` |
| DB column | `scan_records.body_part` (`backend/app/db/models.py`, `init_db.py` migration helper) |
| iOS body-part picker | `mobile-ios/NativeApp/ARDermX/Features/Scan/BodyPartSelectionView.swift` |
| iOS models | `mobile-ios/NativeApp/ARDermX/Models/ScanModels.swift` |
| iOS upload | `mobile-ios/NativeApp/ARDermX/Networking/APIClient.swift` (`fields` on multipart) |

---

## Verification checklist

1. Backend running with `run004.weights.h5` and `model_ready: true`.
2. `POST /scans/verify` with `body_part=face` vs `legs_feet` — `anatomical_prior_applied: true`, adjusted confidence differs from raw when priors shift mass.
3. `gradcam_image_base64` non-null and `heatmap_summary.max_value > 0`.
4. iOS: rebuild **ARDermX-Unity**, run new scan. When `ScanFeatureFlags.isBodyPartSelectionEnabled` is `true`, confirm body-part picker → result with Grad-CAM and low-confidence banner when appropriate. When `false` (default), upload is raw model only.
5. Unity build: use prebuilt `UnityFramework` via `./scripts/build-unity-framework.sh`; run scheme **ARDermX-Unity** (do not rebuild `UnityFramework` inside workspace — see integration doc).

---

## Future work

- [ ] Calibrate prior multipliers from logged production pairs (`raw_predicted_label`, `predicted_label`, `body_part`).
- [ ] Expose anatomical prior + Grad-CAM on **frontend-web** scan UI (mobile-first today).
- [ ] Persist Grad-CAM JPEG to `visualization_records` (paths only in MySQL).
- [ ] Approach 2 multi-input retrain when body-site-labelled training data exists (Run 006+).
- [ ] Mobile capture fine-tuning dataset to reduce domain shift (complements priors, does not replace them).
