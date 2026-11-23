"""Explore both datasets and save charts + a summary for the report.

Run:  .venv\\Scripts\\python src\\data\\explore.py
Output: reports/figures/*.png and reports/data_summary.json
"""
import json
import random
from collections import Counter
from pathlib import Path

import cv2
import matplotlib
import numpy as np
import yaml

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
FIG = ROOT / "reports" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
random.seed(7)

DAMAGE_COLORS = {
    "dent": "#3b7bbf", "scratch": "#d9822b", "crack": "#8a5cc2",
    "glass shatter": "#2f8a5b", "lamp broken": "#c2413b", "tire flat": "#6b7685",
}


def bar(counts: dict, title: str, path: Path, color="#2c4a6e", horizontal=False):
    names, vals = zip(*sorted(counts.items(), key=lambda kv: -kv[1]))
    fig, ax = plt.subplots(figsize=(8, max(3, 0.32 * len(names))) if horizontal else (8, 4))
    cols = [DAMAGE_COLORS.get(n, color) for n in names]
    if horizontal:
        ax.barh(names[::-1], vals[::-1], color=cols[::-1])
        for i, v in enumerate(vals[::-1]):
            ax.text(v, i, f" {v:,}", va="center", fontsize=8)
    else:
        ax.bar(names, vals, color=cols)
        for i, v in enumerate(vals):
            ax.text(i, v, f"{v:,}", ha="center", va="bottom", fontsize=9)
        plt.xticks(rotation=20)
    ax.set_title(title)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


# ---------------------------------------------------------------- CarDD
def load_cardd():
    """Read the FiftyOne export: one record per image with polygon/mask detections."""
    base = RAW / "cardd_hf"
    samples = json.load(open(base / "samples.json", encoding="utf-8"))["samples"]
    images = []
    for s in samples:
        # "detections" = boxes; "segmentations" holds the same damages again with masks
        dets = [{"label": d["label"], "box": d["bounding_box"]}  # [x, y, w, h] 0-1
                for d in (s.get("detections") or {}).get("detections", [])]
        meta = s.get("metadata") or {}
        images.append({"file": base / s["filepath"], "w": meta.get("width"), "h": meta.get("height"), "dets": dets})
    return images


def explore_cardd(summary: dict):
    imgs = load_cardd()
    labels = Counter(d["label"] for im in imgs for d in im["dets"])
    per_img = Counter(len(im["dets"]) for im in imgs)
    areas = {lab: [] for lab in labels}
    for im in imgs:
        for d in im["dets"]:
            areas[d["label"]].append(d["box"][2] * d["box"][3] * 100)  # % of image

    bar(dict(labels), "CarDD: damages per type", FIG / "cardd_class_counts.png")

    fig, ax = plt.subplots(figsize=(8, 4))
    order = sorted(areas, key=lambda k: np.median(areas[k]))
    ax.boxplot([areas[k] for k in order], showfliers=False, patch_artist=True,
               boxprops=dict(facecolor="#e3eaf3"))
    ax.set_xticks(range(1, len(order) + 1), order, rotation=20)
    ax.set_ylabel("box size (% of photo)")
    ax.set_title("CarDD: how big each damage type is")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(FIG / "cardd_damage_size.png", dpi=130); plt.close(fig)

    bar({f"{k} damage" + ("s" if k != 1 else ""): v for k, v in sorted(per_img.items()) if k <= 8},
        "CarDD: damages per photo", FIG / "cardd_damages_per_photo.png")

    # example grid with boxes
    picks = random.sample([im for im in imgs if im["dets"]], 9)
    fig, axes = plt.subplots(3, 3, figsize=(12, 9))
    for ax, im in zip(axes.flat, picks):
        img = cv2.cvtColor(cv2.imread(str(im["file"])), cv2.COLOR_BGR2RGB)
        h, w = img.shape[:2]
        ax.imshow(img)
        for d in im["dets"]:
            x, y, bw, bh = d["box"]
            c = DAMAGE_COLORS.get(d["label"], "yellow")
            ax.add_patch(plt.Rectangle((x * w, y * h), bw * w, bh * h, fill=False, lw=2, color=c))
            ax.text(x * w, y * h, d["label"], color="white", fontsize=8, backgroundcolor=c)
        ax.axis("off")
    fig.suptitle("CarDD examples (research use only, do not publish)")
    fig.tight_layout(); fig.savefig(FIG / "cardd_examples.png", dpi=110); plt.close(fig)

    sizes = [(im["w"], im["h"]) for im in imgs if im["w"]]
    summary["cardd"] = {
        "images": len(imgs),
        "damages": sum(labels.values()),
        "per_class": dict(labels.most_common()),
        "avg_damages_per_image": round(sum(labels.values()) / len(imgs), 2),
        "median_box_pct_of_image": {k: round(float(np.median(v)), 1) for k, v in areas.items()},
        "median_resolution": [int(np.median([s[0] for s in sizes])), int(np.median([s[1] for s in sizes]))] if sizes else None,
    }


# ---------------------------------------------------------- car parts
def explore_carparts(summary: dict):
    base = RAW / "carparts-seg"
    names = yaml.safe_load(open(base / "carparts-seg.yaml", encoding="utf-8"))["names"]
    split_counts, cls = {}, Counter()
    for split in ["train", "val", "test"]:
        files = list((base / "labels" / split).glob("*.txt"))
        split_counts[split] = len(list((base / "images" / split).iterdir()))
        for f in files:
            for line in f.read_text().splitlines():
                if line.strip():
                    cls[names[int(line.split()[0])]] += 1
    bar(dict(cls), "Car parts: labelled parts per type", FIG / "carparts_class_counts.png", horizontal=True)

    # example grid with polygons
    imgs = random.sample(list((base / "images" / "train").iterdir()), 6)
    fig, axes = plt.subplots(2, 3, figsize=(12, 7))
    cmap = plt.get_cmap("tab20")
    for ax, p in zip(axes.flat, imgs):
        img = cv2.cvtColor(cv2.imread(str(p)), cv2.COLOR_BGR2RGB)
        h, w = img.shape[:2]
        ax.imshow(img)
        lab = base / "labels" / "train" / (p.stem + ".txt")
        for line in lab.read_text().splitlines() if lab.exists() else []:
            v = line.split()
            c, pts = int(v[0]), np.array(v[1:], float).reshape(-1, 2) * [w, h]
            ax.fill(pts[:, 0], pts[:, 1], alpha=0.35, color=cmap(c % 20))
            cx, cy = pts.mean(0)
            ax.text(cx, cy, names[c], fontsize=7, color="white", backgroundcolor=cmap(c % 20))
        ax.axis("off")
    fig.suptitle("Car-parts dataset examples")
    fig.tight_layout(); fig.savefig(FIG / "carparts_examples.png", dpi=110); plt.close(fig)

    summary["carparts"] = {"images_per_split": split_counts, "parts": sum(cls.values()),
                           "classes": len(names), "per_class": dict(cls.most_common())}


if __name__ == "__main__":
    out = {}
    explore_carparts(out)
    explore_cardd(out)
    (ROOT / "reports" / "data_summary.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))
