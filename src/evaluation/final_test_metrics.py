"""Write runs/<job>/final_metrics.json (val + test) for damage runs whose Modal job did not save it.
Run AFTER the model choice (compare_damage_models.py uses val only)."""
import json
import sys
from pathlib import Path

from ultralytics import YOLO

from src.evaluation.compare_damage_models import ROOT, local_yaml

SIZES = {"damage": 1024, "damage_640": 640, "damage_y11": 1024}


def main(jobs):
    data = local_yaml()
    for job in jobs:
        res = {}
        for split in ["val", "test"]:
            m = YOLO(str(ROOT / f"runs/{job}/weights/best.pt")).val(
                data=data, split=split, imgsz=SIZES[job], batch=8, workers=0, device=0, plots=split == "test",
                project=str(ROOT / f"runs/{job}"), name=f"eval_{split}_local", exist_ok=True, verbose=False)
            res[split] = {"box_map50": m.box.map50, "box_map50_95": m.box.map, "mask_map50": m.seg.map50,
                          "mask_map50_95": m.seg.map, "speed_ms": m.speed,
                          "per_class_mask_map50_95": {n: float(v) for n, v in zip(m.names.values(), m.seg.maps)}}
        p = ROOT / f"runs/{job}/final_metrics.json"
        if not p.exists():
            json.dump(res, open(p, "w"), indent=2, default=float)
        print(job, "test mask50", round(res["test"]["mask_map50"], 3), "mask50-95", round(res["test"]["mask_map50_95"], 3),
              {k: round(v, 3) for k, v in res["test"]["per_class_mask_map50_95"].items()})


if __name__ == "__main__":
    main(sys.argv[1:] or ["damage"])
