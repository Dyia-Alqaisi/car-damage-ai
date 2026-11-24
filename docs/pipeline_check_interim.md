# End-to-end pipeline check (interim weights, 24 Nov 03:45)

Weights: damage YOLO26m-seg @1024 ~epoch 10/80, parts YOLO26m-seg ~epoch 15/60, CNN final. 12 random CarDD **test** photos, car class "mid", demo prices.
Command: `python -m src.pipeline.run_claim --split test --n 12` → `runs/pipeline_demo/`.

| Finding | Evidence | Action |
|---|---|---|
| Pipeline runs end to end | 12/12 photos → lines + JD range | — |
| Damage model mostly right, early-epoch class errors | shattered rear glass labelled "scratch" (003229) | wait for final weights; check confusion matrix |
| **Part model weak on close-ups (domain gap confirmed)** | 3/12 photos no part found; rear fender called "windshield" (002512); windscreen called "hood" (000421) | phase 4b: label parts on ~200 CarDD close-ups; consistency rule below |
| Lamp damage spilling onto neighbour part | 003229 trunk_tailgate "lamp_broken → replace" | Codex fixing (review round 2, item 1) |
| Safe fallback works | unsupported / no-part damage → expert_review, no price | keep |

**New rule proposed:** damage type must be plausible for the part (glass_shatter only on windshield/back_glass/mirror; lamp_broken only on headlight/tail_light; tire_flat only on wheel). If not → expert_review with reason `damage_part_mismatch`.
