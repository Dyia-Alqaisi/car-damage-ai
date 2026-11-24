# Work report — night of 24 Nov 2026 (phases 3–7)

Team: **Claude** (lead: data, training, inference, evaluation, review) + **Codex** (price engine, backend, and design reviewer).
Working time: ~02:50 → 04:55 (Jordan time).

## 1. Summary

{{SUMMARY}}

## 2. How Claude and Codex worked together

| Step | Who | What happened |
|---|---|---|
| Design v1 | Claude | `docs/technical_design.md`: pipeline, models, augmentation, severity, backend |
| Review round 1 | Codex | Critical expert review → `docs/review_round1_codex.md` (7 issues) |
| Debate | Claude | Accepted 11 changes, rejected 3 with reasons → design v2 (section 9) |
| Contract | Claude | `docs/interfaces.md` — exact data types between models, price engine and backend, and who owns which folder |
| Build | Codex | Price engine + severity (phase 5), FastAPI backend (phase 7), tests |
| Build | Claude | Leakage audit, data conversion, Modal training, inference, evaluation |
| Code review | Claude reviews Codex / Codex reviews Claude | {{REVIEW2}} |

## 3. Phase by phase

### Phase 3 — CNN photo check
{{P3}}

### Phase 4 — YOLO damage + part segmenters
{{P4}}

### Phase 5 — Severity + price engine (Codex)
{{P5}}

### Phase 6 — Evaluation
{{P6}}

### Phase 7 — Backend API (Codex)
{{P7}}

## 4. Expert checks done

{{CHECKS}}

## 5. Problems met and how they were fixed

{{PROBLEMS}}

## 6. Money spent (Modal)

{{COST}}

## 7. Still open / next steps

{{NEXT}}
