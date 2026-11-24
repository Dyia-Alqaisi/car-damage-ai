# Round 2 — Codex review of Claude's ML code

## Must fix

1. **Preparation does not run crop-aware relabeling.** `src/training/prepare_data.py:177` calls `prepare_cnn()` before `crop_aware_cnn_labels()` is defined (`:183`), and never calls the latter. Re-running the documented command restores full-image labels although training centre-crops (`src/training/train_cnn.py:44`), creating positive targets for invisible damage. It also omits `any_damage`, required by `src/evaluation/cnn_shortcut_test.py:66`. Move the entrypoint below all definitions and invoke relabeling; test an off-centre damage example. Existing processed data has `any_damage`, so this is a reproducibility bug rather than proof the saved model used wrong targets.

2. **Test labels choose the test operating threshold.** `src/training/train_cnn.py:62` derives the 95%-recall threshold inside every evaluation, including test (`:115`). Consequently `runs/cnn/test_metrics.json:37` reports a test-fitted threshold (0.9072), not performance at the selected validation threshold (0.9004 in `runs/cnn/val_metrics.json:37`). Freeze the best checkpoint's validation threshold and evaluate test recall/FAR at that value. AUC remains valid; the reported operating point is optimistic.

## Should fix

3. **Deployment preprocessing differs from evaluation.** Training/validation resize PIL images through torchvision (`src/training/train_cnn.py:37`); inference and shortcut evaluation use OpenCV linear resize (`src/pipeline/inference.py:80`, `src/evaluation/cnn_shortcut_test.py:38`). Downsampling/antialiasing differs. Share one deterministic preprocessing implementation and compare resulting tensors and predictions on representative photos, especially thin cracks.

4. **Shortcut evidence is overstated.** `src/evaluation/cnn_shortcut_test.py:50` pools validation and test; `:53` selects small-box positives and `:58` samples crop sizes without matching the accepted negative crops' distribution. Negative rejection sampling changes that distribution. The pooled 0.9222 AUC (`runs/cnn/shortcut_test.json:8`) supports discrimination on this sample, not absence of shortcuts. Report splits separately, pair comparable crops within held-out source photos, validate visible damage using masks, and bootstrap by original photo.

5. **Negative labels lack verification.** `src/training/prepare_data.py:163` treats every parts-dataset photo as undamaged; parts annotations cannot establish that. Crops can also be background-only. Audit negatives and add verified intact whole cars, non-cars and hard negatives. Report source-stratified metrics. Keep the CNN in shadow mode: its centre crop (`src/pipeline/inference.py:79`) cannot assess peripheral damage.

6. **Auditability and resilience.** Replace mtime-based model identity (`src/pipeline/inference.py:32`) with checkpoint hashes plus preprocessing/class metadata. Use strict input pairing (`:91`). Pin torchvision alongside torch (`src/training/modal_app.py:25`). Add independent mask-placement overlays: the polygon roundtrip (`src/training/prepare_data.py:91`) checks polygon fidelity but cannot catch a misplaced source mask.

## Good

Class ordering/names agree across preparation, training, inference and severity. Parts retain separate instance polygons. Inference requests `retina_masks=True` (`src/pipeline/inference.py:93`), avoiding letterbox stretching in normal operation. CNN weights use training-only image-level counts; checkpoint selection uses validation. Local CSV checks found zero cross-split CarDD/crop groups. No reviewed files were edited; no GPU/model reruns were performed.
