# Codex implementation notes — 2026-11-24

Implemented phase 5 and phase 7: shared dataclasses, multi-instance severity,
CSV-backed JOD ranges, explicit demo fallback, FastAPI/SQLAlchemy/JWT, private
redacted photo storage, idempotency, review signals, audit records, PDF reports,
and pytest coverage. No packages installed and no commits made.

Decisions and integration:

- Section 9 overrides section 5: >=15% damage-area overlap assigns every matching
  part; union masks per part instance determine the ratio. Per-type thresholds are
  provisional in `pricing/severity.yaml`. Unsupported parts/damage types abstain.
- Two doors in one photo remain two lines. Across views, ordinal instances of the
  same label merge, preserving the largest observed instance count and worst
  severity/decision. Optional Python `side` markers distinguish sides; the HTTP
  contract does not expose sides yet. This cannot reliably identify physical parts
  across photos and needs tracking or explicit user side input in a future contract.
- CSV aliases bridge the ten model groups to existing price labels: bumper covers
  front/back bumper, trunk_tailgate covers trunk/tailgate, wheel uses tire. Ambiguous
  alias prices use an envelope rather than arbitrarily choosing front/back. Wheel
  prices here describe tire replacement, not alloy-rim replacement; wheel/rim-specific
  pricing needs a separate product/part distinction before real use.
- Matching real make/model/year/quality prices beat real class fallbacks; missing
  complete ranges use demo tables. Repair hours use the maximum per-part operation,
  avoiding charging overlapping panel work once per damage type. Replacement is
  part + flat fitting fee + paint where required (no duplicate fitting-hour charge).
- Unpriced expert-review lines use null ranges. Totals are explicitly partial
  subtotals when these exist. Version hashes cover all pricing inputs and severity
  thresholds. Claims snapshot both inference and pricing versions.
- The assessor boundary is injected by `create_app` or `ASSESSOR_FACTORY`; default
  fake output is labelled in responses/reports. No model/training code was changed.
- Keys are customer-scoped and payload-bound; a database unique constraint handles
  duplicate submissions. Status updates and their audit record commit atomically;
  conditional updates reject conflicting concurrent decisions. Photos and reports
  require claim-level authorization. Uploads have byte and decoded-pixel limits.
- Reused the existing `src/data/blur.py` Haar functions without editing that folder.
  Only blurred, metadata-free JPEGs persist. These detectors are provisional and do
  not establish reliable Jordanian plate anonymization; human privacy QA is needed.

Design disagreements / limits:

- Section 5's 20% single-part assignment and photo-area pricing fallback conflict
  with accepted section 9 changes and were intentionally superseded.
- Size alone cannot establish repair feasibility, hidden structural damage, or
  safe tire repair. Always-replace glass/lamp/tire is the agreed conservative rule;
  a human reviewer still decides. No claim of validated Jordanian cost accuracy.
- Section 7's class norms have no supporting dataset yet. Implemented configurable
  synthetic review thresholds with explicit provisional wording. EXIF and pHash
  are weak signals (metadata may be absent/wrong; hashes can collide); signals alone
  never reject or approve a claim and disclose no other customer's identifiers.
- The one-polygon JSON contract cannot represent holes or disconnected components.
  Largest outer contour is display-only; union severity preserves the full mask.
- CSV optional columns are a future matching mechanism, not a calibrated pricing
  model. Production also needs migrations, retention/deletion procedures, reliable
  redaction, rate limits, calibrated pricing/norms, and an Arabic PDF font.

Validation: `.venv\Scripts\python -m pytest tests -q` passed: **42 tests**, including
severity boundaries/union, pricing specificity and demo ranges, API ownership,
idempotency, audit updates, metadata removal/blur, PDF and streamed upload limits.
The single warning is the intentional public development SECRET_KEY warning.
`git diff --check` passed. Backend setup, env vars and demo users are documented
in `backend/README.md`.

## Round 2 — 2026-11-24

Accepted every Must fix and Should fix item in `docs/review_round2_claude.md`;
no disagreements.

- Replacement-type damage only applies to its configured part family in
  `pricing/severity.yaml`. Cross-family overlap is ignored, retained among the
  observed labels, and explained by `ignored_cross_family_damage:<label>`.
  A line containing only ignored overlap is unpriced expert review rather than
  a fabricated repair charge. Unknown damage/parts still abstain.
- The severity ratio includes only masks governed by area thresholds. Glass,
  lamp and tire masks cannot inflate a scratch/dent/crack ratio, even on their
  own family. Replacement-only lines consequently have ratio 0 and severity n/a.
- Shared CSV lookup in `src/pricing/rules.py` replaces hard-coded decisions.
  Backend assessment uses its active PriceBook repair table. Exact severity
  rows precede `any`; missing rules abstain. Area-exempt damage also follows its
  CSV decision, so garage edits can change replacement policy without code edits.
- `DamagedPart.rule_severities` records applicable labels and their individual
  severity levels. Pricing and cross-photo merging preserve these lookups, so
  ignored spillover cannot reintroduce replacement and one damage type's higher
  severity cannot promote another type's rule. Merging also retains reasons.
  Existing callers without this optional field retain the previous lookup API.
- Added `pytest.ini` with the requested local basetemp and disabled pytest cache;
  `.pytest_tmp/` is ignored. The high-price test double now inherits PriceBook
  so it supplies the active rule table required by assessment.
- Read-only ML review is in `docs/review_round2_codex.md`. Reviewed training,
  inference, shortcut evaluation and metric artifacts were not edited. Findings
  are based on source inspection and local CSV checks; models were not rerun.

Validation: `.venv\Scripts\python -m pytest tests -q --basetemp=.pytest_tmp`
passed **58 tests**. One existing development SECRET_KEY warning remains.
`git diff --check` passed (Git emitted line-ending notices). No packages installed
and no commits made. Other collaborators' workspace changes were left intact.

Agentic OS boot was blocked by the environment's approval policy; read its local
AGENTS.md and context instead. Durable task decisions are recorded here because
the OS memory location is outside this task's writable scope.

## Round 3 - 2026-11-24

- Added configurable damage/part consistency (`consistency_enabled`, `plausible_parts`).
  Mismatch-only lines abstain with `damage_part_mismatch` and null prices; mixed
  lines price only plausible damage, exclude mismatched masks, and emit warnings.
  Panel scratch/dent/crack includes mirror housings; excludes glass, wheels and
  lamp lenses because current CSV rules assume bodywork/paint. Lists are in YAML.
- ReportLab PDF now embeds each stored blurred photo with red damage polygons,
  a paginated line table (explicit Unpriced cells), and a DEMO banner on every
  demo-priced page. Photo paths come from authorized claim database records.
- Validation: requested pytest command with PowerShell `$env:TEMP` expansion:
  **126 passed**, one existing development SECRET_KEY warning. Checked polygon
  transforms, stored redacted pixels, pagination, and a rendered 8-photo PDF.
  `git diff --check` passed. No packages installed; no commits. Claude's folders
  and concurrent report/labelling work were left untouched. OS memory decisions
  remain here because boot is blocked and its memory path is outside write scope.

- 2026-11-27: Mixed photo decisions retain the worst priced decision/range; review reasons set `needs_expert_confirmation` and a warning.
- API stores the optional flag; PDF labels priced lines needing confirmation, and flagged claims retain expert-review status.
- Regression coverage includes photo order, review-only lines, API persistence and PDF output; full requested suite: 139 passed (existing SECRET_KEY warning).
