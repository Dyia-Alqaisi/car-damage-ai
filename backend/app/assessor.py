"""Replace via ASSESSOR_FACTORY=src.pipeline.inference:RealAssessor when ready."""
from typing import Protocol

import numpy as np

from src.pricing.types import Instance, PhotoDetections


class Assessor(Protocol):
    def assess(self, images: list[np.ndarray], photo_ids: list[str]) -> list[PhotoDetections]: ...


class FakeAssessor:
    model_version = "fake-deterministic-v1"

    def assess(self, images: list[np.ndarray], photo_ids: list[str]) -> list[PhotoDetections]:
        output = []
        for image, photo_id in zip(images, photo_ids, strict=True):
            h, w = image.shape[:2]
            part = np.zeros((h, w), dtype=bool)
            part[h // 8:max(h // 8 + 1, h * 7 // 8), w // 8:max(w // 8 + 1, w * 7 // 8)] = True
            damage = np.zeros_like(part)
            damage[h // 3:max(h // 3 + 1, h // 2), w // 3:max(w // 3 + 1, w // 2)] = True
            output.append(PhotoDetections(photo_id, w, h,
                [Instance("dent", .95, damage, (w / 3, h / 3, w / 2, h / 2))],
                [Instance("door", .95, part, (w / 8, h / 8, w * 7 / 8, h * 7 / 8))],
                {"damage_prob": .95, "per_class": {"dent": .95}, "shadow_mode": True}))
        return output
