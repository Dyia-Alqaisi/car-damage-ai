"""Convert the raw datasets into training formats.

  data/processed/yolo_damage/   YOLO-seg, 6 damage classes (CarDD, frozen split)
  data/processed/yolo_parts/    YOLO-seg, 10 part groups (car parts, leakage-free split)
  data/processed/cnn/           multi-label CSV + negative crops for the CNN photo check

Run: .venv\\Scripts\\python src\\training\\prepare_data.py
"""
import json
import shutil
import sys
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import yaml
from ultralytics.data.converter import merge_multi_segment

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.data.load import CARDD_DIR, PARTS_DIR, PART_GROUPS, _decode_mask, load_carparts  # noqa: E402

PROC = ROOT / "data" / "processed"
DAMAGE_CLASSES = ["dent", "scratch", "crack", "glass_shatter", "lamp_broken", "tire_flat"]
PART_CLASSES = ["bumper", "door", "hood", "trunk_tailgate", "headlight", "tail_light",
                "windshield", "back_glass", "mirror", "wheel"]
MIN_FRAG = 1e-4  # drop mask fragments smaller than 0.01% of the photo
rng = np.random.default_rng(42)


def full_mask(det: dict, W: int, H: int) -> np.ndarray:
    """Place the box-cropped FiftyOne mask into a full-size mask (same rounding as FiftyOne)."""
    x, y, w, h = det["bounding_box"]
    m = _decode_mask(det["mask"])
    x0, y0 = int(round(x * W)), int(round(y * H))
    out = np.zeros((H, W), bool)
    hh, ww = min(m.shape[0], H - y0), min(m.shape[1], W - x0)
    out[y0:y0 + hh, x0:x0 + ww] = m[:hh, :ww]
    return out


def mask_to_polygon(mask: np.ndarray) -> np.ndarray | None:
    """Outer contours -> one polygon (fragments joined like Ultralytics' COCO converter), normalised 0-1."""
    H, W = mask.shape
    cs, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    segs = []
    for c in cs:
        if cv2.contourArea(c) < MIN_FRAG * H * W or len(c) < 3:
            continue
        c = cv2.approxPolyDP(c, 0.002 * cv2.arcLength(c, True), True)
        if len(c) >= 3:
            segs.append(c.reshape(-1, 2).astype(float).flatten().tolist())
    if not segs:
        return None
    if len(segs) > 1:
        poly = np.concatenate(merge_multi_segment(segs), axis=0)
    else:
        poly = np.array(segs[0]).reshape(-1, 2)
    return poly / np.array([W, H])


def write_yaml(root: Path, names: list[str]):
    yaml.safe_dump({"path": ".", "train": "images/train", "val": "images/val", "test": "images/test",
                    "names": dict(enumerate(names))}, open(root / "data.yaml", "w"), sort_keys=False)


# ------------------------------------------------------------------ CarDD
def prepare_damage():
    out = PROC / "yolo_damage"
    shutil.rmtree(out, ignore_errors=True)
    split = pd.read_csv(PROC / "cardd_split.csv", dtype={"image_id": str}).set_index("image_id").split
    samples = json.load(open(CARDD_DIR / "samples.json", encoding="utf-8"))["samples"]
    ious, n_inst, n_frag_merged = [], 0, 0
    for s in samples:
        iid = Path(s["filepath"]).stem
        sp = split[iid]
        W, H = s["metadata"]["width"], s["metadata"]["height"]
        (out / "images" / sp).mkdir(parents=True, exist_ok=True)
        (out / "labels" / sp).mkdir(parents=True, exist_ok=True)
        shutil.copy2(CARDD_DIR / s["filepath"], out / "images" / sp / f"{iid}.jpg")
        lines = []
        for det in s["segmentations"]["detections"]:
            m = full_mask(det, W, H)
            poly = mask_to_polygon(m)
            if poly is None:
                continue
            cls = DAMAGE_CLASSES.index(det["label"].replace(" ", "_"))
            lines.append(f"{cls} " + " ".join(f"{v:.6f}" for v in poly.clip(0, 1).flatten()))
            n_inst += 1
            if len(ious) < 400 and rng.random() < 0.2:  # sanity check: polygon back to mask
                back = np.zeros((H, W), np.uint8)
                cv2.fillPoly(back, [(poly * [W, H]).round().astype(np.int32)], 1)
                inter, union = (back.astype(bool) & m).sum(), (back.astype(bool) | m).sum()
                ious.append(inter / union)
        (out / "labels" / sp / f"{iid}.txt").write_text("\n".join(lines))
    write_yaml(out, DAMAGE_CLASSES)
    ious = np.array(ious)
    print(f"[damage] {len(samples)} photos, {n_inst} instances. Polygon vs mask IoU: "
          f"median {np.median(ious):.3f}, 5th pct {np.percentile(ious, 5):.3f}, min {ious.min():.3f} (n={len(ious)})")


# -------------------------------------------------------------- car parts
def prepare_parts():
    out = PROC / "yolo_parts"
    shutil.rmtree(out, ignore_errors=True)
    names = yaml.safe_load(open(PARTS_DIR / "carparts-seg.yaml", encoding="utf-8"))["names"]
    split = pd.read_csv(PROC / "carparts_split.csv").set_index("image_id").clean_split
    counts = {c: 0 for c in PART_CLASSES}
    for sp_old in ["train", "val", "test"]:
        for img in (PARTS_DIR / "images" / sp_old).iterdir():
            sp = split[img.stem]
            (out / "images" / sp).mkdir(parents=True, exist_ok=True)
            (out / "labels" / sp).mkdir(parents=True, exist_ok=True)
            shutil.copy2(img, out / "images" / sp / img.name)
            lines = []
            src = PARTS_DIR / "labels" / sp_old / (img.stem + ".txt")
            for line in src.read_text().splitlines() if src.exists() else []:
                v = line.split()
                if not v:
                    continue
                g = PART_GROUPS[names[int(v[0])]]
                if g == "drop":
                    continue
                counts[g] += 1
                lines.append(" ".join([str(PART_CLASSES.index(g))] + v[1:]))
            (out / "labels" / sp / (img.stem + ".txt")).write_text("\n".join(lines))
    write_yaml(out, PART_CLASSES)
    print(f"[parts] instances per class: {counts}")


# -------------------------------------------------------------- CNN set
def prepare_cnn():
    out = PROC / "cnn"
    shutil.rmtree(out, ignore_errors=True)
    (out / "neg_crops").mkdir(parents=True)
    split = pd.read_csv(PROC / "cardd_split.csv", dtype={"image_id": str}).set_index("image_id").split
    samples = json.load(open(CARDD_DIR / "samples.json", encoding="utf-8"))["samples"]
    rows = []
    for s in samples:
        iid = Path(s["filepath"]).stem
        W, H = s["metadata"]["width"], s["metadata"]["height"]
        dets = s["detections"]["detections"]
        labels = {c: 0 for c in DAMAGE_CLASSES}
        for d in dets:
            labels[d["label"].replace(" ", "_")] = 1
        rows.append({"path": f"yolo_damage/images/{split[iid]}/{iid}.jpg", "split": split[iid],
                     "source": "cardd", "group": iid, **labels})
        # negative crop: square-ish region at least 64 px away from every damage box
        boxes = [(d["bounding_box"][0] * W - 64, d["bounding_box"][1] * H - 64,
                  (d["bounding_box"][0] + d["bounding_box"][2]) * W + 64,
                  (d["bounding_box"][1] + d["bounding_box"][3]) * H + 64) for d in dets]
        for _ in range(40):
            side = int(rng.uniform(0.35, 0.6) * min(W, H))
            x0, y0 = int(rng.integers(0, W - side + 1)), int(rng.integers(0, H - side + 1))
            if all(x0 + side < bx0 or x0 > bx1 or y0 + side < by0 or y0 > by1 for bx0, by0, bx1, by1 in boxes):
                img = cv2.imread(str(CARDD_DIR / s["filepath"]))
                p = out / "neg_crops" / f"{iid}_neg.jpg"
                cv2.imwrite(str(p), img[y0:y0 + side, x0:x0 + side])
                rows.append({"path": f"cnn/neg_crops/{p.name}", "split": split[iid], "source": "cardd_crop",
                             "group": iid, **{c: 0 for c in DAMAGE_CLASSES}})
                break
    # one copy of each car-parts original (intact cars), same leakage-free split
    pimg, _, _ = load_carparts()
    psplit = pd.read_csv(PROC / "carparts_split.csv").set_index("image_id").clean_split
    for src, g in pimg.groupby("source"):
        r = g.iloc[0]
        rows.append({"path": f"yolo_parts/images/{psplit[r.image_id]}/{Path(r.file).name}",
                     "split": psplit[r.image_id], "source": "carparts", "group": src,
                     **{c: 0 for c in DAMAGE_CLASSES}})
    df = pd.DataFrame(rows)
    df.to_csv(out / "labels.csv", index=False)
    print("[cnn] rows per source and split:")
    print(pd.crosstab(df.source, df.split))




def crop_aware_cnn_labels():
    """CNN uses a centre square crop for every photo (no padding/stretch shortcut).
    A CarDD damage counts as present only if >= 40% of its box lies inside that crop."""
    lab = pd.read_csv(PROC / "cnn" / "labels.csv")
    dmg = pd.read_csv(PROC / "cardd_damages.csv", dtype={"image_id": str})
    sizes = pd.read_csv(PROC / "cardd_sizes.csv", dtype={"image_id": str}).set_index("image_id")
    changed = 0
    for i, r in lab[lab.source == "cardd"].iterrows():
        W, H = sizes.loc[r.group, ["width", "height"]]
        s = min(W, H); cx0, cy0 = (W - s) / 2, (H - s) / 2
        new = {c: 0 for c in DAMAGE_CLASSES}
        for d in dmg[dmg.image_id == r.group].itertuples():
            x0, y0, x1, y1 = d.x * W, d.y * H, (d.x + d.w) * W, (d.y + d.h) * H
            ix = max(0, min(x1, cx0 + s) - max(x0, cx0)); iy = max(0, min(y1, cy0 + s) - max(y0, cy0))
            if ix * iy >= 0.4 * (x1 - x0) * (y1 - y0):
                new[d.label.replace(" ", "_")] = 1
        changed += any(new[c] != r[c] for c in DAMAGE_CLASSES)
        for c in DAMAGE_CLASSES:
            lab.at[i, c] = new[c]
    lab["any_damage"] = lab[DAMAGE_CLASSES].max(axis=1)
    lab.to_csv(PROC / "cnn" / "labels.csv", index=False)
    print(f"[cnn] crop-aware labels: {changed} CarDD photos changed; "
          f"{int(((lab.source == 'cardd') & (lab.any_damage == 0)).sum())} CarDD photos have no damage left in the crop")


def save_cardd_sizes():
    from src.data.load import load_cardd
    im, _ = load_cardd(with_masks=False)
    im[["image_id", "width", "height"]].to_csv(PROC / "cardd_sizes.csv", index=False)


if __name__ == "__main__":
    prepare_damage()
    prepare_parts()
    prepare_cnn()
    save_cardd_sizes()
    crop_aware_cnn_labels()  # must run after prepare_cnn (fixed after Codex review round 2)
