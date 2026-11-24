"""Shortcut test for the CNN gate.

The 'clean' examples are zoomed crops (and photos from another dataset), so a high
gate AUC could come from zoom/blur/dataset style instead of damage. Here we build
**damage crops with the same size distribution** as the clean crops, from the same
val/test photos, and compare. If the AUC on matched crops stays high, the model
looks at damage; if it collapses, it learned a shortcut.

Run: .venv\\Scripts\\python -m src.evaluation.cnn_shortcut_test
"""
import json
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.metrics import roc_auc_score
from torchvision import models

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / "data" / "processed"
CLASSES = ["dent", "scratch", "crack", "glass_shatter", "lamp_broken", "tire_flat"]
rng = np.random.default_rng(7)


def load_model(dev):
    m = models.efficientnet_b0()
    m.classifier[1] = nn.Linear(m.classifier[1].in_features, len(CLASSES))
    m.load_state_dict(torch.load(ROOT / "runs/cnn/best.pt", map_location="cpu"))
    return m.eval().to(dev)


def prep(img_bgr):
    from PIL import Image
    from src.training.train_cnn import preprocess
    return preprocess(Image.fromarray(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)))


def main():
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    model = load_model(dev)
    lab = pd.read_csv(PROC / "cnn" / "labels.csv")
    dmg = pd.read_csv(PROC / "cardd_damages.csv", dtype={"image_id": str})
    sizes = pd.read_csv(PROC / "cardd_sizes.csv", dtype={"image_id": str}).set_index("image_id")
    rows = []
    for split in ["val", "test"]:
        # clean crops already exist; make one matched damage crop per photo
        for r in lab[(lab.split == split) & (lab.source == "cardd")].itertuples():
            d = dmg[(dmg.image_id == r.group) & (dmg.box_area_pct < 25)]
            if d.empty:
                continue
            d = d.sample(1, random_state=int(rng.integers(1e6))).iloc[0]
            W, H = sizes.loc[r.group, ["width", "height"]]
            side = int(rng.uniform(0.35, 0.6) * min(W, H))
            cx, cy = (d.x + d.w / 2) * W, (d.y + d.h / 2) * H
            x0 = int(np.clip(cx - side / 2, 0, W - side)); y0 = int(np.clip(cy - side / 2, 0, H - side))
            img = cv2.imread(str(PROC / r.path))
            rows.append({"split": split, "kind": "damage_crop", "y": 1, "img": img[y0:y0 + side, x0:x0 + side]})
        for r in lab[(lab.split == split) & (lab.source != "cardd")].itertuples():
            rows.append({"split": split, "kind": r.source, "y": 0, "img": cv2.imread(str(PROC / r.path))})
        for r in lab[(lab.split == split) & (lab.source == "cardd")].itertuples():
            rows.append({"split": split, "kind": "full_photo", "y": int(r.any_damage), "img": cv2.imread(str(PROC / r.path))})
    with torch.no_grad():
        for i in range(0, len(rows), 64):
            x = torch.stack([prep(r["img"]) for r in rows[i:i + 64]]).to(dev)
            p = torch.sigmoid(model(x)).max(1).values.cpu().numpy()
            for r, v in zip(rows[i:i + 64], p):
                r["p"] = float(v); r.pop("img")
    df = pd.DataFrame(rows)
    res = {}
    for split in ["val", "test", "both"]:
        s_ = df if split == "both" else df[df.split == split]
        m = s_[(s_.kind == "damage_crop") | (s_.kind == "cardd_crop")]
        res[f"MATCHED crops, {split}"] = {"auc": round(float(roc_auc_score(m.y, m.p)), 4), "n_pos": int(m.y.sum()), "n_neg": int((1 - m.y).sum())}
    for name, pos, neg in [("original gate: full photos vs all clean", "full_photo", ["cardd_crop", "carparts"]),
                           ("MATCHED: damage crops vs clean crops (same zoom)", "damage_crop", ["cardd_crop"]),
                           ("full photos vs intact cars only", "full_photo", ["carparts"])]:
        s = df[(df.kind == pos) & (df.y == 1) | df.kind.isin(neg)]
        res[name] = {"auc": round(float(roc_auc_score(s.y, s.p)), 4), "n_pos": int(s.y.sum()), "n_neg": int((1 - s.y).sum())}
    res["mean score by kind"] = df.groupby("kind").p.mean().round(3).to_dict()
    json.dump(res, open(ROOT / "runs/cnn/shortcut_test.json", "w"), indent=2)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
