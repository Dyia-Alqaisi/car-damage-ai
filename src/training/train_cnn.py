"""M1 — CNN photo check (EfficientNet-B0, multi-label, transfer learning).

Runs inside Modal (see modal_app.py) or locally:
    python src/training/train_cnn.py --data data/processed --out runs/cnn
"""
import argparse
import os
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from PIL import Image
from sklearn.metrics import f1_score, roc_auc_score
from torch.utils.data import DataLoader, Dataset
from torchvision import models, transforms as T

CLASSES = ["dent", "scratch", "crack", "glass_shatter", "lamp_broken", "tire_flat"]
SIZE = 384


def centre_square(im: Image.Image) -> Image.Image:
    w, h = im.size
    s = min(w, h)
    return im.crop(((w - s) // 2, (h - s) // 2, (w - s) // 2 + s, (h - s) // 2 + s))


def preprocess(im: Image.Image) -> torch.Tensor:
    """Exact eval-time preprocessing (shared with inference and tests)."""
    tf = T.Compose([T.Resize((SIZE, SIZE)), T.ToTensor(), T.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])])
    return tf(centre_square(im.convert("RGB")))


class CnnSet(Dataset):
    def __init__(self, df, root, train):
        self.df, self.root = df.reset_index(drop=True), Path(root)
        norm = T.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
        aug = [T.RandomHorizontalFlip(), T.RandomAffine(5, translate=(0.05, 0.05), scale=(0.9, 1.1)),
               T.ColorJitter(0.3, 0.3, 0.3, 0.03)] if train else []
        self.tf = T.Compose([T.Resize((SIZE, SIZE)), *aug, T.ToTensor(), norm])

    def __len__(self):
        return len(self.df)

    def __getitem__(self, i):
        r = self.df.iloc[i]
        im = centre_square(Image.open(self.root / r.path).convert("RGB"))
        return self.tf(im), torch.tensor(r[CLASSES].values.astype(np.float32))


def evaluate(model, loader, dev, fixed_threshold: float | None = None):
    model.eval()
    ps, ys = [], []
    with torch.no_grad(), torch.autocast(dev, enabled=dev == "cuda"):
        for x, y in loader:
            ps.append(torch.sigmoid(model(x.to(dev))).float().cpu())
            ys.append(y)
    p, y = torch.cat(ps).numpy(), torch.cat(ys).numpy()
    per = {c: {"auc": float(roc_auc_score(y[:, k], p[:, k])) if 0 < y[:, k].sum() < len(y) else None,
               "f1@0.5": float(f1_score(y[:, k], p[:, k] > 0.5, zero_division=0)), "positives": int(y[:, k].sum())}
           for k, c in enumerate(CLASSES)}
    any_y, any_p = y.max(1), p.max(1)
    gate = {"auc": float(roc_auc_score(any_y, any_p))}
    # threshold for >= 95% recall of damaged photos
    ths = np.sort(any_p[any_y == 1])
    th = fixed_threshold if fixed_threshold is not None else (float(ths[int(0.05 * len(ths))]) if len(ths) else 0.5)
    pred = any_p >= th
    gate.update({"threshold_95_recall": th, "recall": float(pred[any_y == 1].mean()),
                 "false_alarm_rate": float(pred[any_y == 0].mean()), "n_damaged": int(any_y.sum()),
                 "n_clean": int((1 - any_y).sum())})
    mean_auc = float(np.mean([v["auc"] for v in per.values() if v["auc"] is not None]))
    return {"mean_auc": mean_auc, "per_class": per, "gate": gate}


def main(data: str, out: str, epochs: int = 25, head_epochs: int = 3, bs: int = 48, seed: int = 42):
    torch.manual_seed(seed); np.random.seed(seed)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(Path(data) / "cnn" / "labels.csv")
    tr, va, te = (df[df.split == s] for s in ["train", "val", "test"])
    pos = tr[CLASSES].sum().values
    pos_weight = torch.tensor((len(tr) - pos) / np.maximum(pos, 1), dtype=torch.float32).clamp(max=20).to(dev)
    mk = lambda d, t: DataLoader(CnnSet(d, data, t), batch_size=bs, shuffle=t, num_workers=0 if os.name == "nt" else 8, pin_memory=True)
    dl_tr, dl_va, dl_te = mk(tr, True), mk(va, False), mk(te, False)

    model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.IMAGENET1K_V1)
    model.classifier[1] = nn.Linear(model.classifier[1].in_features, len(CLASSES))
    model.to(dev)
    crit = nn.BCEWithLogitsLoss(pos_weight=pos_weight)
    scaler = torch.amp.GradScaler(enabled=dev == "cuda")
    best, log = -1, []
    for ep in range(epochs):
        head_only = ep < head_epochs
        for name, p in model.named_parameters():
            p.requires_grad = (not head_only) or name.startswith("classifier")
        if ep in (0, head_epochs):
            lr = 1e-3 if head_only else 3e-4
            opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=lr, weight_decay=1e-4)
            sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=(head_epochs if head_only else epochs - head_epochs) * len(dl_tr))
        model.train(); t0, tot = time.time(), 0.0
        for x, y in dl_tr:
            x, y = x.to(dev), y.to(dev)
            y_s = y * 0.95 + 0.025  # label smoothing 0.05
            with torch.autocast(dev, enabled=dev == "cuda"):
                loss = crit(model(x), y_s)
            opt.zero_grad(); scaler.scale(loss).backward(); scaler.step(opt); scaler.update(); sched.step()
            tot += loss.item() * len(x)
        m = evaluate(model, dl_va, dev)
        log.append({"epoch": ep + 1, "train_loss": tot / len(tr), "val_mean_auc": m["mean_auc"],
                    "val_gate_auc": m["gate"]["auc"], "secs": time.time() - t0})
        print(json.dumps(log[-1]))
        if m["mean_auc"] > best:
            best = m["mean_auc"]
            torch.save(model.state_dict(), out / "best.pt")
            json.dump(m, open(out / "val_metrics.json", "w"), indent=2)
    pd.DataFrame(log).to_csv(out / "history.csv", index=False)
    model.load_state_dict(torch.load(out / "best.pt", map_location=dev))
    val_th = json.load(open(out / "val_metrics.json"))["gate"]["threshold_95_recall"]
    # test touched once, at the threshold chosen on validation (fixed after Codex review round 2)
    json.dump(evaluate(model, dl_te, dev, fixed_threshold=val_th), open(out / "test_metrics.json", "w"), indent=2)
    print("done; best val mean AUC", best)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/processed")
    ap.add_argument("--out", default="runs/cnn")
    ap.add_argument("--epochs", type=int, default=25)
    a = ap.parse_args()
    main(a.data, a.out, a.epochs)
