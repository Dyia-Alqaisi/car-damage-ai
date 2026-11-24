"""End-to-end test: photos -> 3 models -> severity -> price, with an overlay picture per photo.

Run:
    .venv\\Scripts\\python -m src.pipeline.run_claim --split test --n 12 --car mid
Weights: env DAMAGE_WEIGHTS / PARTS_WEIGHTS / CNN_WEIGHTS (defaults in inference.py).
Output: runs/pipeline_demo/<photo>.jpg (overlays) and summary.json. CarDD photos — keep local.
"""
import argparse
import json
from dataclasses import asdict
from pathlib import Path

import cv2
import numpy as np
import pandas as pd

from src.pipeline.inference import RealAssessor
from src.pricing.engine import PriceBook, price_claim
from src.pricing.severity import SeverityConfig, assess_photo
from src.pricing.types import CarInfo

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "runs" / "pipeline_demo"
DCOL = {"dent": (191, 123, 59), "scratch": (43, 130, 217), "crack": (194, 92, 138), "glass_shatter": (91, 138, 47),
        "lamp_broken": (59, 65, 194), "tire_flat": (133, 118, 107)}


def overlay(img, det, lines):
    vis = img.copy()
    for p in det.parts:
        cs, _ = cv2.findContours(p.mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        cv2.drawContours(vis, cs, -1, (255, 255, 255), 2)
        x1, y1 = map(int, p.box[:2]); cv2.putText(vis, p.label, (x1, y1 + 18), 0, 0.6, (255, 255, 255), 2)
    for d in det.damages:
        c = DCOL.get(d.label, (0, 255, 255))
        vis[d.mask] = (0.5 * vis[d.mask] + 0.5 * np.array(c)).astype(np.uint8)
        x1, y1 = map(int, d.box[:2]); cv2.putText(vis, f"{d.label} {d.confidence:.2f}", (x1, max(15, y1 - 5)), 0, 0.6, c, 2)
    y = 25
    for ln in lines[:6]:
        txt = f"{ln.part}: {','.join(ln.damages)} {ln.severity} -> {ln.decision} " + \
              (f"JD {ln.cost_low:.0f}-{ln.cost_high:.0f}" if ln.cost_low is not None else "(expert)")
        cv2.putText(vis, txt, (10, y), 0, 0.6, (0, 0, 0), 4); cv2.putText(vis, txt, (10, y), 0, 0.6, (0, 255, 255), 1)
        y += 24
    return vis


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="test"); ap.add_argument("--n", type=int, default=12)
    ap.add_argument("--car", default="mid"); ap.add_argument("--photos", nargs="*")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if a.photos:
        files = [Path(p) for p in a.photos]
    else:
        sp = pd.read_csv(ROOT / "data/processed/cardd_split.csv", dtype={"image_id": str})
        ids = sp[sp.split == a.split].image_id.sample(a.n, random_state=3)
        files = [ROOT / f"data/processed/yolo_damage/images/{a.split}/{i}.jpg" for i in ids]
    assessor, cfg, book = RealAssessor(), SeverityConfig.load(), PriceBook()
    summary = []
    for f in files:
        img = cv2.imread(str(f))
        det = assessor.assess([img], [f.stem])[0]
        parts = assess_photo(det, cfg)
        est = price_claim(parts, CarInfo(car_class=a.car), book)
        cv2.imwrite(str(OUT / f"{f.stem}.jpg"), overlay(img, det, est.lines))
        summary.append({"photo": f.stem, "damages": [(d.label, round(d.confidence, 2)) for d in det.damages],
                        "parts": [p.label for p in det.parts], "photo_check": det.photo_check,
                        "lines": [asdict(l) for l in est.lines], "total_low": est.total_low,
                        "total_high": est.total_high, "prices_are_demo": est.prices_are_demo,
                        "warnings": getattr(est, "warnings", [])})
        print(f"{f.stem}: {len(det.damages)} damages, {len(det.parts)} parts -> "
              f"{len(est.lines)} lines, total {est.total_low}-{est.total_high} JOD (demo={est.prices_are_demo})")
    json.dump({"model_version": assessor.version, "results": summary}, open(OUT / "summary.json", "w"), indent=2, default=str)


if __name__ == "__main__":
    main()
