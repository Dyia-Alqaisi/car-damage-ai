# Interfaces between the pieces

Owner of each folder (do not edit someone else's folder without agreement):

| Folder | Owner |
|---|---|
| `src/data/`, `src/training/`, `src/pipeline/inference.py`, `configs/` | Claude |
| `src/pricing/`, `backend/`, `pricing/severity.yaml`, `pricing/demo_prices/` | Codex |
| `tests/` | both (one file per module) |

## 1. Model output → `Detections` (made by `src/pipeline/inference.py`)

For one photo, the two segmenters return instances. All masks are boolean numpy arrays with the **same height × width as the photo**.

```python
@dataclass
class Instance:
    label: str            # damage: dent|scratch|crack|glass_shatter|lamp_broken|tire_flat
                          # part:   bumper|door|hood|trunk_tailgate|headlight|tail_light|windshield|back_glass|mirror|wheel
    confidence: float     # 0-1
    mask: np.ndarray      # bool, H x W
    box: tuple[float, float, float, float]  # x1, y1, x2, y2 in pixels

@dataclass
class PhotoDetections:
    photo_id: str
    width: int
    height: int
    damages: list[Instance]
    parts: list[Instance]
    photo_check: dict     # {"damage_prob": float, "per_class": {label: prob}, "shadow_mode": True}
```

Labels use **underscores** (`glass_shatter`, `lamp_broken`, `tire_flat`).

## 2. Severity + pricing (`src/pricing/`)

```python
def assess_photo(det: PhotoDetections, cfg: SeverityConfig) -> list[DamagedPart]
def price_claim(parts: list[DamagedPart], car: CarInfo, prices: PriceBook) -> ClaimEstimate
```

- `DamagedPart`: part label, part instance index, photo_id, damage types present, union damage ratio, severity (`minor|moderate|severe|n/a`), decision (`repair|replace|expert_review`), reasons (list of short strings).
- Rules: see `docs/technical_design.md` sections 5 and 9 (≥15% overlap assignment, union of masks per part instance, per-type thresholds, unsupported part → expert_review, glass/lamp/tire always replace).
- `ClaimEstimate`: lines (one per damaged part: part, damages, severity, decision, cost_low, cost_high, breakdown), total_low, total_high, currency "JOD", `prices_are_demo: bool`, `pricing_version`, warnings.
- Prices: `pricing/parts_prices.csv`, `pricing/labour_rates.csv`, `pricing/repair_rules.csv`. Where a price is empty, use `pricing/demo_prices/*.csv` and set `prices_are_demo = True`. Demo prices must be labelled DEMO in the file and are **not real Jordanian prices**.
- Across several photos of the same claim: the same part label seen in several photos counts **once** (worst severity) unless the user marks different sides — v1 rule, documented as a limitation.

## 3. Backend → frontend (`backend/`)

`POST /api/v1/claims` (multipart): `photos[]` (1–8 jpg/png, ≤ 10 MB each), `car_class` (economy|mid|suv), `make`, `model`, `year`, `accident_date`, header `Idempotency-Key`.

Response `ClaimOut` (JSON): `id, status (submitted|approved|rejected|expert_review), created_at, car{...}, photos[{photo_id, url, width, height, damages[{label, confidence, polygon[[x,y],...], part, severity}], parts[{label, polygon}], photo_check}], estimate{ClaimEstimate}, review_signals[{code, message}], model_version, pricing_version`.

Other routes: `POST /api/v1/auth/login`, `GET /api/v1/claims` (insurer: all; customer: own), `GET /api/v1/claims/{id}`, `PATCH /api/v1/claims/{id}` (insurer: status + note → audit log), `GET /api/v1/claims/{id}/report.pdf`, `GET /api/v1/health`.

The backend calls an `Assessor` protocol: `assess(images: list[np.ndarray], photo_ids: list[str]) -> list[PhotoDetections]`. `FakeAssessor` (deterministic shapes) is used in tests and when model files are missing; `RealAssessor` lives in `src/pipeline/inference.py` (Claude).
