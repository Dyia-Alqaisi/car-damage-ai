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
│       └── blur.py              blurs plates/faces, removes GPS data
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
| 1. Setup & legal | Done (CarDD license email waiting to be sent) |
| 2. Data collection | Public data done. Jordanian photos + garage prices: to collect |
| 2b. EDA (understand the data) | Done — see `notebooks/` and `reports/data_report.md` |
| 3. CNN photo check | Next |

## Training compute

GPU training runs on Modal (workspace `dyiaalqaisi99`), not on the laptop.

## Data and licences

- CarDD: Wang, Li & Wu, IEEE T-ITS 2023. Research use only; commercial use needs permission from PIC Lab, USTC.
- carparts-seg: Ultralytics / Roboflow Universe.
- Ultralytics YOLO (phase 4) is AGPL-3.0: fine for this project; a commercial product needs an Ultralytics licence or a different model.
