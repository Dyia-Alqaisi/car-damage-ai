"""Load both datasets into simple pandas tables (one row per labelled object).

Used by the EDA notebooks and later by the training-data conversion.
"""
import base64
import io
import json
import re
import zlib
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
CARDD_DIR = RAW / "cardd_hf"
PARTS_DIR = RAW / "carparts-seg"

CARDD_CLASSES = ["dent", "scratch", "crack", "glass shatter", "lamp broken", "tire flat"]


def _decode_mask(m: dict) -> np.ndarray:
    """FiftyOne stores each mask as zlib-compressed .npy bytes, cropped to the box."""
    raw = zlib.decompress(base64.b64decode(m["$binary"]["base64"]))
    return np.load(io.BytesIO(raw))


def load_cardd(with_masks: bool = True) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (images, damages).

    images:  one row per photo  -> image_id, file, width, height, n_damages
    damages: one row per damage -> image_id, label, x, y, w, h (0-1, top-left),
             box_area_pct, mask_fill (share of the box that is damage), mask_area_pct
    """
    samples = json.load(open(CARDD_DIR / "samples.json", encoding="utf-8"))["samples"]
    img_rows, dmg_rows = [], []
    for s in samples:
        image_id = Path(s["filepath"]).stem
        meta = s.get("metadata") or {}
        segs = (s.get("segmentations") or {}).get("detections", [])
        dets = segs or (s.get("detections") or {}).get("detections", [])
        for d in dets:
            x, y, w, h = d["bounding_box"]
            row = {"image_id": image_id, "label": d["label"], "x": x, "y": y, "w": w, "h": h,
                   "box_area_pct": 100 * w * h}
            if with_masks and "mask" in d:
                m = _decode_mask(d["mask"])
                row["mask_fill"] = float(m.mean())
                row["mask_area_pct"] = row["box_area_pct"] * row["mask_fill"]
            dmg_rows.append(row)
        img_rows.append({"image_id": image_id, "file": str(CARDD_DIR / s["filepath"]),
                         "width": meta.get("width"), "height": meta.get("height"), "n_damages": len(dets)})
    return pd.DataFrame(img_rows), pd.DataFrame(dmg_rows)


def load_carparts() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Return (images, parts, names) for the YOLO-format car-parts dataset.

    images: image_id, split, file, source (original photo before Roboflow augmentation), n_parts
    parts:  image_id, split, label, polygon area (0-1 of image), centre x/y
    """
    names = yaml.safe_load(open(PARTS_DIR / "carparts-seg.yaml", encoding="utf-8"))["names"]
    img_rows, part_rows = [], []
    for split in ["train", "val", "test"]:
        for img in sorted((PARTS_DIR / "images" / split).iterdir()):
            lab = PARTS_DIR / "labels" / split / (img.stem + ".txt")
            # Roboflow names files "<original>_jpg.rf.<hash>.jpg": same original = same car photo
            source = re.split(r"_(?:jpg|jpeg|png)\.rf\.", img.stem, flags=re.I)[0]
            lines = [l.split() for l in lab.read_text().splitlines() if l.strip()] if lab.exists() else []
            for v in lines:
                pts = np.array(v[1:], float).reshape(-1, 2)
                xs, ys = pts[:, 0], pts[:, 1]
                area = 0.5 * abs(np.dot(xs, np.roll(ys, 1)) - np.dot(ys, np.roll(xs, 1)))
                part_rows.append({"image_id": img.stem, "split": split, "label": names[int(v[0])],
                                  "area_pct": 100 * area, "cx": xs.mean(), "cy": ys.mean()})
            img_rows.append({"image_id": img.stem, "split": split, "file": str(img), "source": source,
                             "has_label_file": lab.exists(), "n_parts": len(lines)})
    return pd.DataFrame(img_rows), pd.DataFrame(part_rows), names


# Part names -> price groups (left/right/front/back do not change the repair price type)
PART_GROUPS = {
    "front_bumper": "bumper", "back_bumper": "bumper",
    "front_door": "door", "back_door": "door", "front_left_door": "door", "front_right_door": "door",
    "back_left_door": "door", "back_right_door": "door",
    "hood": "hood", "trunk": "trunk_tailgate", "tailgate": "trunk_tailgate",
    "front_light": "headlight", "front_left_light": "headlight", "front_right_light": "headlight",
    "back_light": "tail_light", "back_left_light": "tail_light", "back_right_light": "tail_light",
    "front_glass": "windshield", "back_glass": "back_glass",
    "left_mirror": "mirror", "right_mirror": "mirror",
    "wheel": "wheel", "object": "drop",
}
