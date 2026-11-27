# Model results — phase 6

Model selection used **val** only; **test** was evaluated once per model. CarDD split = our frozen stratified split (not the official one).

### M1 CNN photo check (EfficientNet-B0, multi-label)

Mean AUC: val 0.970 · **test 0.961**

| class | test AUC | test F1 @0.5 | positives |
|---|---|---|---|
| dent | 0.953 | 0.853 | 125 |
| scratch | 0.964 | 0.856 | 146 |
| crack | 0.898 | 0.680 | 45 |
| glass_shatter | 1.000 | 0.967 | 45 |
| lamp_broken | 0.971 | 0.818 | 51 |
| tire_flat | 0.983 | 0.776 | 21 |

**Gate (damaged vs clean):** AUC 1.000. At the threshold chosen on **val** for 95% recall (0.90): test recall 0.95, false alarms on clean photos 0.00 (281 damaged / 159 clean). The production threshold comes from **val** (0.90).

### Choosing the damage model (validation only)

| run | size | val mask mAP50 | val mask mAP50-95 | crack | ms/image (RTX 5080) |
|---|---|---|---|---|---|
| damage | 1024 | 0.770 | 0.590 | 0.176 | 14.5 |
| damage_640 | 640 | 0.752 | 0.583 | 0.175 | 5.4 |
| damage_y11 | 1024 | 0.736 | 0.551 | 0.122 | 13.0 |

**Decision:** YOLO26 @640. Rule: if two runs differ by < 0.01 val mask mAP50-95 (noise level), pick the faster one. 1024 was +0.007 better overall, equal on cracks (the reason it was tried), and 2.7x slower — which matters on a free CPU server. Test (below) was computed after this decision; there 1024 is ~0.02 better, so 640 vs 1024 should be re-decided on a fresh validation set (Jordanian photos), not on test. Caveat: the 640 run also used mask_ratio=4 (vs 2), so it is not a pure size test. YOLO26 beats YOLO11 at the same size (val 0.590 vs 0.551).

### M2 damage segmenter (PRODUCTION), YOLO26m-seg @640 (`damage_640`)

| split | box mAP50 | box mAP50-95 | mask mAP50 | mask mAP50-95 | ms / image |
|---|---|---|---|---|---|
| val | 0.751 | 0.606 | 0.753 | 0.583 | 4.5 |
| test | 0.710 | 0.557 | 0.710 | 0.539 | 3.6 |

Per class, **test** mask mAP50-95:

| class | mask mAP50-95 |
|---|---|
| crack | 0.153 |
| dent | 0.266 |
| scratch | 0.286 |
| lamp_broken | 0.754 |
| tire_flat | 0.855 |
| glass_shatter | 0.922 |

Trained 80 epochs. Curves: `runs/damage_640/results.png`, confusion matrix: `runs/damage_640/eval_test/confusion_matrix_normalized.png`.


### M3 part segmenter, YOLO26m-seg @640 (`parts`)

| split | box mAP50 | box mAP50-95 | mask mAP50 | mask mAP50-95 | ms / image |
|---|---|---|---|---|---|
| val | 0.901 | 0.752 | 0.900 | 0.728 | 5.1 |
| test | 0.871 | 0.721 | 0.878 | 0.706 | 4.8 |

Per class, **test** mask mAP50-95:

| class | mask mAP50-95 |
|---|---|
| wheel | 0.359 |
| tail_light | 0.611 |
| headlight | 0.629 |
| mirror | 0.670 |
| door | 0.726 |
| trunk_tailgate | 0.734 |
| back_glass | 0.767 |
| hood | 0.799 |
| bumper | 0.841 |
| windshield | 0.925 |

Trained 60 epochs. Curves: `runs/parts/results.png`, confusion matrix: `runs/parts/eval_test/confusion_matrix_normalized.png`.


### Ablation: damage YOLO26m-seg @1024 (`damage`)

| split | box mAP50 | box mAP50-95 | mask mAP50 | mask mAP50-95 | ms / image |
|---|---|---|---|---|---|
| val | 0.773 | 0.616 | 0.770 | 0.590 | 13.8 |
| test | 0.749 | 0.580 | 0.746 | 0.559 | 14.0 |

Per class, **test** mask mAP50-95:

| class | mask mAP50-95 |
|---|---|
| crack | 0.167 |
| scratch | 0.272 |
| dent | 0.295 |
| lamp_broken | 0.812 |
| glass_shatter | 0.902 |
| tire_flat | 0.908 |

Trained 80 epochs. Curves: `runs/damage/results.png`, confusion matrix: `runs/damage/eval_test/confusion_matrix_normalized.png`.


### Ablation: damage YOLO11m-seg @1024 (`damage_y11`)

| split | box mAP50 | box mAP50-95 | mask mAP50 | mask mAP50-95 | ms / image |
|---|---|---|---|---|---|
| val | 0.729 | 0.583 | 0.738 | 0.552 | 8.7 |
| test | 0.693 | 0.534 | 0.684 | 0.502 | 8.4 |

Per class, **test** mask mAP50-95:

| class | mask mAP50-95 |
|---|---|
| crack | 0.100 |
| scratch | 0.256 |
| dent | 0.261 |
| lamp_broken | 0.706 |
| tire_flat | 0.831 |
| glass_shatter | 0.857 |

Trained 80 epochs. Curves: `runs/damage_y11/results.png`, confusion matrix: `runs/damage_y11/eval_test/confusion_matrix_normalized.png`.

