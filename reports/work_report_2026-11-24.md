# Work report — night of 24 Nov 2026 (phases 3 → 7)

Team: **Claude** (lead: data, training, inference, evaluation, reviews) + **Codex** (price engine, backend, and critic of Claude's design and code).
Time: about 02:50 → 04:55, Jordan time. All code is on GitHub (private): `Dyia-Alqaisi/car-damage-ai`.

## 1. Summary in one table

| Phase | Status | Key result |
|---|---|---|
| 3. CNN photo check | ✅ Done | Test mean AUC **0.961** (6 damage types); finds **95.4%** of damaged photos with **0%** false alarms (threshold from validation). Fair "same-zoom" test AUC **0.948**. |
| 4. YOLO damage + part models | ⏳ Training on Modal (continues after 04:55) | Parts: mask mAP50 ≈ **0.88** at epoch 27/60. Damage: mask mAP50 ≈ 0.61 at epoch 15/80 and rising. Final numbers: see section 7. |
| 5. Severity + price engine (Codex) | ✅ Done | Multi-part rules, CSV repair rules, demo-price flag; **58 tests pass** (re-run by Claude). |
| 6. Evaluation | ✅ Tools done, ⏳ final numbers after training | CNN shortcut test, end-to-end pipeline check, metrics summary script. |
| 7. Backend API (Codex) | ✅ Done | Login, roles, claims, audit log, PDF — tested end to end **with the real models**. |

**The whole system works end to end:** customer logs in → uploads 2 photos → AI finds damage + parts → severity → repair/replace → price range in JD → insurer reviews → PDF report.

## 2. How Claude and Codex worked together (debate + learn)

| Round | Who → who | What happened | Outcome |
|---|---|---|---|
| 1 | Claude → Codex | Claude wrote the technical design | `docs/technical_design.md` v1 |
| 1 | Codex → Claude | Expert critique: 7 issues (severity validity, part accounting, CNN negatives, leakage proof, augmentation, evaluation, backend) | `docs/review_round1_codex.md` |
| 1 | Claude | Accepted **11** changes, rejected **3** with reasons (e.g. Mask R-CNN baseline too costly → YOLO26 vs YOLO11 and 640 vs 1024 instead) | design v2, section 9 |
| — | Claude | Wrote the exact contract + folder ownership so the two never edit the same files | `docs/interfaces.md` |
| 2 | Claude → Codex | Reviewed Codex's code: **found a real bug** — a broken-lamp mask overlapping the bumper made the *bumper* "replace" (overcharge); rules were hard-coded instead of read from the CSV | `docs/review_round2_claude.md` → Codex fixed all, tests 42 → 58 |
| 2 | Codex → Claude | Reviewed Claude's ML code: **found 2 real bugs** — (a) crop-aware CNN labels were defined but never called in the script; (b) the CNN test threshold was picked using test labels | `docs/review_round2_codex.md` → Claude fixed both + 4 improvements |
| 3 | Claude → Codex | From the end-to-end check: add a damage–part consistency rule; put photos in the PDF | see section 3, phase 5/7 |

What each learned from the other: Codex pushed Claude toward stricter evaluation (no test-set tuning, prove "no leakage" with fingerprints, prove the CNN isn't using shortcuts). Claude pushed Codex from "unit tests pass" to "the real pipeline gives a sensible bill" — the bumper bug only showed up with real model output.

## 3. Phase by phase

### Phase 3 — CNN photo check (Claude)
- **Model:** EfficientNet-B0 (ImageNet transfer learning): 3 epochs head only, then full fine-tune; AdamW + cosine LR; BCE with class weights from **photo-level** counts; 25 epochs on Modal (~5 min).
- **Task:** multi-label (6 damage types), because a photo has 2.2 damages on average.
- **"Clean" examples:** 585 intact cars (one copy per original car-parts photo) + 1,055 crops from CarDD photos taken ≥ 64 px away from any damage (checked by eye).
- **Expert fix — aspect-ratio shortcut:** CarDD photos are wide, car-parts photos square. Every photo is centre-cropped to a square, and labels were recomputed so a damage only counts if ≥ 40% of it is inside the crop (115 photos changed).

| Test result | Value |
|---|---|
| Mean AUC (6 classes) | **0.961** (val 0.970) |
| Per class AUC | dent 0.953 · scratch 0.964 · crack 0.898 · glass 1.000 · lamp 0.971 · tire 0.984 |
| Gate at validation threshold (0.90) | recall **95.4%**, false alarms **0%** on 159 clean test photos |
| **Shortcut test** (damage crops vs clean crops at the same zoom) | AUC val **0.926**, test **0.948** |

The "damaged vs clean" AUC looked like 0.999 — too good. The shortcut test showed part of that came from zoom/style differences; the honest number is ~0.93–0.95. The CNN **does** look at damage. It stays in **shadow mode** (logs only, never blocks a claim) until checked on Jordanian photos.

### Phase 4 — YOLO segmentation models (Claude)
- **Data conversion:** CarDD masks → YOLO polygons; round-trip check IoU median **0.993**. Car parts relabelled 23 → 10 price groups on the leakage-free split.
- **Leakage audit** (Codex's request): image fingerprints (normal + mirrored) across splits → car parts **0** leaks; CarDD **4 real twins** found (mirrored/recoloured copies) and moved to train. Split frozen.
- **Models (Ultralytics 8.4.218, newest YOLO26):**

| Job | Model | Image size | Why |
|---|---|---|---|
| `damage` (main) | YOLO26m-seg | 1024 | EDA: 25% of cracks are "small" at 640 |
| `parts` | YOLO26m-seg | 640 | photos are 640²; no rotation aug (already rotated) |
| `damage_640` (ablation) | YOLO26m-seg | 640 | proves whether 1024 is worth the cost |
| `damage_y11` (ablation) | YOLO11m-seg | 1024 | proves whether YOLO26 beats YOLO11 |

Augmentation from the EDA + review: mosaic (damage was always centred), translate 0.2, scale 0.3, no copy-paste (unrealistic damage), no rotation, finer training masks (`mask_ratio=2`) for thin cracks. Model chosen on **val**; **test used once**.

### Phase 5 — Severity + price engine (Codex, reviewed by Claude)
- Damage → **every** part instance holding ≥ 15% of it; mask **union** per part → ratio → minor / moderate / severe (per damage type, `pricing/severity.yaml`, provisional).
- Two damaged doors = two bill lines. Part outside the 10 groups (fender, roof) → **expert review, no price**.
- Repair / replace read from `pricing/repair_rules.csv`; glass/lamp/tire "always replace" only on their own part family (fixed in round 2).
- Prices: real CSV first (make/model/year → car class), else **DEMO** tables with `prices_are_demo = true` everywhere (API, PDF). No fake price is ever shown as real.
- Round 3 (running at 04:00): damage–part consistency rule (glass on a "hood" → expert review).

### Phase 6 — Evaluation (Claude)
- `src/evaluation/summarize.py` → `reports/model_results.md` (all metrics, per class, charts).
- `src/evaluation/cnn_shortcut_test.py` (above).
- **End-to-end check** on 12 test photos (`docs/pipeline_check_interim.md`, early weights): damage found well; **part model weak on close-ups** (3/12 found no part; a fender called "windshield") → confirms the EDA's domain-gap warning → phase 4b plan + pre-labelling tool ready (`docs/phase4b_labelling_guide.md`).

### Phase 7 — Backend API (Codex, tested by Claude)
FastAPI + SQLAlchemy (SQLite now, PostgreSQL-ready). JWT login, roles customer / insurer, claim-level permissions, upload limits (8 photos, 10 MB, pixel limit), idempotency key, **audit log**, EXIF removal + plate/face blur before storage, review signals (duplicate photo, EXIF date, cost far above norm — labelled as signals, never "fraud"), PDF report, model + pricing version stored on every claim. Passwords: PBKDF2-SHA256 600k rounds; secrets only from environment variables.

**Live test with real models (03:50):**

| Step | Result |
|---|---|
| Customer submits 2 photos | 201 Created, 4 bill lines, **292–709 JOD (DEMO)** |
| Model fingerprints stored | `damage=87d5…; parts=b32b…; cnn=c81e…` |
| Insurer → expert review | 200 OK (audit log written) |
| Customer tries to approve own claim | **403 blocked** ✓ |
| PDF report | 200 OK, DEMO disclaimer on top |

## 4. Expert checks done

1. Leakage audit with image fingerprints (both datasets) — 4 CarDD twins fixed.
2. Polygon conversion verified against original masks (IoU 0.993).
3. CNN shortcut tests: aspect-ratio fix + same-zoom crop test.
4. No test-set tuning: thresholds from validation, test touched once (bug found by Codex, fixed).
5. Same preprocessing in training, evaluation and the app (found by Codex, fixed).
6. Ablations planned in advance (image size, model family).
7. Every claim stores content hashes of the exact model files.
8. Independent re-run of all tests (58 pass), independent end-to-end API test.
9. No photos, datasets, weights or secrets in git (nbstripout, `.gitignore`, secret scan before commit).

## 5. Problems met and fixed

| Problem | Fix |
|---|---|
| Codex waited 12 min for keyboard input (no output) | restarted with no input stream |
| Windows Git Bash turned `/yolo_damage` into `D:/Program Files/Git/yolo_damage` on Modal | `MSYS_NO_PATHCONV=1`, re-uploaded |
| Modal CLI crashed printing "✓" on Windows | UTF-8 output mode |
| CNN job queued — no L4 GPU free | GPU fallback list L4 → A10G → L40S |
| OpenCV 5 removed the face/plate detector | pinned OpenCV 4 |
| pytest temp folder locked by Codex's sandbox account | private temp folder; `.pytest_tmp/` can be deleted by hand |

## 6. Money (Modal, workspace `dyiaalqaisi99`)

About **$3.2 billed by 03:52**; projected **≈ $12–15** when all 5 jobs finish (5 L40S/A10G runs). The second workspace (`one1`) was **not** used.

## 7. Final model numbers

{{FINAL_NUMBERS}}

## 8. Still open / next steps

| # | Task | Who |
|---|---|---|
| 1 | When training finishes: `modal volume get car-damage-data /runs runs`, then `python -m src.evaluation.summarize` → `reports/model_results.md` | Claude (next session) |
| 2 | Phase 4b: correct part labels on 200 CarDD close-ups (pre-labels ready) | Dyia (4–6 h) + Claude retrains |
| 3 | Garage prices (questionnaire) → replace DEMO prices | Dyia |
| 4 | Jordanian photos + repair bills → real test of the whole system and the severity thresholds | Dyia |
| 5 | Phase 8: frontend (React, Arabic/English) on top of the finished API | next |
| 6 | Wait for CarDD licence reply; switch to the official split when it arrives (retrain) | Dyia |
