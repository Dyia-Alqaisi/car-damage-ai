# Data report — phase 2

Made by `src/data/explore.py` on 24 Nov 2026. Numbers in `data_summary.json`, charts in `figures/`.

## Dataset 1: CarDD (damage finder)

| | |
|---|---|
| Photos | 2,816 (Hugging Face copy = official training split) |
| Damages labelled | 6,211 (2.2 per photo on average) |
| Labels | box + exact shape (mask) for every damage |
| Typical photo size | 1000 × 667 px |

| Damage | Count | Median size (% of photo) |
|---|---|---|
| scratch | 2,560 | 5.4% |
| dent | 1,806 | 8.3% |
| crack | 651 | 1.0% |
| lamp broken | 494 | 18.6% |
| glass shatter | 475 | 66.8% |
| tire flat | 225 | 36.5% |

**What this means for training**
- **Unbalanced:** 11× more scratches than flat tires. The model will be weaker on rare types → use class weights / extra augmentation, and report per-class scores.
- **Cracks are tiny** (1% of the photo). Train at a bigger image size (e.g. 1024 px), not the default 640.
- **Glass shatter and flat tires are big and easy**; scratches vs dents often overlap on the same spot → expect confusion between them.

Charts: `cardd_class_counts.png`, `cardd_damage_size.png`, `cardd_damages_per_photo.png`, `cardd_examples.png` (research use only — do not publish CarDD photos).

## Dataset 2: Car parts (part finder)

| | |
|---|---|
| Photos | 3,833 (train 3,156 · val 401 · test 276) |
| Parts labelled | 20,374, as exact shapes |
| Part types | 23 |

Most common: front light 3,088 · hood 2,080 · windscreen 2,062 · front bumper 1,978. Rare: tailgate 101, trunk 173.

**What this means for training**
- **Mixed names:** "front_door" and also "front_left_door" / "front_right_door". For pricing, left/right doesn't change the price → merge into ~12 groups (bumper, door, hood, trunk, light, glass, mirror, wheel…). Drop "object" (12 labels).
- **Photos already rotated/flipped** by the uploader (pre-augmented) → turn off rotation augmentation to avoid over-rotating.
- **Different view:** these photos show the whole car; CarDD photos are close-ups. The part finder may be weak on close-ups. Check this early in phase 4; if weak, label parts on ~200 CarDD photos.

## Still to collect (Dyia)

| What | Status | Guide |
|---|---|---|
| CarDD official licence | email ready, not sent | `docs/cardd_license_request.md` |
| Jordanian test photos (100–300) | not started | `data/jordan/HOW_TO_TAKE_PHOTOS.md` |
| Garage prices (3–5 garages) | not started | `pricing/garage_questionnaire_ar.md` |
| Real repair bills (20–30) | not started | `data/jordan/consent_log.csv` |
