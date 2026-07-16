# Image Verification Instruction (Postman Desktop)

This guide validates AR-DermX image verification by uploading sample scan files from `assets/sample_scans` to the backend API, including **anatomical prior filtering** and **Grad-CAM explainability**.

Full feature reference: [`anatomical-prior-filtering.md`](anatomical-prior-filtering.md)

## 1) Prerequisites (must pass first)

- Backend API running at `http://localhost:8000`
- MySQL running and reachable (API startup runs DB init before serving requests)
- **Classifier weights** on disk: `backend/models/run004.weights.h5` (default; see `H5_WEIGHTS_FILE` in `backend/.env`)
- Endpoint available:
  - `POST /api/v1/scans/verify`
- Sample images available in:
  - `assets/sample_scans/`

Filenames use shorthand tags, e.g. `sample_scan_02(P).png` — **(P)** ≈ psoriasis/lichen group (class 07 in Run 004). Labels returned by the API match `SKIN_CLASS_LABELS` in `backend/app/ml/classifier_constants.py` (10 triage classes).

### Preflight check (recommended)

Before opening Postman, verify backend health from terminal:

```bash
curl http://localhost:8000/api/v1/health
curl http://localhost:8000/api/v1/health/db
```

Expected:
- `health` returns HTTP `200`
- `health/db` returns HTTP `200` with `"database": "reachable"`

If either fails, fix backend/database first; `scans/verify` will fail until these pass.

## 2) Create / Reuse Postman Environment

Use your existing local environment (recommended):

- `baseUrl` = `http://localhost:8000`

## 3) Create the request in Postman Desktop

1. In Postman Desktop, create a request named **Scan Verify (Image Upload)**.
2. Method: `POST`
3. URL: `{{baseUrl}}/api/v1/scans/verify`
4. Open **Body** -> select **form-data**.
5. Add rows:
   - Key: `image` | Type: **File** | Value: choose a file from `assets/sample_scans/`
   - Key: `body_part` | Type: **Text** | Value: e.g. `face`, `trunk`, `legs_feet` (optional — omit for no prior)
6. Do **not** manually add a `Content-Type` header (Postman sets multipart boundary automatically).
7. **Authorization is optional.** Without a Bearer token the model still runs (home demo / anonymous Postman). The web home demo deliberately uses a tokenless client method even for signed-in visitors, so its bundled samples are not persisted. With a valid JWT and without `X-Live-Scan-Poll`, a normal user upload is persisted to history. See [`api-contract.md`](api-contract.md).
8. Click **Send**.

### Valid `body_part` values

`face` · `scalp` · `trunk` · `arms_hands` · `legs_feet` · `groin` · omit or `unspecified` for raw softmax only

## 4) Expected Response

Successful response returns HTTP `200` with JSON (representative example):

```json
{
  "status": "ok",
  "filename": "sample_scan_02(P).png",
  "predicted_label": "Acne and Rosacea",
  "confidence (%)": 38.512,
  "raw confidence (%)": 42.180,
  "model_ready": true,
  "preprocessing": "BGR decode -> RGB -> resize 224x224 -> float32 [0,255] -> keras EfficientNet preprocess_input",
  "body_part": "face",
  "anatomical_prior_applied": true,
  "raw_predicted_label": "Fungal Ringworm",
  "low_confidence": false,
  "triage_level": "green",
  "clinical_advice": "Monitor symptoms. Seek professional review if the condition worsens or does not improve.",
  "top_predictions": [
    { "label": "Acne and Rosacea", "confidence (%)": 38.512 },
    { "label": "Atopic Dermatitis", "confidence (%)": 22.410 },
    { "label": "Fungal Ringworm", "confidence (%)": 18.905 }
  ],
  "heatmap_summary": {
    "shape": [224, 224],
    "min_value": 0.0,
    "max_value": 1.0,
    "mean_value": 0.142
  },
  "gradcam_image_base64": "<base64 JPEG string, no data-URL prefix>"
}
```

`predicted_label` + `confidence (%)` are the **adjusted** top class after anatomical prior (when `body_part` is set). `raw_predicted_label` + `raw confidence (%)` are the **raw** model top class before prior — they can name a different disease when priors shift the ranking.

### Notes on model behaviour

- `confidence (%)` is the top **adjusted** softmax probability on a **0–100** scale (after body-part prior when selected).
- `raw confidence (%)` is the top **raw** softmax probability on a **0–100** scale (matches `raw_predicted_label`). When no body part is selected, it equals `confidence (%)`.
- `anatomical_prior_applied: true` when `body_part` is a recognised zone (not `unspecified`).
- `low_confidence: true` when top adjusted confidence &lt; **45%** — triage should advise professional review.
- `model_ready: false` and `predicted_label: "unloaded"` mean weights failed to load. Place **`run004.weights.h5`** under `backend/models/`, set `.env`, restart Uvicorn.
- `gradcam_image_base64: null` with `heatmap_summary.max_value: 0` means Grad-CAM failed (check server logs). Non-null base64 indicates a working overlay.
- `triage_level` is `red`, `orange`, or `green`; `clinical_advice` supplies FR-06 user-facing guidance for the predicted class.
- Blurry or under-exposed web uploads may return HTTP **422** before inference (`ImageQualityService`).
- Images larger than the configured upload cap (default **10 MiB**, `MAX_SCAN_UPLOAD_BYTES`) return HTTP **413**.
- Burst traffic above the per-IP rolling limits returns HTTP **429** with `Retry-After` (see [`api-contract.md`](api-contract.md)).
- Compare `body_part=face` vs `body_part=legs_feet` on the same image to see prior shift (ringworm typically gains mass on legs, loses on face).

## 5) Postman Test Script (Optional)

Paste into the request **Tests** tab:

```javascript
pm.test("HTTP status is 200", function () {
  pm.response.to.have.status(200);
});

pm.test("Response is JSON", function () {
  pm.response.to.be.json;
});

const body = pm.response.json();

pm.test("status is ok", function () {
  pm.expect(body.status).to.eql("ok");
});

pm.test("filename exists", function () {
  pm.expect(body.filename).to.be.a("string").and.not.empty;
});

pm.test("confidence (%) is between 0 and 100", function () {
  const confidence = body["confidence (%)"] ?? body.confidence;
  pm.expect(confidence).to.be.at.least(0);
  pm.expect(confidence).to.be.at.most(100);
});

pm.test("raw confidence (%) is between 0 and 100", function () {
  const rawConfidence = body["raw confidence (%)"] ?? body.raw_confidence;
  pm.expect(rawConfidence).to.be.at.least(0);
  pm.expect(rawConfidence).to.be.at.most(100);
});

pm.test("model is ready for inference", function () {
  pm.expect(body.model_ready).to.eql(true);
});

pm.test("anatomical prior fields present", function () {
  pm.expect(body).to.have.property("body_part");
  pm.expect(body).to.have.property("anatomical_prior_applied");
  pm.expect(body).to.have.property("raw_predicted_label");
  pm.expect(body).to.have.property("raw confidence (%)");
  pm.expect(body).to.have.property("low_confidence");
  pm.expect(body.top_predictions).to.be.an("array");
});

pm.test("heatmap summary has valid shape", function () {
  pm.expect(body.heatmap_summary.shape).to.have.length(2);
  pm.expect(body.heatmap_summary.shape[0]).to.eql(224);
  pm.expect(body.heatmap_summary.shape[1]).to.eql(224);
});

pm.test("Grad-CAM generated when model ready", function () {
  if (body.model_ready && body.heatmap_summary.max_value > 0) {
    pm.expect(body.gradcam_image_base64).to.be.a("string").and.not.empty;
  }
});
```

## 6) Quick cURL Alternative

From project root (with anatomical prior):

```bash
curl -X POST "http://localhost:8000/api/v1/scans/verify" \
  -F "image=@assets/sample_scans/sample_scan_02(P).png" \
  -F "body_part=trunk"
```

Without body part (raw softmax only):

```bash
curl -X POST "http://localhost:8000/api/v1/scans/verify" \
  -F "image=@assets/sample_scans/sample_scan_02(P).png"
```

## 7) Common failures and exact fixes

- `400 Upload must be an image file`:
  - `image` field not set to File type in Postman.
- `422 Unprocessable Entity`:
  - missing form-data key `image`, wrong key name, or Body not set to `form-data`.
- `400 Uploaded image is empty`:
  - selected file is empty or invalid.
- `400 Unable to decode uploaded image`:
  - unsupported or corrupted image format.
- `ECONNREFUSED`:
  - backend server not running or wrong `baseUrl`.
- `503` or startup crash before requests:
  - MySQL not running / DB connection failed; fix DB and retry preflight health checks.
- `gradcam_image_base64` always null with `model_ready: true`:
  - check Uvicorn logs for Grad-CAM exceptions; confirm TensorFlow loads and weights match Run 004 architecture.

## 8) Live AR session save (Unity Stop & Save)

Used by the iOS **Live AR Scan** path — not a multipart image upload. JWT is required to persist (`saved: true`); without auth the route returns HTTP 200 with `saved: false`.

```bash
curl -X POST "http://localhost:8000/api/v1/scans/live-session" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "predicted_label": "Acne and Rosacea",
    "confidence_percent": 88.5,
    "mode": "live_ar",
    "session_frame_count": 8
  }'
```

Response includes `scan_id` and `scan_mode: "live_ar"`. No image or Grad-CAM is stored for live sessions in the current release. See [`LIVE_SCAN.md`](../mobile-ios/UnityProject/Assets/AR-DermX/LIVE_SCAN.md).

## 9) Live AR verify poll (`verify-raw` + YOLO + crop classify)

Used by Unity **Live AR Scan** every ~2 s. Raw JPEG body (not multipart). No `body_part`. Requires `YOLO_DETECTION_ENABLED=true` for non-empty `detections[]`.

```bash
curl -X POST "http://localhost:8000/api/v1/scans/verify-raw" \
  -H "X-Live-Scan-Poll: 1" \
  -H "X-Upload-Filename: live-frame.jpg" \
  -H "Content-Type: image/jpeg" \
  --data-binary "@assets/sample_scans/sample_scan_02(P).png"
```

Representative response fields:

```json
{
  "raw_predicted_label": "Healthy",
  "raw confidence (%)": 73.1,
  "detections": [
    {
      "label": "Healthy",
      "confidence (%)": 68.4,
      "x_center": 0.51,
      "y_center": 0.47,
      "width": 0.40,
      "height": 0.32
    }
  ],
  "gradcam_image_base64": null
}
```

- `raw_predicted_label` / `raw confidence (%)` — **full-frame** EfficientNet (status line on device).
- `detections[]` — YOLO box + **EfficientNet on crop** (`label` / `confidence (%)` are not YOLO class-head outputs).
- `gradcam_image_base64` is `null` on live polls by design.

Smoke test: `python backend/scripts/yolo_live_smoke_test.py`
