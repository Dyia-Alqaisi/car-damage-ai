"""Phase 6 — choose the damage model on VALIDATION (640 px vs 1024 px, YOLO26 vs YOLO11).

Run: .venv\\Scripts\\python -m src.evaluation.compare_damage_models
Writes runs/damage_val_compare.json. The test split is NOT used here.
"""
import json
from pathlib import Path

import yaml
from ultralytics import YOLO

ROOT = Path(__file__).resolve().parents[2]
JOBS = {"damage": 1024, "damage_640": 640, "damage_y11": 1024}


def local_yaml() -> str:
    root = ROOT / "data/processed/yolo_damage"
    d = yaml.safe_load(open(root / "data.yaml"))
    d["path"] = str(root)
    p = ROOT / "runs/damage_local.yaml"
    yaml.safe_dump(d, open(p, "w"))
    return str(p)


def main():
    data, out = local_yaml(), {}
    for job, size in JOBS.items():
        m = YOLO(str(ROOT / f"runs/{job}/weights/best.pt")).val(
            data=data, split="val", imgsz=size, batch=8, workers=0, device=0, plots=False,
            project=str(ROOT / "runs/_val_compare"), name=job, exist_ok=True, verbose=False)
        out[job] = {"imgsz": size, "mask_map50": round(m.seg.map50, 4), "mask_map50_95": round(m.seg.map, 4),
                    "box_map50_95": round(m.box.map, 4), "ms_per_image": round(m.speed["inference"], 1),
                    "per_class_mask_map50_95": {n: round(float(v), 4) for n, v in zip(m.names.values(), m.seg.maps)}}
        print(job, out[job])
    json.dump(out, open(ROOT / "runs/damage_val_compare.json", "w"), indent=2)


if __name__ == "__main__":
    main()
