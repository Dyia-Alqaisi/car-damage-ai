"""CSV-backed indicative ranges. Missing inputs abstain instead of pricing at zero."""
import hashlib
from dataclasses import replace
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

from .severity import ROOT, RANK
from .types import CarInfo, ClaimEstimate, DamagedPart, EstimateLine
from .rules import read_csv, repair_rule


def money(value: float) -> float:
    return float(Decimal(str(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


class PriceBook:
    def __init__(self, directory: Path | str = ROOT / "pricing"):
        self.directory = Path(directory)
        self.tables = {}
        self.demo = {}
        digest = hashlib.sha256()
        for name in ("parts_prices", "labour_rates", "repair_rules"):
            path = self.directory / f"{name}.csv"
            self.tables[name] = read_csv(path)
            digest.update(path.read_bytes())
            demo = self.directory / "demo_prices" / path.name
            self.demo[name] = read_csv(demo) if demo.exists() else []
            if demo.exists():
                digest.update(demo.read_bytes())
        severity_path = self.directory / "severity.yaml"
        if severity_path.exists():
            digest.update(severity_path.read_bytes())
        self.pricing_version = "csv-" + digest.hexdigest()[:16]

    @staticmethod
    def _range(row, low, high):
        if not row.get(low) or not row.get(high):
            return None
        values = (float(row[low]), float(row[high]))
        if not all(Decimal(str(v)).is_finite() for v in values) or not 0 <= values[0] <= values[1]:
            raise ValueError("Invalid price range")
        return values

    def labour(self, item):
        for demo, tables in ((False, self.tables), (True, self.demo)):
            for row in tables["labour_rates"]:
                if row["item"] == item:
                    values = self._range(row, "price_low_jd", "price_high_jd")
                    if values is not None:
                        return values, demo
        raise LookupError(f"Missing labour price: {item}")

    def part(self, label: str, car: CarInfo):
        aliases = {"bumper": {"bumper", "front_bumper", "back_bumper"},
                   "trunk_tailgate": {"trunk_tailgate", "trunk", "tailgate"},
                   "wheel": {"wheel", "tire"}}
        prefix = "used" if car.part_quality == "used" else "new"
        for demo, tables in ((False, self.tables), (True, self.demo)):
            matches = []
            for row in tables["parts_prices"]:
                if row["part"] not in aliases.get(label, {label}) or row["car_class"] != car.car_class:
                    continue
                if any(row.get(key) and row[key].casefold() != str(getattr(car, key)).casefold()
                       for key in ("make", "model", "part_quality")):
                    continue
                if row.get("year_from") and (car.year is None or car.year < int(row["year_from"])):
                    continue
                if row.get("year_to") and (car.year is None or car.year > int(row["year_to"])):
                    continue
                values = self._range(row, f"{prefix}_price_low_jd", f"{prefix}_price_high_jd")
                if values is not None:
                    specificity = sum(bool(row.get(k)) for k in ("make", "model", "year_from", "year_to", "part_quality"))
                    matches.append((specificity, values))
            if matches:
                best = max(m[0] for m in matches)
                selected = [values for score, values in matches if score == best]
                return (min(v[0] for v in selected), max(v[1] for v in selected)), demo
        raise LookupError(f"Missing part price: {label}")

    def rule(self, damage, severity):
        return repair_rule(self.tables["repair_rules"], damage, severity)


def merge_photos(parts: list[DamagedPart]) -> list[DamagedPart]:
    # Keep multiplicity within a photo; match ordinal instances across views.
    # No geometry can establish cross-photo identity in v1.
    grouped = {}
    counts = {}
    for part in parts:
        base = (part.photo_id, part.part, part.side)
        slot = counts.get(base, 0)
        counts[base] = slot + 1
        key = (part.part, part.side, slot)
        grouped.setdefault(key, []).append(part)
    merged = []
    for views in grouped.values():
        priced = [p for p in views if p.decision in {"repair", "replace"}]
        review = [p for p in views if p.decision == "expert_review"]
        # Review-only evidence must not enter the priced view's CSV lookups.
        candidates = priced or review
        selected = max(candidates, key=lambda p: {"repair": 0, "replace": 1, "expert_review": 2}[p.decision])
        effective = {}
        for item in candidates:
            for label, level in (item.rule_severities if item.rule_severities is not None else
                                 dict.fromkeys(item.damages, item.severity)).items():
                effective[label] = max((effective.get(label, "n/a"), level), key=RANK.get)
        reasons = list(dict.fromkeys(r for p in views for r in p.reasons))
        needs_confirmation = bool(priced and review) or any(p.needs_expert_confirmation for p in views)
        if priced and review:
            review_reasons = list(dict.fromkeys(r for p in review for r in p.reasons))
            reasons.append("another photo of this part needs expert review: " +
                           (", ".join(review_reasons) or "expert_review"))
        merged.append(replace(selected, severity=max((p.severity for p in views), key=RANK.get),
                              damage_ratio=max(p.damage_ratio for p in views),
                              reasons=reasons, rule_severities=effective,
                              damages=sorted({d for p in views for d in p.damages}),
                              needs_expert_confirmation=needs_confirmation))
    return merged


def price_claim(parts: list[DamagedPart], car: CarInfo, prices: PriceBook) -> ClaimEstimate:
    lines = []
    used_demo = False
    warnings = ["Provisional severity thresholds; estimate requires human review."]
    if len({p.photo_id for p in parts}) > 1:
        warnings.append("Repeated part labels across photos merged by worst severity; different sides need explicit marking. Multiple instances in one photo remain separate.")
    for part in merge_photos(parts):
        if part.needs_expert_confirmation:
            warnings.extend(f"{part.part}: {r}" for r in part.reasons
                            if r.startswith("another photo of this part needs expert review:"))
        if "damage_part_mismatch" in part.reasons:
            ignored = [r.split(":", 1)[1] for r in part.reasons
                       if r.startswith("ignored_implausible_damage:")]
            warnings.append(f"{part.part}: damage_part_mismatch; ignored implausible damage: {', '.join(ignored)}.")
        breakdown = {"photo_id": part.photo_id, "part_instance_index": part.part_instance_index,
                     "damage_ratio": part.damage_ratio, "reasons": part.reasons}
        decision = part.decision
        low = high = None
        line_demo = False
        if decision != "expert_review":
            try:
                effective = (part.rule_severities if part.rule_severities is not None else
                             dict.fromkeys(part.damages, part.severity))
                rules = [prices.rule(d, level) for d, level in effective.items()]
                if not rules or any(r["decision"] == "expert_review" for r in rules):
                    raise LookupError(f"No priceable repair rule: {part.part}")
                decision = max((r["decision"] for r in rules), key={"repair": 0, "replace": 1}.get)
                components = {}
                if decision == "replace":
                    components["part"], demo = prices.part(part.part, car)
                    line_demo |= demo
                    components["fitting"], demo = prices.labour("fitting_part")
                    line_demo |= demo
                else:
                    rate, demo = prices.labour("body_work")
                    line_demo |= demo
                    # Overlapping work on one panel is not charged once per damage.
                    hours = (max(float(r["body_hours_low"]) for r in rules),
                             max(float(r["body_hours_high"]) for r in rules))
                    components["body_work"] = (hours[0] * rate[0], hours[1] * rate[1])
                if any(r["needs_paint"] == "yes" for r in rules):
                    components["paint"], demo = prices.labour("paint_bumper" if part.part == "bumper" else "paint_one_panel")
                    line_demo |= demo
                low = money(sum(v[0] for v in components.values()))
                high = money(sum(v[1] for v in components.values()))
                breakdown["components"] = {k: {"low": money(v[0]), "high": money(v[1])} for k, v in components.items()}
            except LookupError as exc:
                decision = "expert_review"
                warnings.append(str(exc))
        if decision == "expert_review":
            warnings.append(f"{part.part}: unpriced expert review; totals include priced lines only.")
        breakdown["prices_are_demo"] = line_demo
        used_demo |= line_demo
        lines.append(EstimateLine(part.part, part.damages, part.severity, decision, low, high, breakdown,
                                  needs_expert_confirmation=part.needs_expert_confirmation))
    if used_demo:
        warnings.append("DEMO prices: synthetic examples, NOT real Jordanian garage prices.")
    return ClaimEstimate(lines, money(sum(l.cost_low or 0 for l in lines)),
                         money(sum(l.cost_high or 0 for l in lines)), "JOD", used_demo,
                         prices.pricing_version, list(dict.fromkeys(warnings)))
