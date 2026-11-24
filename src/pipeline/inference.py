"""RealAssessor — runs the three trained models on photos and returns PhotoDetections.

Model files (download from Modal with `modal volume get car-damage-data /runs runs`):
    runs/damage/weights/best.pt   M2 damage segmenter
    runs/parts/weights/best.pt    M3 part segmenter
    runs/cnn/best.pt              M1 CNN photo check (shadow mode)

Contract: docs/interfaces.md section 1.
"""
from __future__ import annotations

import os
from pathlib import Path

import cv2
import numpy as np

from src.pricing.types import Instance, PhotoDetections

ROOT = Path(__file__).resolve().parents[2]
DAMAGE_W = Path(os.getenv("DAMAGE_WEIGHTS", ROOT / "runs/damage/weights/best.pt"))
PARTS_W = Path(os.getenv("PARTS_WEIGHTS", ROOT / "runs/parts/weights/best.pt"))
CNN_W = Path(os.getenv("CNN_WEIGHTS", ROOT / "runs/cnn/best.pt"))

DAMAGE_CONF, PART_CONF = 0.25, 0.30  # provisional; tuned on validation in phase 6
DAMAGE_IMGSZ, PARTS_IMGSZ = 1024, 640
CNN_CLASSES = ["dent", "scratch", "crack", "glass_shatter", "lamp_broken", "tire_flat"]


def model_version() -> str:
    def tag(p: Path) -> str:
        return f"{p.parent.parent.name if p.parent.name == 'weights' else p.parent.name}@{int(p.stat().st_mtime)}" if p.exists() else "missing"
    return f"damage={tag(DAMAGE_W)};parts={tag(PARTS_W)};cnn={tag(CNN_W)}"


class RealAssessor:
    def __init__(self, device: str | None = None):
        import torch
        from ultralytics import YOLO

        self.device = device or ("cuda:0" if torch.cuda.is_available() else "cpu")
        self.damage = YOLO(str(DAMAGE_W))
        self.parts = YOLO(str(PARTS_W))
        self.cnn = self._load_cnn() if CNN_W.exists() else None
        self.version = model_version()

    def _load_cnn(self):
        import torch
        import torch.nn as nn
        from torchvision import models

        m = models.efficientnet_b0()
        m.classifier[1] = nn.Linear(m.classifier[1].in_features, len(CNN_CLASSES))
        m.load_state_dict(torch.load(CNN_W, map_location="cpu"))
        return m.eval().to(self.device)

    @staticmethod
    def _instances(result, H: int, W: int) -> list[Instance]:
        out = []
        if result.masks is None:
            return out
        names = result.names
        # masks.data is at model resolution; resize each to the photo size
        for k in range(len(result.boxes)):
            m = result.masks.data[k].cpu().numpy()
            m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR) > 0.5 if m.shape != (H, W) else m > 0.5
            x1, y1, x2, y2 = result.boxes.xyxy[k].tolist()
            out.append(Instance(label=names[int(result.boxes.cls[k])], confidence=float(result.boxes.conf[k]),
                                mask=m, box=(x1, y1, x2, y2)))
        return out

    def _photo_check(self, img_bgr: np.ndarray) -> dict:
        if self.cnn is None:
            return {"damage_prob": None, "per_class": {}, "shadow_mode": True, "available": False}
        import torch

        h, w = img_bgr.shape[:2]
        s = min(h, w)
        crop = img_bgr[(h - s) // 2:(h - s) // 2 + s, (w - s) // 2:(w - s) // 2 + s]
        x = cv2.resize(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB), (384, 384)).astype(np.float32) / 255
        x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
        t = torch.from_numpy(x.transpose(2, 0, 1)).float()[None].to(self.device)
        with torch.no_grad():
            p = torch.sigmoid(self.cnn(t))[0].cpu().numpy()
        return {"damage_prob": float(p.max()), "per_class": dict(zip(CNN_CLASSES, map(float, p))),
                "shadow_mode": True, "available": True}

    def assess(self, images: list[np.ndarray], photo_ids: list[str]) -> list[PhotoDetections]:
        """images: BGR uint8 arrays (as read by cv2)."""
        out = []
        for img, pid in zip(images, photo_ids):
            H, W = img.shape[:2]
            rd = self.damage.predict(img, imgsz=DAMAGE_IMGSZ, conf=DAMAGE_CONF, retina_masks=True,
                                     device=self.device, verbose=False)[0]
            rp = self.parts.predict(img, imgsz=PARTS_IMGSZ, conf=PART_CONF, retina_masks=True,
                                    device=self.device, verbose=False)[0]
            out.append(PhotoDetections(photo_id=pid, width=W, height=H,
                                       damages=self._instances(rd, H, W), parts=self._instances(rp, H, W),
                                       photo_check=self._photo_check(img)))
        return out


if __name__ == "__main__":  # quick manual test: python -m src.pipeline.inference photo.jpg
    import sys

    a = RealAssessor()
    for p in sys.argv[1:]:
        d = a.assess([cv2.imread(p)], [Path(p).stem])[0]
        print(p, [(i.label, round(i.confidence, 2)) for i in d.damages], [i.label for i in d.parts], d.photo_check)
