"""Phase 4b — pre-label car parts on CarDD close-ups, for a human to correct.

Why: the part model was trained on whole-car photos and is weak on close-ups
(docs/pipeline_check_interim.md). Labelling ~200 CarDD photos with parts fixes the
domain gap. Drawing from scratch is slow, so the current part model draws first
and a person only corrects.

Run (after the parts model finished):
    .venv\\Scripts\\python -m src.training.prelabel_parts_on_cardd --n 200
Output: data/processed/parts_on_cardd/  (images/ + labels/ in YOLO-seg format + data.yaml)
Then:   import into CVAT as "Ultralytics YOLO Segmentation 1.0", correct, export the same format,
        and merge into yolo_parts/train (see docs/phase4b_labelling_guide.md).
Only TRAIN-split CarDD photos are used, so val/test stay untouched.
"""
import argparse
import shutil
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import yaml
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / "data" / "processed"
PART_CLASSES = ["bumper", "door", "hood", "trunk_tailgate", "headlight", "tail_light",
                "windshield", "back_glass", "mirror", "wheel"]


def main(n: int, weights: str, conf: float):
    out = PROC / "parts_on_cardd"
    shutil.rmtree(out, ignore_errors=True)
    (out / "images").mkdir(parents=True); (out / "labels").mkdir()
    split = pd.read_csv(PROC / "cardd_split.csv", dtype={"image_id": str})
    dmg = pd.read_csv(PROC / "cardd_damages.csv", dtype={"image_id": str})
    train_ids = set(split[split.split == "train"].image_id)
    # stratify: equal share per damage class so rare classes (tire, glass, lamp) are covered
    per = dmg[dmg.image_id.isin(train_ids)].drop_duplicates(["image_id", "label"])
    picks = (per.groupby("label", group_keys=False)
             .apply(lambda g: g.sample(min(len(g), n // per.label.nunique() + 5), random_state=42)))
    ids = list(dict.fromkeys(picks.image_id))[:n]
    model = YOLO(weights)
    stats = []
    for iid in ids:
        src = PROC / "yolo_damage" / "images" / "train" / f"{iid}.jpg"
        shutil.copy2(src, out / "images" / src.name)
        r = model.predict(str(src), imgsz=640, conf=conf, retina_masks=True, verbose=False)[0]
        lines = []
        if r.masks is not None:
            for k, poly in enumerate(r.masks.xyn):
                if len(poly) >= 3:
                    lines.append(f"{int(r.boxes.cls[k])} " + " ".join(f"{v:.5f}" for v in np.asarray(poly).flatten()))
        (out / "labels" / f"{iid}.txt").write_text("\n".join(lines))
        stats.append(len(lines))
    yaml.safe_dump({"path": ".", "train": "images", "val": "images", "names": dict(enumerate(PART_CLASSES))},
                   open(out / "data.yaml", "w"), sort_keys=False)
    s = np.array(stats)
    print(f"{len(ids)} photos pre-labelled -> {out}")
    print(f"parts per photo: mean {s.mean():.1f}; photos with NO part found: {(s == 0).sum()} ({100 * (s == 0).mean():.0f}%)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--weights", default=str(ROOT / "runs/parts/weights/best.pt"))
    ap.add_argument("--conf", type=float, default=0.25)
    a = ap.parse_args()
    main(a.n, a.weights, a.conf)
