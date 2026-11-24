# Car Damage AI — تقييم أضرار السيارات

Tajdeed internship, final project A. A customer uploads photos of a damaged car, the AI finds the damage and the damaged part, and a price engine estimates the repair cost in Jordanian dinars.

Visual plan: https://claude.ai/artifact/RQP4m24byyAsrbSd5nGZXB

## Project map

```
car-damage-ai/
├── README.md                  ← you are here
├── requirements.txt           ← Python packages
│
├── docs/                      ← paperwork
│   ├── privacy.md               PDPL rules we follow
│   └── cardd_license_request.md email + form to get the official CarDD
│
├── data/                      ← datasets (NOT on GitHub)
│   ├── raw/
│   │   ├── cardd_hf/            CarDD damage photos (2,816, research use)
│   │   └── carparts-seg/        car-parts photos (3,833: bumper, door, hood…)
│   ├── processed/               made by the EDA notebooks
│   │   ├── cardd_split.csv        train/val/test for each CarDD photo
│   │   ├── cardd_damages.csv      one row per damage (class, box, mask size)
│   │   └── carparts_split.csv     leakage-free split by original photo
│   └── jordan/                  our own Jordanian photos
│       ├── HOW_TO_TAKE_PHOTOS.md
│       ├── consent_log.csv      one line per car (private)
│       ├── original/            photos as taken (private, never shared)
│       └── blurred/             plates + faces blurred → used for testing
│
├── pricing/                   ← the price engine's data
│   ├── repair_rules.csv         damage + severity → repair or replace
│   ├── parts_prices.csv         part prices in JD (filled from garages)
│   ├── labour_rates.csv         labour + paint prices in JD (from garages)
│   ├── garage_questionnaire_ar.md  questions to ask garages (Arabic)
│   └── online_references.md     a few online prices, for sanity checks only
│
├── src/                       ← code
│   └── data/
│       ├── download_cardd.py    downloads CarDD
│       ├── load.py              loads both datasets into tables (used everywhere)
│       ├── explore.py           first quick charts (replaced by the notebooks)
│       ├── blur.py              blurs plates/faces, removes GPS data
│       └── leakage_audit.py     finds near-duplicate photos across splits
│   ├── training/                ← Claude
│   │   ├── prepare_data.py      raw data → YOLO + CNN training formats
│   │   ├── modal_app.py         trains all models on Modal GPUs (settings in JOBS)
│   │   └── train_cnn.py         EfficientNet-B0 photo check
│   ├── pipeline/                ← Claude
│   │   ├── inference.py         runs the 3 models on a photo (RealAssessor)
│   │   └── run_claim.py         end-to-end test: photo → models → severity → JD
│   ├── evaluation/              ← Claude
│   │   ├── summarize.py         all model metrics → reports/model_results.md
│   │   └── cnn_shortcut_test.py checks the CNN learned damage, not dataset style
│   └── pricing/                 ← Codex
│       ├── types.py             shared data types (contract in docs/interfaces.md)
│       ├── severity.py          damage → part → minor/moderate/severe → repair/replace
│       └── engine.py            price tables → JD range per part
│
├── backend/                   ← Codex: FastAPI server (see backend/README.md)
├── frontend/                  ← Codex: React web app (see frontend/README_FRONTEND.md)
├── tests/                     ← pytest (run: python -m pytest tests -q --basetemp=.pytest_tmp)
├── runs/                      ← trained models + results (not on GitHub)
│
├── notebooks/                 ← START HERE to understand the data
│   ├── 01_cardd_eda.ipynb       EDA of the damage dataset, step by step
│   └── 02_carparts_eda.ipynb    EDA of the car-parts dataset, step by step
│
└── reports/
    ├── data_report.md           short summary of the EDA findings
    ├── data_summary.json        numbers from the first quick look
    └── figures/                 all charts (eda_*.png)
```

Notebooks are saved to git **without outputs** (nbstripout), so CarDD photos never leave this laptop. To see the results, open the notebook and Run All.

## Setup (once)

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python src\data\download_cardd.py
```

The car-parts dataset: download https://github.com/ultralytics/assets/releases/download/v0.0.0/carparts-seg.zip and unzip into `data/raw/carparts-seg/`.

## Progress

| Phase | Status |
|---|---|
| 1. Setup & legal | Done (CarDD licence request sent 24 Nov, waiting) |
| 2. Data collection | Public data done. Jordanian photos + garage prices: to collect |
| 2b. EDA (understand the data) | Done — see `notebooks/` and `reports/data_report.md` |
| 3. CNN photo check | Done — test mean AUC 0.961, fair gate AUC 0.922 |
| 4. YOLO damage + parts | Training on Modal (night of 24 Nov) |
| 5. Severity + price engine | Built by Codex, reviewed by Claude, tests pass |
| 6. Evaluation | Tools ready; final numbers after training (`src/evaluation/summarize.py`) |
| 7. Backend API | Built by Codex, tests pass (`backend/README.md`) |
| 8. Frontend | First version by Codex (`frontend/README_FRONTEND.md`), build passes |

Full report of the night's work: `reports/work_report_2026-11-24.md`. Design + reviews: `docs/`.

## Training compute

GPU training runs on Modal (workspace `dyiaalqaisi99`), not on the laptop.

## Data and licences

- CarDD: Wang, Li & Wu, IEEE T-ITS 2023. Research use only; commercial use needs permission from PIC Lab, USTC.
- carparts-seg: Ultralytics / Roboflow Universe.
- Ultralytics YOLO (phase 4) is AGPL-3.0: fine for this project; a commercial product needs an Ultralytics licence or a different model.
