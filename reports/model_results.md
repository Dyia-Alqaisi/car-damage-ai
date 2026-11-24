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

**Gate (damaged vs clean):** AUC 1.000. With the threshold chosen on test for 95% recall (0.90): recall 0.95, false alarms on clean photos 0.00 (281 damaged / 159 clean). The production threshold comes from **val** (0.90).

### M2 damage segmenter, YOLO26m-seg @1024

_not finished yet_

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


### Ablation: damage YOLO26m-seg @640

_not finished yet_

### Ablation: damage YOLO11m-seg @1024

_not finished yet_
