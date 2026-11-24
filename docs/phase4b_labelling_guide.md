# Phase 4b — correct car-part labels on 200 CarDD close-ups

**Why:** the part model learned from whole-car photos and often fails on close-ups (it called a rear fender "windshield" and a windscreen "hood"). 200 corrected close-ups teach it the customer's view.

**Time needed:** about 1–2 minutes per photo → 4–6 hours in total (can be split over days).

## Steps
1. Make the pre-labels (Claude can run this): `python -m src.training.prelabel_parts_on_cardd --n 200`
   → `data/processed/parts_on_cardd/` (photos + the model's guesses).
2. Open **CVAT** (free: app.cvat.ai, or local). Create a task with the 10 labels in this order:
   `bumper, door, hood, trunk_tailgate, headlight, tail_light, windshield, back_glass, mirror, wheel`.
   Upload the photos, then *Actions → Upload annotations → Ultralytics YOLO Segmentation 1.0* with the `labels/` folder zipped together with `data.yaml`.
   (CarDD licence: keep the CVAT task **private**; do not share it.)
3. For each photo: fix wrong names, adjust outlines, delete wrong shapes, draw missing parts.
   - Label **every visible part**, even partly visible ones.
   - Parts outside the 10 groups (fender, roof, pillar, side skirt): leave unlabelled.
4. Export *Ultralytics YOLO Segmentation 1.0* → put the zip in `data/processed/parts_on_cardd_corrected/`.
5. Claude merges it into `yolo_parts/train` and retrains the part model (~$1.5 on Modal).

Only CarDD **train** photos are used, so the damage model's val/test stay clean.
