# Data report — EDA results (phase 2)

Full analysis with code and charts: [notebooks/01_cardd_eda.ipynb](../notebooks/01_cardd_eda.ipynb) and [notebooks/02_carparts_eda.ipynb](../notebooks/02_carparts_eda.ipynb). Updated 24 Nov 2026.

## Dataset 1: CarDD — the damage finder

| | |
|---|---|
| Photos | 2,816 (official training part, Hugging Face copy) |
| Damages | 6,211 — 2.2 per photo (1 to 13) |
| Labels | class + box + exact mask for every damage |
| Photo size | mostly 1000 × 667 px |
| Quality | 0 broken files, 0 duplicates, 0 unlabelled photos, 19 tiny boxes |

| Class | Damages | % of photos | Median size (% of photo) | "Small" at 640 px |
|---|---|---|---|---|
| scratch | 2,560 | 54% | 5.4% | 2% |
| dent | 1,806 | 44% | 8.3% | 3% |
| crack | 651 | 15% | 1.0% | **25%** |
| lamp broken | 494 | 17% | 18.6% | 0% |
| glass shatter | 475 | 17% | 66.8% | 0% |
| tire flat | 225 | 8% | 36.5% | 0% |

**Findings → actions**

| Finding | Action |
|---|---|
| 11× more scratches than flat tires | report scores per class; augmentation for rare classes |
| 25% of cracks are "small" at 640 px (12% at 1024 px) | train at 1024 px |
| Damages sit in the centre of the photo | shift / crop / mosaic augmentation, so edges also work |
| Dents and scratches often together (52% of dent photos have a scratch); 65% of broken-lamp photos also have a dent | expect dent/scratch confusion; price engine adds several items per accident |
| Thin damages fill little of their box (crack mask = 26% of box) | measure severity with the **mask**, not the box |

**Split:** own stratified 80/10/10 → train 2,251 · val 282 · test 283 photos, every class ≈ 80/10/10. Saved in `data/processed/cardd_split.csv`. Replace with the official split when the licence arrives.

## Dataset 2: Car parts — the part finder

| | |
|---|---|
| Files | 3,833 (train 3,156 · val 401 · test 276), all 640 × 640 |
| **Original photos** | **only 585** — each copied 3–8 times with rotation/flip (Roboflow augmentation) |
| Parts labelled | 20,374 polygons, 23 types |
| Quality | 0 broken files; 135 photos with no parts; 12 "object" labels |

**Most important finding — data leakage:** 96% of the official test photos (264 of 276) and 98% of val photos are copies of photos in train. A model scored on that test set would look much better than it really is. → New split by **original photo**: 80/10/10, 0 leaks, saved in `data/processed/carparts_split.csv`.

**Merged into 10 price groups** (left/right/front/back don't change the repair type): headlight 4,066 · door 3,667 · bumper 2,848 · tail light 2,434 · hood 2,080 · windshield 2,062 · back glass 1,058 · mirror 996 · wheel 877 · trunk/tailgate 274. Imbalance drops from 31× to 15×.

**Domain gap:** car-parts photos show the whole car (median 5 parts per photo); CarDD photos are close-ups. → Test the part finder on CarDD photos early in phase 4; if weak, label parts on ~200 CarDD photos.

## Still to collect (Dyia)

| What | Status | Guide |
|---|---|---|
| CarDD official licence | email sent 24 Nov 2026, waiting for reply | `docs/cardd_license_request.md` |
| Jordanian test photos (100–300) | not started | `data/jordan/HOW_TO_TAKE_PHOTOS.md` |
| Garage prices (3–5 garages) | not started | `pricing/garage_questionnaire_ar.md` |
| Real repair bills (20–30) | not started | `data/jordan/consent_log.csv` |

## Leakage audit (24 Nov 2026, after Codex review)

`src/data/leakage_audit.py` compares 64-bit image fingerprints (normal + mirrored) across splits.
- Car parts (clean split): **0** near-duplicate pairs across splits.
- CarDD: 8 candidate pairs; checked by eye → **4 real twins** (mirrored / recoloured copies of the same photo): 000131↔001605, 002415↔002926, 002748↔002756, 001377↔003094. Both twins moved to train. Final split: train 2,255 · val 280 · test 281.
