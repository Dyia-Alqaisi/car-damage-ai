# Technical design — phases 3 to 7

Status: **v2** — v1 by Claude, reviewed by Codex (`review_round1_codex.md`); section 9 lists what changed and what was rejected. Decisions fixed by Dyia: severity = size rule checked against real bills; parts merged into 10 price groups; train on CarDD now; GPU = Modal.

## 0. Overall pipeline (one customer photo)

```
photo ─► [M1 CNN photo check] ─ not a damaged car? → reject with reason
            │ ok
            ├─► [M2 damage segmenter]  → damage masks (6 types)
            └─► [M3 part segmenter]    → part masks (10 groups)
                         │
                 [assign each damage to the part it overlaps most]
                         │
                 [severity = damage mask area / part mask area]
                         │
                 [price engine: repair/replace rules + price tables] → JD range
```

## 1. Data preparation (`src/training/prepare_yolo.py`)

| Dataset | Output | Details |
|---|---|---|
| CarDD | YOLO-seg, 6 classes | masks (cropped to box) → full-image binary mask → `cv2.findContours` → polygons (all outer contours of one instance, holes ignored, tiny fragments < 0.01% dropped, `approxPolyDP` ε=0.002·perimeter). Split = `cardd_split.csv` (stratified 80/10/10). |
| Car parts | YOLO-seg, 10 classes | relabel 23→10 groups (`PART_GROUPS`), drop `object`; split = `carparts_split.csv` (by original photo, 0 leakage). Empty-label photos kept as background. |
| CNN set | image folders + multi-label CSV | positives: CarDD photos (labels = damage types present); negatives: (a) one copy of each car-parts original, (b) **crops of CarDD photos with no damage inside** (same camera/domain → stops the model learning "which dataset" instead of "damage"). Same split IDs as above. |

Sanity check after conversion: draw converted polygons back on 20 images and compare with source masks (IoU > 0.9).

## 2. M1 — CNN photo check + baseline (phase 3)

- **Model:** EfficientNet-B0 (torchvision, ImageNet weights), transfer learning: 3 epochs head only, then full fine-tune with lower LR (AdamW, cosine schedule, label smoothing 0.05), input 384×384, augment: random resized crop (0.6–1), flip, colour jitter.
- **Task:** multi-label, 6 sigmoid outputs (one per damage type). "Damaged car" = max probability ≥ threshold (threshold chosen on validation for 95% recall — missing a damage is worse than a false alarm).
- **Why multi-label:** a photo has 2.2 damages on average; single-label would be wrong.
- **Loss:** BCE with `pos_weight` from class frequencies (imbalance 11×).
- **Reported:** per-class AUC, F1; gate precision/recall; Grad-CAM on a few images to check the model looks at the damage, not the background.
- **Role:** (1) gate in production, (2) baseline to compare with M2 at image level.

## 3. M2 — damage segmenter (phase 4)

- **Model:** YOLO26m-seg (Ultralytics 8.4.218), COCO-pretrained.
- **Training:** imgsz **1024** (EDA: 25% of cracks are "small" at 640), epochs 120, patience 25, SGD auto/AdamW auto (Ultralytics `optimizer=auto`), seed 42, deterministic, cosine LR, `close_mosaic=15`.
- **Augmentation:** mosaic 1.0 (moves damage away from the centre — EDA showed centre bias), translate 0.2, scale 0.5, fliplr 0.5, degrees 0 (cars are upright), HSV default, copy-paste 0.1 (helps rare classes).
- **Ablation (for the report):** (a) YOLO26m-seg @640, (b) YOLO11m-seg @1024. Same split, same epochs.
- **Model selection:** best mask mAP50-95 on **val**. Test set used **once** at the end.

## 4. M3 — part segmenter (phase 4)

- **Model:** YOLO26m-seg, imgsz 640 (all photos are 640²), 10 classes, epochs 100, patience 20.
- **Augmentation:** degrees 0 and flipud 0 (photos are already rotated/flipped by Roboflow), fliplr 0.5 (safe: left/right merged), mosaic 1.0.
- **Domain-gap check:** run on 50 CarDD val photos, inspect by eye + count how often the damage overlaps no part. If > 30% → label parts on ~200 CarDD photos (phase 4b).

## 5. Severity + price (phase 5) — `src/pricing/`

- Damage→part: part with the largest `overlap(damage, part) / area(damage)`; if < 0.2 → part = "unknown".
- `ratio = area(damage ∩ part) / area(part)`. Thresholds (config `pricing/severity.yaml`): minor < 10%, moderate 10–40%, severe > 40%. Glass shatter / lamp broken / tire flat: severity not used (always replace).
- No part found (close-up): fall back to damage area % of photo with separate thresholds, flag `low_confidence`.
- Several damages on one part → one line per part: worst severity, replace beats repair.
- Cost per line: repair = hours × rate + paint; replace = part price + fitting + paint (if rule says). Output a range (low/high). Real prices come from garage tables; **until filled, a clearly marked demo table is used and every result carries `prices_are_demo: true`.**

## 6. Evaluation (phase 6)

| Model | Metrics |
|---|---|
| M1 | per-class AUC/F1, gate recall/precision, confusion, Grad-CAM |
| M2, M3 | box + mask mAP50 and mAP50-95, per class; confusion matrix; PR curves; speed (ms/image) |
| Pipeline | on CarDD test: part assignment by eye (50 images), severity distribution, cost distribution; later: MAE in JD vs real bills |

## 7. Backend (phase 7) — `backend/`

- FastAPI, SQLAlchemy (SQLite for development, PostgreSQL-ready), JWT login, roles `customer` / `insurer`.
- `POST /api/v1/claims` (photos + car class + accident date) → runs pipeline → stores claim → returns result JSON.
- `GET /api/v1/claims`, `GET /api/v1/claims/{id}`, `PATCH /api/v1/claims/{id}` (insurer: approve / reject / send to expert), `GET /api/v1/claims/{id}/report.pdf`.
- Fraud flags (simple, explainable): same photo used in another claim (perceptual hash), photo EXIF date after/long before accident date, total cost far above the car-class norm.
- Models loaded once at start-up (ONNX or `.pt`), behind an `Assessor` interface; a `FakeAssessor` is used in tests so the API can be built before the models finish.
- Privacy: plate/face blur on upload, EXIF stripped before storage, files stored outside the web root.

## 8. Engineering rules

- All settings in `configs/*.yaml`, versioned in git; every training run logs config, seed, git commit, metrics.
- Unit tests (`pytest`) for conversion, severity, pricing, API.
- CarDD images and weights trained on them never go to GitHub.

## 9. Review round 1 (Codex) — decisions

**Accepted (overrides sections above):**

| # | Change |
|---|---|
| 1 | A damage is assigned to **every** part instance that holds ≥ 15% of its area (not only the largest). |
| 2 | Part **instances** stay separate after merging classes: two damaged doors = two bill lines. Per part: union of all damage masks → one ratio. |
| 3 | Damage outside the 10 groups (fender, roof, pillar…) or with no part → `unsupported_part` → **expert review**, no automatic price. |
| 4 | Severity thresholds are **per damage type**, stored in `pricing/severity.yaml`, marked provisional; tuned on validation, later on real bills. No photo-area fallback for pricing (only for display). |
| 5 | CNN: no random crops (they can cut out the damage); resize + mild affine/colour only. Negative crops from CarDD must be ≥ 64 px away from any damage box and are checked by eye (sample of 50). `pos_weight` from **image-level** counts. Runs in **shadow mode** (logs, never blocks) until checked on Jordanian photos. |
| 6 | "Not a car" check = M3 finds no car part with confidence ≥ 0.4 (no reliable non-car negative set for the CNN). |
| 7 | Leakage audit with image fingerprints → 4 CarDD twins fixed, car parts clean (`reports/data_report.md`). CarDD split **frozen** from now on. |
| 8 | M2 augmentation: `copy_paste=0`, `scale=0.3`, mosaic kept (centre bias) with `close_mosaic=20`; `mask_ratio=2` (finer training masks for thin cracks). |
| 9 | Price tables get optional `make, model, year_from, year_to, part_quality` columns; `car_class` stays the fallback. |
| 10 | Backend: upload limits, claim-level authorisation, idempotency key, model + pricing version stored on every claim, audit log of status changes. Fraud signals are labelled "review signals", never "fraud". |
| 11 | Evaluation adds: small-damage recall, false positives on intact cars (car-parts val photos), and — when Jordanian data exists — cost MAE, interval coverage, abstention rate. |

**Not adopted (with reason):**

| Suggestion | Reason |
|---|---|
| Mask R-CNN baseline | Detectron2 setup + GPU cost too high for the budget; ablations YOLO26 vs YOLO11 and 640 vs 1024 give the comparison instead. Can add later. |
| Verified intact-car / non-car negative sets for the CNN | No licensed source available now; mitigated by shadow mode + M3 "no car part" check. Add Jordanian intact-car photos when collected. |
| Evaluate parts on unaugmented originals | The un-augmented copy can't be identified from file names; evaluation uses the leakage-free split instead. |
