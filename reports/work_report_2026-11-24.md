# Work report — night of 24 Nov 2026 (phases 3 → 7)

Team: **Claude** (lead: data, training, inference, evaluation, reviews) + **Codex** (price engine, backend, and critic of Claude's design, code and this report).
Time: about 02:50 → 04:55, Jordan time. Code: private GitHub repo `Dyia-Alqaisi/car-damage-ai`.
This report was **fact-checked by Codex** (`docs/review_round4_codex_factcheck.md`); its corrections are applied.

## 1. Summary

| Phase | Status | Key result |
|---|---|---|
| 3. CNN photo check | ✅ Done | Test mean AUC **0.961** (6 damage types). At the validation threshold it finds **95.4%** of damaged photos with **0%** false alarms on 159 clean test photos. "Same-zoom" crop test AUC **0.926 val / 0.948 test**. |
| 4. YOLO damage + part models | ✅ Parts done · ⏳ damage still training on Modal | Parts: test mask mAP50 **0.878** (mAP50-95 0.706), 4.8 ms/photo. Damage @1024: val mask mAP50 ≈ 0.65 at epoch 24/80 and rising (finishes ≈ 05:30). |
| 5. Severity + price engine (Codex) | ✅ Done | Multi-part rules, CSV repair rules, part-family + damage–part consistency rules, DEMO-price flag. **126 tests pass** (re-run by Claude). |
| 6. Evaluation | ✅ Tools done · ⏳ final damage numbers | Metrics summary, CNN shortcut test, end-to-end pipeline check, saved API smoke test. |
| 8. Frontend, first version (Codex, 04:18–04:34) | ✅ Built | React + TypeScript: login, claim upload, damage outlines on photos, estimate table, DEMO banner, insurer approve/reject/expert, PDF download, Arabic/English (RTL). `npm run build` + `npm run lint` pass (verified by Claude); Codex ran browser and live-API smoke checks. Not yet reviewed by eye by Claude. |
| 7. Backend API (Codex) | ✅ Done | Login, roles, claims, audit log, PDF with photos — smoke-tested **with the real models** (record saved). |

**What "works end to end" means here:** the software runs from photo upload to PDF with the real models. It does **not** yet mean the prices are correct: prices are DEMO, the part model is weak on close-ups, and nothing is validated on Jordanian cars or real bills yet. In the 12-photo pipeline check, 6 photos ended with no priced line (sent to expert review) — the safety rules are doing their job, but it shows how much the part model still needs phase 4b.

## 2. How Claude and Codex worked together

| Round | Who → who | What happened | Outcome |
|---|---|---|---|
| 1 | Claude | Technical design v1 | `docs/technical_design.md` |
| 1 | Codex → Claude | Critique: 7 issues (severity validity, part accounting, CNN negatives, leakage proof, augmentation, evaluation, backend) | `docs/review_round1_codex.md` |
| 1 | Claude | Accepted **11** changes, rejected **3** with reasons (e.g. Mask R-CNN baseline → YOLO26 vs YOLO11 instead) | design v2, section 9 |
| — | Claude | Exact contract + folder ownership, so nobody edits the other's files | `docs/interfaces.md` |
| 2 | Claude → Codex | Code review: **3 bugs** — (1) broken-lamp mask overlapping the bumper made the *bumper* "replace"; (2) repair rules hard-coded instead of read from the CSV; (3) replace-type masks inflated the severity of other damage on the same part | `docs/review_round2_claude.md` → Codex fixed all |
| 2 | Codex → Claude | Code review: **2 bugs** — (1) crop-aware CNN labels defined but never called in the script; (2) CNN test threshold chosen with test labels. Plus 4 improvements (shared preprocessing, model hashes, pinned torchvision, honest shortcut test per split) | `docs/review_round2_codex.md` → Claude fixed all |
| 3 | Claude → Codex | From the real end-to-end check: damage–part consistency rule; photos in the PDF | done, tests 58 → 126 |
| 4 | Codex → Claude | Fact-check of this report: 18 points, most accepted | `docs/review_round4_codex_factcheck.md` |

**What each learned:** Codex made Claude stricter about evidence (no tuning on test, prove "no leakage", don't over-claim the shortcut test, save proof of every claim). Claude made Codex test against real model output — the bumper bug and the consistency rule only appeared when real detections went through the price engine.

## 3. Phase by phase

### Phase 3 — CNN photo check (Claude)
- EfficientNet-B0, ImageNet transfer learning: 3 epochs head only, then full fine-tune; AdamW, cosine LR, label smoothing 0.05; BCE with class weights from **photo-level** counts; 25 epochs on Modal.
- Multi-label (6 types) because a photo has 2.2 damages on average.
- "Clean" examples: one copy of each of 585 car-parts photos (**assumed** intact — not verified) + 1,055 crops of CarDD photos ≥ 64 px from any damage box (a sample of 48 checked by eye; 1–2 doubtful).
- Shortcut fix: every photo centre-cropped to a square; a damage counts as present if ≥ 40% of its **bounding box** is inside the crop (115 photos relabelled).

| Test result | Value |
|---|---|
| Mean AUC | **0.961** (val 0.970) |
| Per class AUC | dent 0.953 · scratch 0.964 · crack 0.898 · glass 1.000 · lamp 0.971 · tire 0.983 |
| Gate at val threshold 0.90 | recall 95.4%, false alarms 0% (281 damaged / 159 clean) |
| Same-zoom crop test | val 0.926 · test 0.948 |

The raw "damaged vs clean" AUC (≈ 0.999) is inflated by zoom/style differences. The crop test shows the CNN uses real damage cues, but it is **not proof that no shortcut exists** (crop sizes are only roughly matched, positives use boxes not masks, no confidence intervals). The CNN therefore runs in **shadow mode** (logged, never blocks a claim).

### Phase 4 — YOLO segmentation (Claude)
- CarDD masks → YOLO polygons, round-trip IoU median **0.993**. Car parts 23 → 10 price groups, leakage-free split.
- Leakage audit with image fingerprints (normal + mirrored): car parts **0** cross-split pairs; CarDD **4 real twins** moved to train. Split frozen.
- Ultralytics 8.4.218, newest **YOLO26-seg**; selection on **val**.

| Job | Model | Size | Purpose |
|---|---|---|---|
| `damage` | YOLO26m-seg | 1024 | main damage model (EDA: 25% of cracks "small" at 640) |
| `parts` | YOLO26m-seg | 640 | part model |
| `damage_640` | YOLO26m-seg | 640 | ablation — note: also uses `mask_ratio=4` vs 2, so it is **not a pure image-size test** |
| `damage_y11` | YOLO11m-seg | 1024 | ablation: YOLO26 vs YOLO11 |

**Part model — final (60 epochs, test used once):**

| split | box mAP50 | mask mAP50 | mask mAP50-95 | ms / photo |
|---|---|---|---|---|
| val | 0.901 | 0.900 | 0.728 | 5.1 |
| test | 0.871 | **0.878** | **0.706** | 4.8 |

Per part (test mask mAP50-95): windshield 0.93 · bumper 0.84 · hood 0.80 · back glass 0.77 · trunk/tailgate 0.73 · door 0.73 · mirror 0.67 · headlight 0.63 · tail light 0.61 · **wheel 0.36**. The confusion matrix explains it: the model finds **98% of labelled wheels**, but 21% of its "extra" detections are wheels that the dataset simply did not label — a label-quality issue (plus loose wheel outlines), not a recognition failure.

**Domain gap measured:** on 200 CarDD close-ups (train split) the final part model found **no part in 38%** of photos (1.6 parts per photo vs 5 on whole-car photos). The design's trigger was "> 30% → phase 4b", so **phase 4b is required**. The 200 pre-labels are generated in `data/processed/parts_on_cardd/` (local only, CarDD licence).

### Phase 5 — Severity + price engine (Codex, reviewed by Claude)
- Damage → every part instance holding ≥ 15% of it; union of **area-type** damage masks per part instance (replace-only and implausible damage excluded) → ratio → minor / moderate / severe per damage type (`pricing/severity.yaml`, provisional).
- Two damaged doors = two lines. Unsupported parts (fender, roof) → expert review, no price.
- Repair / replace from `pricing/repair_rules.csv`. Glass / lamp / tire "always replace" only on their own part family. **Damage–part consistency:** implausible damage alone → expert review with reason `damage_part_mismatch`; mixed → price the plausible damage + warning.
- Prices: real CSV first (make/model/year, then car class, with label aliases e.g. bumper → front/back bumper), else **DEMO** tables; `prices_are_demo` shown in API and on every PDF page. Unpriced lines give a "partial subtotal".
- Severity thresholds and "cost above norm" thresholds are **synthetic/provisional** — not measured on Jordanian data.

### Phase 6 — Evaluation (Claude)
- `src/evaluation/summarize.py` → `reports/model_results.md`.
- `src/evaluation/cnn_shortcut_test.py` (above).
- End-to-end pipeline check on 12 CarDD **test** photos (`docs/pipeline_check_interim.md`, early weights): damage found well; **part model weak on close-ups** → phase 4b tool + guide (`src/training/prelabel_parts_on_cardd.py`, `docs/phase4b_labelling_guide.md`). The tool was tested on 10 photos; the full 200 pre-labels still need to be generated with the final part weights.
- **Honesty note:** those test photos were looked at while debugging the pipeline and the consistency rule was designed from what they showed. Model selection used only val, but the **pipeline-level** result must be measured again on fresh photos (Jordanian set).

### Phase 7 — Backend API (Codex, tested by Claude)
FastAPI + SQLAlchemy (SQLite now, PostgreSQL-ready). JWT, roles customer / insurer, claim-level permissions, upload limits (8 photos, 10 MB, decoded-pixel limit), **payload-bound idempotency** with a database unique constraint, concurrency-safe status changes with an atomic **audit log**, EXIF removal + **attempted** plate/face blur (Haar detectors can miss Jordanian plates — human privacy check needed), review signals (labelled as signals, never "fraud"), PDF with blurred photos and damage outlines, model + pricing version on every claim. Passwords PBKDF2-SHA256 (600k rounds). `SECRET_KEY` has a public **development** default that logs a warning — must be set before any deployment.

**Real-model smoke test** — `tests/manual/smoke_real_models.py`, record in `runs/smoke_test/record.json` (2 CarDD test photos — of two *different* cars, since CarDD has no multi-photo claims):

| Step | Result |
|---|---|
| Customer submits 2 photos | 201 Created, priced subtotal **149–380 JOD (DEMO)** + 1 unpriced expert-review line |
| Insurer → expert review | 200 |
| Customer tries to approve own claim | **403** ✓ |
| PDF | 200, 2 pages with photos |

Found during this test: when two photos disagree about one part, Codex's cross-photo merge lets "expert review" win and **drops the price**. Safe, but the estimate should be kept and marked "needs confirmation" → next steps.

## 4. Expert checks done
1. Leakage audit with fingerprints (4 CarDD twins fixed).
2. Polygon conversion verified (IoU 0.993).
3. CNN shortcut checks (aspect-ratio fix, same-zoom crop test) — reduce, not eliminate, shortcut risk.
4. Thresholds from validation; test used for final model metrics (but see the honesty note in phase 6).
5. Same preprocessing in training, evaluation and the app.
6. Planned ablations (with the `mask_ratio` caveat).
7. Content hashes of model files on every claim.
8. Independent re-runs by Claude: 42 → 58 → **126 tests pass** (`--basetemp` needed, see problems).
9. No datasets, photos, weights or real secrets committed (`.gitignore`, nbstripout; staged changes scanned before each commit).

## 5. Problems met and fixed
| Problem | Fix |
|---|---|
| Codex waited ~12 min for keyboard input | restarted with no input stream |
| Git Bash rewrote `/yolo_damage` to `D:/Program Files/Git/yolo_damage` on Modal | `MSYS_NO_PATHCONV=1`, re-uploaded |
| Modal CLI crashed printing "✓" on Windows | UTF-8 output mode |
| CNN job queued, no L4 GPU | fallback list L4 → A10G → L40S |
| OpenCV 5 removed the Haar detectors | pinned OpenCV 4 |
| pytest temp folders locked by Codex's sandbox account | private `--basetemp`; delete `.pytest_tmp/` by hand in Explorer |

## 6. Money (Modal workspace `dyiaalqaisi99`)
Billing report at 04:00: **$4.50** for 5 apps (`runs/modal_billing_0400.txt`). Projected total when all jobs end: **≈ $12–15**. Workspace `one1` not used.

## 7. Final model numbers
| Model | Status at 04:17 | Test result |
|---|---|---|
| M1 CNN photo check | ✅ final | mean AUC **0.961**; gate recall 95.4% / 0% false alarms at val threshold |
| M3 part model YOLO26m-seg @640 | ✅ final | mask mAP50 **0.878**, mAP50-95 **0.706**, 4.8 ms |
| Damage YOLO26m-seg @640 (ablation) | ✅ final | mask mAP50 **0.710**, mAP50-95 **0.539**, 3.6 ms |
| **M2 damage YOLO26m-seg @1024 (main)** | ⏳ epoch ≈ 36/80, val mask mAP50 0.69 and rising | ends ≈ 05:30 |
| Damage YOLO11m-seg @1024 (ablation) | ⏳ epoch ≈ 46/80, val mask mAP50 0.69 | ends ≈ 05:15 |

Damage @640, test mask mAP50-95 per class: glass shatter 0.92 · tire flat 0.86 · lamp broken 0.75 · scratch 0.29 · dent 0.27 · **crack 0.15**.
As the EDA predicted, thin/small damage (crack, scratch, dent) is the hard part. The 1024 run will show whether higher resolution helps cracks (remember the `mask_ratio` caveat). Big, clear damage types are already strong.

The 1024 model is **not** chosen yet: the choice between 640 and 1024 will be made on **validation** when both finish, then the chosen model's test number is reported once.

## 8. Next steps
| # | Task | Who |
|---|---|---|
| 1 | After ≈ 05:30: `modal volume get car-damage-data /runs runs` then `python -m src.evaluation.summarize` → final damage + ablation numbers | Claude (next session) |
| 2 | Generate 200 part pre-labels with the final part model; correct them in CVAT (`docs/phase4b_labelling_guide.md`) | Claude + Dyia (4–6 h) |
| 3 | Retrain the part model with the corrected close-ups | Claude (~$1.5) |
| 4 | Cross-photo merge: keep the price when one photo says expert review, mark "needs confirmation" | Codex |
| 5 | Garage prices → replace DEMO prices | Dyia |
| 6 | Jordanian photos + repair bills → first real test of the whole system and the severity thresholds | Dyia |
| 7 | Phase 8: review the first frontend version by eye (Arabic texts too), then polish | Claude + Dyia |
| 8 | CarDD licence reply → official split, retrain | Dyia / Claude |
