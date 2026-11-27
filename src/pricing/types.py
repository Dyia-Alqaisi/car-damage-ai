from dataclasses import dataclass, field

import numpy as np


@dataclass
class Instance:
    label: str
    confidence: float
    mask: np.ndarray
    box: tuple[float, float, float, float]


@dataclass
class PhotoDetections:
    photo_id: str
    width: int
    height: int
    damages: list[Instance]
    parts: list[Instance]
    photo_check: dict


@dataclass
class CarInfo:
    car_class: str
    make: str = ""
    model: str = ""
    year: int | None = None
    part_quality: str = "new"


@dataclass
class DamagedPart:
    part: str
    part_instance_index: int
    photo_id: str
    damages: list[str]
    damage_ratio: float
    severity: str
    decision: str
    reasons: list[str] = field(default_factory=list)
    # Optional caller-supplied side distinguishes repeated labels across photos.
    side: str | None = None
    # Effective CSV lookups; excludes ignored cross-family spillover.
    rule_severities: dict[str, str] | None = None
    needs_expert_confirmation: bool = False


@dataclass
class EstimateLine:
    part: str
    damages: list[str]
    severity: str
    decision: str
    cost_low: float | None
    cost_high: float | None
    breakdown: dict
    needs_expert_confirmation: bool = False


@dataclass
class ClaimEstimate:
    lines: list[EstimateLine]
    total_low: float
    total_high: float
    currency: str
    prices_are_demo: bool
    pricing_version: str
    warnings: list[str]
