# Mu'ayin · مُعاين — AI car-damage inspection for motor insurance

**Photograph the damage. Get a repair estimate.** A customer uploads photos of a damaged car; three AI models
find the damage and the damaged part; a rule-based price engine turns that into *repair or replace* and a
cost range in Jordanian dinars; a person at the insurer reviews the evidence and decides.

Internship final project at **TJDEED Technology** (Amman), by **Dyia Alqaisi**, built with Claude and Codex as AI pair-engineers.

| | |
|---|---|
| 🌐 **Live demo** | https://dyiaalqaisi99--muayin.us-east.modal.run — sign-in required (demo accounts on request). First visit after idle takes ~30–60 s to wake up. |
| 🎬 **Demo video** | [Watch the 2-minute demo](https://drive.google.com/file/d/11qF4tMD89bKdGFq8MVzGbBJ_Kf12uDvx/view?usp=sharing) — real crash photos, a real miss, and the human review |
| 📊 **Model results** | [`reports/model_results.md`](reports/model_results.md) |
| 🗺️ **Project plan** | [`docs/planning/PROJECT_PLAN.md`](docs/planning/PROJECT_PLAN.md) |

![Mu'ayin landing page: a 3D point-cloud car with one outlined damage](docs/screenshots/landing_en.jpg)

| Number 1 on the car is line 1 of the estimate | Full Arabic (RTL) interface |
|---|---|
| ![Estimate scene](docs/screenshots/estimate_story_en.jpg) | ![Arabic landing page](docs/screenshots/landing_ar.jpg) |

---

## How it works

```
 photos ─► M1 CNN photo check ──► is there damage? (shadow mode)
        ├► M2 damage segmenter ─► dent · scratch · crack · glass · lamp · tyre  (outline per damage)
        └► M3 part segmenter ───► bumper · door · hood · … (outline per part)
                    │
                    ▼
     severity = how much of the part the damage covers ─► repair or replace (written rules)
                    │
                    ▼
     price engine (part + labour + paint tables) ─► JOD range per line ─► insurer approves / rejects / sends an assessor
```

**The app** (React + FastAPI), in English and Arabic, on phone and desktop:

- **Customer:** a 3-step claim (photos with a shot guide → car details → check), real upload progress, then an evidence
  viewer where every damage is outlined and numbered, and number *N* on the photo is line *N* of the estimate.
- **Insurer:** a claims queue with filters, search and referral reasons; the same evidence; a decision (approve, reject
  or send an assessor) that always needs a written note. The AI never approves or rejects anything itself.
- PDF report per claim, review signals (e.g. a photo seen in another claim) shown as notes for a person, never as "fraud".

## Results (held-out test set)

| Model | What it does | Test result |
|---|---|---|
| M1 EfficientNet-B0 | which damage types are in the photo | mean AUC **0.961**; damaged-vs-clean AUC 1.000 |
| M2 YOLO26m-seg @640 | outlines each damage (6 types) | mask mAP50 **0.710** (glass 0.92, tyre 0.86, lamp 0.75; dent/scratch/crack are harder) |
| M3 YOLO26m-seg @640 | outlines car parts (23 classes) | mask mAP50 **0.878** |

Models were chosen on the validation split only; the test split was used once. Full tables, per-class numbers and
the 640-vs-1024 decision: [`reports/model_results.md`](reports/model_results.md).

## Honest limits

- **Trained on public research photos (CarDD)**, not Jordanian cars or roads. It works on many photos and fails on
  others; real accident photos from an insurer partner are the most important next step.
- **Prices are demonstration values** until real garage prices are collected — every estimate is labelled *DEMO*.
- It sees **visible surface damage only**, not hidden or mechanical damage. Dents, scratches and cracks are the weakest classes.
- The part model finds no part in about a third of close-up photos; those lines go to a human assessor.

## Next steps

1. A partnership with an insurer for real (anonymised) claim photos and repair bills.
2. Jordanian garage prices for parts, labour and paint ([`pricing/garage_questionnaire_ar.md`](pricing/garage_questionnaire_ar.md)).
3. Retrain and re-validate on Jordanian photos; then integration with TJDEED systems (ITSM ticket, UiPath).

---

## Project map

```
car-damage-ai/
├── frontend/      React + Vite + TypeScript app (3D landing in three.js) — see frontend/README_FRONTEND.md
├── backend/       FastAPI API: login, claims, photos, decisions, PDF — see backend/README.md
├── src/
│   ├── data/        download, load, blur plates/faces, leakage audit
│   ├── training/    data preparation + GPU training on Modal
│   ├── pipeline/    runs the 3 models on a photo (RealAssessor)
│   ├── pricing/     severity → repair/replace → JOD range
│   └── evaluation/  metrics → reports/model_results.md
├── pricing/       price tables and repair rules (CSV)
├── notebooks/     step-by-step EDA of both datasets (saved without outputs)
├── reports/       data report, model results, figures
├── deploy/        Modal deployment (live) and a ready Hugging Face Space — see deploy/README.md
├── docs/          design, reviews, planning, presentation slides, privacy
├── scripts/       dev backend launcher, screenshot tool for every screen
└── tests/         pytest
```

Not in the repository: datasets, trained weights, claim photos and passwords (licences and privacy).

## Run it locally

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python scripts\dev_backend.py          # API on :8000 (needs trained weights in runs/)
npm --prefix frontend install
npm --prefix frontend run dev                          # app on :5173
```

Tests: `.venv\Scripts\python -m pytest tests -q --basetemp=.pytest_tmp`. Deployment: [`deploy/README.md`](deploy/README.md).

## Data and licences

- **CarDD** — Wang, Li & Wu, *IEEE T-ITS* 2023. Research use; commercial use needs permission from PIC Lab, USTC.
  CarDD photos and the weights trained on them are not published here.
- **carparts-seg** — Ultralytics / Roboflow Universe.
- **Ultralytics YOLO** is AGPL-3.0: fine for this research prototype; a commercial product needs an Ultralytics licence or another model.
- Privacy: Jordanian photos are blurred (plates, faces) and stripped of GPS before any use — [`docs/privacy.md`](docs/privacy.md).
