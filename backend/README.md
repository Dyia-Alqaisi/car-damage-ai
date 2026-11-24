# Motor claim API (development/demo)

Run from the repository root with the existing venv. No package installation is needed.

```powershell
$env:SECRET_KEY = (.venv\Scripts\python -c "import secrets; print(secrets.token_urlsafe(48))")
$env:DEMO_CUSTOMER_PASSWORD = 'choose-a-local-customer-password'
$env:DEMO_INSURER_PASSWORD = 'choose-a-different-local-insurer-password'
.venv\Scripts\python -m uvicorn backend.app.main:app --reload
```

Open http://127.0.0.1:8000/docs. Login uses form fields `username` and `password` at
`POST /api/v1/auth/login`; pass the returned token as `Authorization: Bearer <token>`.
Demo users are `demo_customer` and `demo_insurer`. They are created at startup only
when the corresponding password env var is set. Existing users are never overwritten.
No real credentials are included in the repo.

| Environment variable | Default / behavior |
|---|---|
| `SECRET_KEY` | Public development default, with warning; set a random secret before deployment. |
| `DATABASE_URL` | SQLite at `backend/storage/claims.db`; SQLAlchemy URL. PostgreSQL requires an appropriate driver supplied by the deployment. |
| `STORAGE_DIR` | Absolute repo path `backend/storage/`; keep private and gitignored if changed. |
| `DEMO_CUSTOMER_USERNAME` / `DEMO_INSURER_USERNAME` | `demo_customer` / `demo_insurer` |
| `DEMO_CUSTOMER_PASSWORD` / `DEMO_INSURER_PASSWORD` | No default; omit to disable automatic user creation. |
| `ASSESSOR_FACTORY` | Unset uses deterministic `FakeAssessor`. Set to `src.pipeline.inference:RealAssessor` once available (zero-argument factory). Missing imports/weights fall back to fake with warning. Other loading errors fail startup. |
| `REVIEW_HIGH_ECONOMY_JOD` / `REVIEW_HIGH_MID_JOD` / `REVIEW_HIGH_SUV_JOD` | 1500 / 2500 / 4000; **synthetic provisional review thresholds**, not calibrated Jordanian norms. |

JWTs expire after 60 minutes. Passwords use salted PBKDF2-SHA256, 600,000 rounds.
Roles are checked from the database for each request. Set env variables in the shell;
this application does not automatically load `.env` files.

`POST /api/v1/claims` accepts multipart `photos[]` (1–8 JPEG/PNG files, at most
10 MiB each), `car_class` (`economy|mid|suv`), `make`, `model`, `year`, and
`accident_date` (ISO date). `Idempotency-Key` is required; it is scoped to the customer.
An identical retry returns the existing claim (201); changed content returns 409.
The request body is bounded even without Content-Length. Images also have a
20-megapixel decoded limit and are checked by actual format, not just file extension.

Customers can create claims and list/read their own claims, reports and photos.
Insurers can list/read all claims and `PATCH /api/v1/claims/{id}` with
`{"status":"approved","note":"Reviewed"}` (or `submitted|rejected|expert_review`).
Every patch records the actor, timestamp, previous/new status and note atomically.
Other routes: `GET /api/v1/health`, `GET /api/v1/claims`,
`GET /api/v1/claims/{id}`, `GET /api/v1/claims/{id}/report.pdf`.
Photo URLs require bearer auth too; fetch them with auth before creating a browser blob URL.

Photos are orientation-corrected; EXIF/GPS/XMP and other metadata are stripped on
re-encoding. Only redacted JPEGs are stored under random filenames, outside a public
static mount. The existing Haar face/plate blur helper is reused without changes;
it can miss faces and Jordanian plates, so private human QA remains necessary.
Original pixels are used only in memory for inference and perceptual hashing.
SQLite, uploads and journals are gitignored.

`FakeAssessor` outputs deterministic shapes regardless of image content; all results
include its model version and a warning. Real assessors implement
`backend.app.assessor.Assessor` and import `Instance` / `PhotoDetections` from
`src.pricing.types`. They receive orientation-corrected RGB uint8 arrays.

Real CSV prices take priority, with matching make/model/year/quality rows preferred
over class-level rows. Blank real ranges use the labelled synthetic files under
`pricing/demo_prices/`. Demo use appears in JSON and PDF. Missing inputs remain
unpriced expert-review lines; totals are the subtotal of priced lines, never a quote
for unpriced damage. Pricing versions hash the CSVs and severity config.

Duplicate pHash (Hamming distance <= 4), EXIF/accident-date mismatch (>30 days before
or any later date), and high totals are **review signals**, not fraud findings and
do not automatically reject claims. No reliable car part or unpriced damage sends
the claim to expert review. CNN `photo_check` remains in shadow mode.

Across photos, repeated part labels merge by worst severity; multiple instances
within one photo stay separate. Identity across views is unresolved in v1.
Python callers can supply `DamagedPart.side`; the current upload contract has no
side input. JSON displays the largest outer contour per mask (holes/fragments are
omitted); severity uses all original mask pixels. The simple PDF uses built-in
fonts; Arabic text requires a future embedded font.

Run checks from the repo root:

```powershell
.venv\Scripts\python -m pytest tests -q
```
