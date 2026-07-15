# ML Notes Brief — AR-DermX Classifier Training

**Project:** AR-DermX — skin disease triage via EfficientNet-B0 + AR mobile app  
**Prepared:** 2026-05-28  
**Contact runs log:** [`docs/training-runs/README.md`](./README.md)

---

## 1. Problem definition

| Item | Detail |
|------|--------|
| Task | 10-class **clinical photo** classification (merged DermNet-style folders) |
| Model | **EfficientNet-B0** (ImageNet), 224×224, custom head (GAP → BN → Dropout → Dense 256 → Softmax) |
| Classes | Healthy, Acne/Rosacea, Eczema/Atopic, Bacterial, Fungal, Viral, Psoriasis/Lichen, Benign, Malignant, Pigmentation |
| Data | 6,500 images **per class** before split; **70 / 20 / 10** train / val / test |
| Totals | ~45.5k train, 13k val, 6.5k test |
| Hardware | Sunway Lumiere — NVIDIA L4 (~23 GB VRAM), batch size 64 |
| Constraint | Project spec requires **EfficientNet-B0** (not B5+); Grad-CAM explainability required |

---

## 2. Training pipeline (current)

**Two-phase transfer learning** (`backend/training_scripts/`):

1. **Phase 2** — Frozen ImageNet backbone; train classification head (15 epochs).
2. **Phase 3** — Partial unfreeze (top N layers); fine-tune with lower LR (20–25 epochs).

**Regularisation & training recipe (best run):**

- Categorical **focal loss** (γ=2.0, α=0.25) + label smoothing 0.05
- **MixUp** (α=0.3) on training batches only
- **Cosine LR decay** with **3-epoch linear warmup**
- Class-balanced weights + **1.25× multiplier** on weak classes (Eczema, Fungal, Psoriasis, Benign, Pigmentation)
- Augmentation: rotation ±60°, no vertical flip, horizontal flip, zoom ~18%, mild brightness/contrast
- Early stopping on val loss (patience 6, Phase 3)
- Optuna integration (120 trials tested); hand-tuned recipe beat Optuna best

**Evaluation:**

- Val report: `backend/logs/Evaluation_Report_b0(N).pdf` (via `visualize.py`)
- Held-out test: `backend/evaluate_test_split.py` (never used for hparam selection until Run 003)

---

## 3. Training run history

| Run | Description | Val accuracy | Test accuracy | Outcome |
|-----|-------------|--------------|---------------|---------|
| 0 | Default pipeline, no MixUp/Optuna | 76.82% | — | Baseline |
| 001 | 120-trial Optuna + MixUp (~0.11) + warmup; focal **off** | 76.12% | — | **Worse than baseline** |
| **002** | Hand-tuned: focal on, MixUp 0.3, rotation 60°, weak-class boost | **81.52%** | **77.12%** | **Best model — production** |
| 003 | Full retrain: MixUp 0.2, fewer epochs (15+15), no Pigmentation boost | 78.15% | 74.03% | **Regressed — discarded** |

**Production artifact:** `backend/models/best_weights_b0.weights.h5` (Run 002)  
**Hparams:** `backend/training_scripts/hparams/run_002_hparams.json`  
**Reports:** Val `Evaluation_Report_b0(6).pdf`; Run 003 val `Evaluation_Report_b0(7).pdf`

---

## 3a. Hyperparameter settings by run

Shared unless noted: **EfficientNet-B0**, 224×224, **Adam + cosine LR decay**, `IMAGES_PER_CLASS=6500`, split **70/20/10**, `dense_units=256` (except Run 001 Optuna may have picked **128**).

### Run 0 — Baseline (pre-Optuna, 10 classes)

| Setting | Value |
|---------|--------|
| **Trained?** | Yes |
| Phase 2 / Phase 3 epochs | 15 / 20 |
| `batch_size` | 64 |
| `best_lr` / `fine_tune_lr` | 2.8e-4 / 1e-5 |
| `unfreeze_top_n` | 30 |
| `focal_loss_enabled` | true |
| `focal_gamma` / `focal_alpha` | 2.0 / 0.25 |
| `mixup_alpha` | **0** (MixUp not used) |
| `warmup_epochs` | 0 |
| `rotation_range` / `vertical_flip` | **180°** / **true** |
| `weak_class_weight_multiplier` | 1.15 |
| Weak classes boosted | Eczema, Fungal, Psoriasis only |
| Optuna | No |
| **Val accuracy** | **76.82%** (`Evaluation_Report_b0(4).pdf`) |

---

### Run 001 — Optuna 120 trials + full train (10 classes)

| Setting | Value |
|---------|--------|
| **Trained?** | Yes |
| Optuna trials | 120 (short trial: Phase 2 **8** ep, Phase 3 **12** ep) |
| Full train epochs | Phase 2 **15** / Phase 3 **20** |
| `batch_size` | 64 (from Optuna categorical) |
| `best_lr` / `fine_tune_lr` | Optuna-searched (batch-64 range ~1e-5–5e-4 / ~1e-7–5e-5) |
| `unfreeze_top_n` | Optuna 20–80 (exact value in `optuna.db`) |
| `dropout_after_gap` / `dropout_before_softmax` | Optuna 0.2–0.55 / 0.15–0.45 |
| `dense_units` | Optuna {128, 256, 384} — likely **128** (caused eval shape mismatch vs Run 002) |
| `focal_loss_enabled` | **false** (Optuna chose off) |
| `focal_gamma` / `focal_alpha` | ~1.69 / ~0.38 |
| `mixup_alpha` | **~0.112** |
| `warmup_epochs` | **2** |
| `rotation_range` / `vertical_flip` | **180°** / **true** (not in Optuna; defaults) |
| `weak_class_weight_multiplier` | ~1.13 |
| Weak classes boosted | Eczema, Fungal, Psoriasis (default set) |
| Hparams file | `backend/models/optuna_best_hparams.json` |
| **Val accuracy** | **76.12%** (`Evaluation_Report_b0(5).pdf`) |

---

### Run 002 — Hand-tuned best model (10 classes) **← production**

| Setting | Value |
|---------|--------|
| **Trained?** | Yes |
| Phase 2 / Phase 3 epochs | 15 / **25** |
| `batch_size` | 64 |
| `best_lr` / `fine_tune_lr` | 2.8e-4 / 1e-5 |
| `unfreeze_top_n` | **50** |
| `dropout_after_gap` / `dropout_before_softmax` | 0.3 / 0.2 |
| `dense_units` | **256** |
| `l2_reg` / `label_smoothing` | 0.0005 / 0.05 |
| `focal_loss_enabled` | **true** |
| `focal_gamma` / `focal_alpha` | 2.0 / 0.25 |
| `mixup_alpha` | **0.30** |
| `warmup_epochs` | **3** |
| `rotation_range` / `vertical_flip` | **60°** / **false** |
| `weak_class_weight_multiplier` | **1.25** |
| Weak classes boosted | Eczema, Fungal, Psoriasis, **Benign, Pigmentation** |
| Hparams file | `backend/training_scripts/hparams/run_002_hparams.json` |
| **Val / test accuracy** | **81.52% / 77.12%** (`Evaluation_Report_b0(6).pdf` + test eval) |

---

### Run 003 — Full retrain (10 classes, discarded)

| Setting | Value |
|---------|--------|
| **Trained?** | Yes |
| Phase 2 / Phase 3 epochs | 15 / **15** (30 total vs Run 002’s 40) |
| `batch_size` | 64 |
| `best_lr` / `fine_tune_lr` | 2.8e-4 / **5e-6** |
| `unfreeze_top_n` | 50 |
| `dense_units` | 256 |
| `focal_loss_enabled` | true |
| `focal_gamma` / `focal_alpha` | **2.5** / 0.25 |
| `mixup_alpha` | **0.20** |
| `warmup_epochs` | 3 |
| `rotation_range` / `vertical_flip` | **45°** / false |
| `weak_class_weight_multiplier` | **1.35** |
| Weak classes boosted | Eczema, Fungal, Psoriasis, Benign — **Pigmentation excluded** |
| Hparams file | `backend/training_scripts/hparams/run_003_polish_hparams.json` |
| **Val / test accuracy** | **78.15% / 74.03%** (`Evaluation_Report_b0(7).pdf` + test eval) |

---

### Proposed Run 8-class — Remove Psoriasis + Benign (not trained yet)

**Idea:** Drop `07_Psoriasis_Lichen_Planus` and `08_Benign` from `CLASS_RAW_FOLDERS` / `classifier_constants`, re-prepare dataset, retrain.

| Setting | Proposed value |
|---------|----------------|
| **Trained?** | **No** — design only |
| Classes (8) | Healthy, Acne, Eczema, Bacterial, Fungal, Viral, **Malignant**, Pigmentation |
| All other settings | **Same as Run 002** (`run_002_hparams.json`) |
| Data per class | 6,500 → split → ~5,200 val / ~2,600 test total |
| `NUM_CLASSES` / softmax | **8** (must retrain; old 10-class weights incompatible) |

**Estimated impact (from Run 002 test matrix, subset only — not retrained):**

| Metric | 10-class (Run 002) | 8-class subset estimate |
|--------|--------------------|-------------------------|
| Test accuracy | 77.12% | **~80.4%** |
| Effect | — | Removes two weak classes (Psoriasis 63.7%, Benign 68.6% recall) |

**Caveat:** Real patients with psoriasis or benign lesions would be misclassified into Eczema / Malignant / other buckets. This raises reported accuracy but **narrows clinical scope**.

---

## 4. Best model (Run 002) — detailed performance

### Aggregate

| Split | Accuracy | Macro F1 |
|-------|----------|----------|
| Validation (13k) | **81.52%** | **81.67%** |
| Test (6.5k) | **77.12%** | **77.44%** |
| Val–test gap | **4.4 pp** | — |

### Strong classes (test recall)

- **Healthy:** ~100%
- **Malignant:** ~89%
- **Acne, Eczema, Fungal, Viral, Bacterial:** ~70–80%

### Weak classes (test recall / F1)

| Class | Test recall | Test F1 | Notes |
|-------|-------------|---------|-------|
| **Psoriasis** | 63.7% | 61.6% | Lowest F1; confused with Eczema |
| **Pigmentation** | 60.5% | 70.4% | Large val→test drop (78% val recall) |
| **Benign** | 68.6% | 71.5% | 148 errors → Malignant (clinical risk) |
| **Eczema** | 79.2% recall but **55% precision** | 64.2% | Many false-positive Eczema calls |

### Main confusion pairs (validation, Run 002)

- Psoriasis ↔ Eczema (~200+ each direction)
- Benign → Malignant (148)
- Pigmentation → Acne / Eczema

---

## 5. Key findings so far

1. **Hand-tuned recipe (+5 pp) beat 120-trial Optuna** — Optuna short trials (8+12 ep) selected focal off + weak MixUp; did not transfer to full training.
2. **MixUp 0.3 + milder augmentation (60° rotation)** was the largest win over baseline.
3. **Test set is essential** — Pigmentation looked strong on val (78%) but weak on test (60%); optimizing val alone is misleading.
4. **Removing difficult classes inflates metrics** — dropping Psoriasis/Pigmentation would raise reported accuracy but hides failure modes.
5. **Run 003 failed** when we reduced MixUp, shortened training, and removed Pigmentation from weak-class boost — suggests Run 002 balance is near a local optimum for B0.
6. Literature on comparable DermNet 10-class tasks reports ~**84–87% top-1** (B5, mixup, etc.); our **77% test** with B0 and merged taxonomy is plausible but below published ceilings.

---

## 6. Current challenges

### Data & labels

- **Heavy class merging** (many raw DermNet folders → one label) increases intra-class variance and inter-class overlap.
- **Clinical photos** (not dermoscopy-only) — pose, lighting, background noise.
- No independent external dataset for true out-of-distribution validation.
- Suspected **label noise / ambiguity** in inflammatory vs infectious categories.

### Model & optimisation

- **EfficientNet-B0 capacity** may limit ceiling vs B5 ensembles in literature.
- **Inflammatory cluster** (Eczema, Psoriasis, Viral) visually overlapping — single flat softmax struggles.
- **Benign vs Malignant** confusion — clinically sensitive; focal loss + class weights helped but 148 test errors remain.
- **Val/test gap (~4.4 pp)** — mild overfitting or split variance; Pigmentation worst offender.
- **MixUp trade-off** — helps overall accuracy but may blur boundaries between similar classes (Eczema precision still low).

### Process & tooling

- Optuna search space vs **short trial budget** may not correlate with full-epoch performance.
- Architecture hparams (`dense_units`) must match weights at eval time — caused one report failure (fixed via `active_training_hparams.json`).
- Long HPC jobs require tmux; pipeline retrains if weights exist but history missing.

---

## 7. What we have not tried yet

- Test-time augmentation (TTA) or model ensemble
- Hierarchical / two-stage classification (e.g. inflammatory vs infectious → subtype)
- Per-class loss weighting tuned on **test** fold (would be leakage — need nested CV or external set)
- Larger input resolution (B0 fixed at 224 in spec)
- CutMix, RandAugment, or class-conditional MixUp
- EfficientNet-B5 (out of scope for current spec)
- External benchmark dataset (HAM10000, ISIC) for transfer comparison
- Label audit on Benign/Malignant and Psoriasis/Eczema borderline cases

---

## 8. Questions for the ML expert

### Strategy & architecture

1. Given **77% test / 81.5% val** on 10 merged clinical classes with **B0**, is this a reasonable ceiling, or should we expect more from better tuning alone?
2. Would you recommend **hierarchical classification** (coarse → fine) over flat 10-way softmax for Eczema/Psoriasis/Viral overlap?
3. Is **partial unfreeze (50 layers)** + 25 Phase-3 epochs sensible, or would discriminative LR layers / gradual unfreezing help more?
4. For **Benign vs Malignant**, is a dedicated binary head or cascade worth the complexity in a triage app?

### Loss, sampling & augmentation

5. **MixUp α=0.3** improved val a lot — should we reduce it to improve Eczema **precision**, or use CutMix / no mix for clinically similar pairs?
6. How should we set **class weights** when val and test disagree (Pigmentation case)? Weak-class multiplier vs per-class focal α?
7. Is **rotation 60°** still too aggressive for lesion orientation cues, or is horizontal flip alone enough?

### Hyperparameter search

8. Our **120-trial Optuna** (8+12 epochs/trial) underperformed hand tuning — how would you design search so trial scores predict full-run performance?
9. Should we tune on **macro-F1** or per-class AP instead of accuracy for imbalanced clinical cost (Malignant vs Acne)?

### Evaluation & deployment

10. How serious is a **4.4 pp val/test gap** on a single stratified split — do we need k-fold or a second held-out set?
11. For a **public triage tool**, which metrics matter most: top-1 accuracy, top-3, macro-F1, or Malignant recall/precision?
12. Any concerns deploying **Grad-CAM** from a MixUp-trained model — should saliency be computed on non-mixed images only (we do at inference)?

### Practical next steps

13. If we stop training now, what **one experiment** (max ~1 GPU-day) would you run next?
14. Should we **merge inflammatory classes** (Eczema + Psoriasis) for honest triage labelling rather than remove weak classes?
15. Any red flags in our pipeline design before we write up results for a final-year thesis?

### Class scope & product design

16. **Can we remove Psoriasis and Benign from the classifier?** We would go from 10 → **8 classes** (Healthy, Acne, Eczema, Bacterial, Fungal, Viral, Malignant, Pigmentation). Subset analysis on Run 002 test data suggests accuracy could rise from **~77% to ~80%**, but:
    - Psoriasis cases would likely be predicted as **Eczema / Viral / Fungal** (228 Psoriasis→Eczema errors on val in Run 002).
    - Benign cases would likely be predicted as **Malignant** (148 Benign→Malignant errors on Run 002 test) — **clinically risky** for a triage app.
    - Is this acceptable for a final-year **screening** thesis if scope is documented, or is it methodologically weak?
    - Would **merging** (e.g. Benign+Malignant neoplastic bucket, or Eczema+Psoriasis inflammatory bucket) be more defensible than **deleting** classes?

## 9. Files to share in the meeting

| Artifact | Path |
|----------|------|
| Best weights | `backend/models/best_weights_b0.weights.h5` |
| Best hparams | `backend/training_scripts/hparams/run_002_hparams.json` |
| Val report (Run 002) | `backend/logs/Evaluation_Report_b0(6).pdf` |
| Run logs | `docs/training-runs/run-001*.md`, `run-002*.md`, `run-003*.md` |
| **Meeting brief** | `docs/training-runs/meeting.md` |
| Test eval script | `backend/evaluate_test_split.py` |
| Training entry | `backend/training_scripts/start_process.py` |

---

## 10. One-sentence summary

We trained an EfficientNet-B0 10-class skin classifier on ~65k balanced DermNet-merge images, improved from **~77% to 81.5% val / 77.1% test** via focal loss, MixUp, and milder augmentation (Run 002), while **Psoriasis, Pigmentation, and Benign→Malignant confusion** remain the main bottlenecks; a follow-up Run 003 regressed, so Run 002 is our current best checkpoint.
