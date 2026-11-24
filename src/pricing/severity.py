"""Section 9 rules supersede section 5: multi-part assignment, no fallback price."""
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import yaml

from .types import DamagedPart, PhotoDetections
from .rules import read_csv, repair_rule

ROOT = Path(__file__).resolve().parents[2]
SUPPORTED_PARTS = {"bumper", "door", "hood", "trunk_tailgate", "headlight",
                   "tail_light", "windshield", "back_glass", "mirror", "wheel"}
RANK = {"n/a": -1, "minor": 0, "moderate": 1, "severe": 2}


@dataclass
class SeverityConfig:
    thresholds: dict[str, dict[str, float]] = field(default_factory=lambda: {
        "scratch": {"minor_max": .1, "moderate_max": .4},
        "dent": {"minor_max": .1, "moderate_max": .4},
        "crack": {"minor_max": .05, "moderate_max": .2}})
    assignment_overlap: float = .15
    always_replace: list[str] = field(default_factory=lambda: [
        "glass_shatter", "lamp_broken", "tire_flat"])
    replacement_parts: dict[str, list[str]] = field(default_factory=lambda: {
        "glass_shatter": ["windshield", "back_glass", "mirror"],
        "lamp_broken": ["headlight", "tail_light"], "tire_flat": ["wheel"]})
    consistency_enabled: bool = True
    plausible_parts: dict[str, list[str]] = field(default_factory=lambda: {
        "glass_shatter": ["windshield", "back_glass", "mirror"],
        "lamp_broken": ["headlight", "tail_light"], "tire_flat": ["wheel"],
        **{label: ["bumper", "door", "hood", "trunk_tailgate", "mirror"]
           for label in ("scratch", "dent", "crack")}})

    def __post_init__(self):
        if not 0 < self.assignment_overlap <= 1:
            raise ValueError("assignment_overlap must be in (0, 1]")
        for limits in self.thresholds.values():
            if not 0 <= limits["minor_max"] <= limits["moderate_max"] <= 1:
                raise ValueError("Invalid severity thresholds")

    @classmethod
    def load(cls, path: Path | str = ROOT / "pricing/severity.yaml"):
        return cls(**yaml.safe_load(Path(path).read_text(encoding="utf-8")))


def assess_photo(det: PhotoDetections, cfg: SeverityConfig,
                 rules: list[dict] | None = None) -> list[DamagedPart]:
    rules = read_csv(ROOT / "pricing/repair_rules.csv") if rules is None else rules
    shape = (det.height, det.width)
    for inst in det.parts + det.damages:
        if inst.mask.shape != shape or inst.mask.dtype != np.bool_:
            raise ValueError("Masks must be boolean arrays matching the photo dimensions")
    assigned: dict[int, list] = {}
    unsupported = []
    for damage in det.damages:
        area = int(damage.mask.sum())
        if not area:
            continue
        matches = [i for i, part in enumerate(det.parts)
                   if np.count_nonzero(damage.mask & part.mask) / area >= cfg.assignment_overlap]
        if not matches:
            unsupported.append(damage)
        for i in matches:
            assigned.setdefault(i, []).append(damage)
    results = []
    for i, damages in assigned.items():
        part = det.parts[i]
        mismatches = sorted({d.label for d in damages if cfg.consistency_enabled
                             and d.label in cfg.plausible_parts
                             and part.label not in cfg.plausible_parts[d.label]})
        plausible = [d for d in damages if d.label not in mismatches]
        area_masks = [d.mask for d in plausible
                      if d.label in cfg.thresholds and d.label not in cfg.always_replace]
        union = (np.logical_or.reduce(area_masks) if area_masks else np.zeros(shape, dtype=bool)) & part.mask
        ratio = float(union.sum() / part.mask.sum())
        labels = sorted({d.label for d in damages})
        severities = []
        rule_severities = {}
        reasons = ["provisional_area_thresholds", "union_damage_per_part_instance"]
        if mismatches:
            reasons.append("damage_part_mismatch")
            reasons.extend(f"ignored_implausible_damage:{label}" for label in mismatches)
            # Preserve the earlier spillover diagnostic for existing consumers.
            reasons.extend(f"ignored_cross_family_damage:{label}" for label in mismatches
                           if label in cfg.always_replace)
        unknown = part.label not in SUPPORTED_PARTS
        for label in sorted({d.label for d in plausible}):
            if label in cfg.always_replace:
                if part.label in cfg.replacement_parts.get(label, []):
                    rule_severities[label] = "n/a"
                else:
                    reasons.append(f"ignored_cross_family_damage:{label}")
                continue
            limits = cfg.thresholds.get(label)
            if limits is None:
                unknown = True
                continue
            # The common union ratio represents total affected area of this instance.
            level = ("minor" if ratio < limits["minor_max"] else
                     "moderate" if ratio <= limits["moderate_max"] else "severe")
            severities.append(level)
            rule_severities[label] = level
        severity = max(severities, key=RANK.get, default="n/a")
        try:
            decisions = [repair_rule(rules, label, level)["decision"]
                         for label, level in rule_severities.items()]
            decision = max(decisions, key={"repair": 0, "replace": 1, "expert_review": 2}.get,
                           default="expert_review")
        except LookupError:
            decision = "expert_review"
            reasons.append("missing_repair_rule")
        if not rule_severities:
            reasons.append("no_applicable_damage_rule")
        if unknown:
            decision = "expert_review"
            reasons.append("unsupported_part" if part.label not in SUPPORTED_PARTS else "unsupported_damage")
        results.append(DamagedPart(part.label, i, det.photo_id, labels, ratio,
                                   severity, decision, reasons, rule_severities=rule_severities))
    if unsupported:
        results.append(DamagedPart("unsupported_part", -1, det.photo_id,
                       sorted({d.label for d in unsupported}), 0.0, "n/a",
                       "expert_review", ["unsupported_part", "no_part_overlap_at_15_percent"]))
    return results
