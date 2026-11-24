import numpy as np
import pytest

from src.pricing.severity import SUPPORTED_PARTS, SeverityConfig, assess_photo
from src.pricing.types import Instance, PhotoDetections


def instance(label, mask):
    return Instance(label, .9, mask, (0, 0, mask.shape[1], mask.shape[0]))


def detection(damages, parts, photo_id="photo"):
    return PhotoDetections(photo_id, 100, 100, damages, parts, {})


def mask(start=0, stop=100):
    result = np.zeros((100, 100), dtype=bool)
    result[:, start:stop] = True
    return result


def test_multi_part_assignment_includes_exact_fifteen_percent():
    det = detection([instance("dent", mask())],
                    [instance("door", mask(0, 85)), instance("bumper", mask(85, 100)),
                     instance("hood", mask(0, 14))])
    results = assess_photo(det, SeverityConfig.load())
    assert [p.part for p in results] == ["door", "bumper"]


def test_union_and_separate_instances():
    det = detection([instance("dent", mask(0, 20)), instance("dent", mask(10, 30)),
                     instance("scratch", mask(60, 70))],
                    [instance("door", mask(0, 50)), instance("door", mask(50, 100))])
    results = assess_photo(det, SeverityConfig.load())
    assert len(results) == 2
    assert results[0].damage_ratio == pytest.approx(.6)  # union, not .8
    assert results[1].damage_ratio == pytest.approx(.2)
    assert [p.part_instance_index for p in results] == [0, 1]


@pytest.mark.parametrize("part", ["roof", None])
def test_unsupported_part_abstains(part):
    result = assess_photo(detection([instance("dent", mask(0, 10))],
        [instance(part, mask())] if part else []), SeverityConfig.load())[0]
    assert result.decision == "expert_review"
    assert "unsupported_part" in result.reasons


@pytest.mark.parametrize("damage,part", [("glass_shatter", "windshield"),
    ("lamp_broken", "headlight"), ("tire_flat", "wheel")])
def test_replacement_types_ignore_size(damage, part):
    result = assess_photo(detection([instance(damage, mask(0, 1))],
        [instance(part, mask())]), SeverityConfig.load())[0]
    assert result.decision == "replace"
    assert result.severity == "n/a"


@pytest.mark.parametrize("damage,width,expected", [
    ("dent", 9, "minor"), ("dent", 10, "moderate"), ("dent", 40, "moderate"),
    ("dent", 41, "severe"), ("crack", 4, "minor"), ("crack", 5, "moderate"),
    ("crack", 20, "moderate"), ("crack", 21, "severe"), ("scratch", 21, "moderate")])
def test_per_type_thresholds(damage, width, expected):
    result = assess_photo(detection([instance(damage, mask(0, width))],
        [instance("bumper", mask())]), SeverityConfig.load())[0]
    assert result.severity == expected


def test_invalid_mask_contract_rejected():
    with pytest.raises(ValueError, match="boolean"):
        assess_photo(detection([instance("dent", mask().astype(np.uint8))], []), SeverityConfig())


def test_empty_mask_no_phantom_line():
    assert assess_photo(detection([instance("dent", mask(0, 0))], []), SeverityConfig()) == []


@pytest.mark.parametrize("damage,family", [
    ("glass_shatter", "windshield"), ("glass_shatter", "back_glass"),
    ("glass_shatter", "mirror"), ("lamp_broken", "headlight"),
    ("lamp_broken", "tail_light"), ("tire_flat", "wheel")])
def test_replacement_spillover_does_not_replace_neighbour(damage, family):
    from src.pricing.engine import PriceBook, price_claim
    from src.pricing.types import CarInfo

    det = detection([instance(damage, mask(0, 60)), instance("dent", mask(60, 65))],
                    [instance(family, mask(0, 50)), instance("bumper", mask(50, 100))])
    assessed = assess_photo(det, SeverityConfig.load())
    own, neighbour = assessed
    assert own.decision == "replace"
    assert own.damage_ratio == 0
    assert neighbour.damage_ratio == pytest.approx(.1)
    assert neighbour.decision == "repair"
    assert f"ignored_cross_family_damage:{damage}" in neighbour.reasons
    priced = price_claim(assessed, CarInfo("economy"), PriceBook())
    assert priced.lines[1].decision == "repair"
    assert "part" not in priced.lines[1].breakdown["components"]


def test_only_spillover_is_unpriced_and_explained():
    result = assess_photo(detection([instance("lamp_broken", mask(0, 20))],
                          [instance("bumper", mask())]), SeverityConfig.load())[0]
    assert result.decision == "expert_review"
    assert result.damage_ratio == 0
    assert result.rule_severities == {}
    assert "ignored_cross_family_damage:lamp_broken" in result.reasons


def test_replacement_mask_does_not_inflate_surface_severity():
    result = assess_photo(detection([instance("lamp_broken", mask(0, 80)),
                                    instance("scratch", mask(80, 85))],
                          [instance("headlight", mask())]), SeverityConfig.load())[0]
    assert result.damage_ratio == 0
    assert result.severity == "n/a"
    assert result.rule_severities == {"lamp_broken": "n/a"}
    assert "damage_part_mismatch" in result.reasons
    assert result.decision == "replace"


@pytest.mark.parametrize("damage", ["scratch", "dent", "crack", "glass_shatter", "lamp_broken", "tire_flat"])
@pytest.mark.parametrize("part", sorted(SUPPORTED_PARTS))
def test_consistency_matrix_prices_only_plausible_combinations(damage, part):
    from src.pricing.engine import PriceBook, price_claim
    from src.pricing.types import CarInfo

    allowed = {
        "scratch": {"bumper", "door", "hood", "trunk_tailgate", "mirror"},
        "dent": {"bumper", "door", "hood", "trunk_tailgate", "mirror"},
        "crack": {"bumper", "door", "hood", "trunk_tailgate", "mirror"},
        "glass_shatter": {"windshield", "back_glass", "mirror"},
        "lamp_broken": {"headlight", "tail_light"}, "tire_flat": {"wheel"}}
    assessed = assess_photo(detection([instance(damage, mask(0, 8))],
                            [instance(part, mask())]), SeverityConfig.load())
    result = assessed[0]
    priced = price_claim(assessed, CarInfo("economy"), PriceBook()).lines[0]
    if part in allowed[damage]:
        assert "damage_part_mismatch" not in result.reasons
        assert priced.cost_low is not None
    else:
        assert result.decision == priced.decision == "expert_review"
        assert "damage_part_mismatch" in result.reasons
        assert result.rule_severities == {}
        assert priced.cost_low is priced.cost_high is None


def test_mixed_mismatch_does_not_inflate_area_or_price_and_warns():
    from src.pricing.engine import PriceBook, price_claim
    from src.pricing.types import CarInfo

    cfg = SeverityConfig.load()
    # Configurable lists also apply to threshold-based damage.
    cfg.plausible_parts["dent"] = ["hood"]
    parts = [instance("door", mask())]
    valid = instance("scratch", mask(0, 8))
    baseline = assess_photo(detection([valid], parts), cfg)
    mixed = assess_photo(detection([valid, instance("dent", mask(10, 100))], parts), cfg)
    assert mixed[0].damage_ratio == baseline[0].damage_ratio == .08
    assert mixed[0].rule_severities == {"scratch": "minor"}
    book, car = PriceBook(), CarInfo("economy")
    expected, actual = price_claim(baseline, car, book), price_claim(mixed, car, book)
    assert actual.lines[0].decision == "repair"
    assert (actual.total_low, actual.total_high) == (expected.total_low, expected.total_high)
    assert any("damage_part_mismatch" in w and "dent" in w for w in actual.warnings)


def test_consistency_can_be_disabled_or_configured(tmp_path):
    import yaml

    cfg = SeverityConfig.load()
    det = detection([instance("scratch", mask(0, 8))], [instance("windshield", mask())])
    cfg.consistency_enabled = False
    assert assess_photo(det, cfg)[0].decision == "repair"
    from dataclasses import asdict
    cfg.consistency_enabled = True
    cfg.plausible_parts["scratch"].append("windshield")
    path = tmp_path / "severity.yaml"
    path.write_text(yaml.safe_dump(asdict(cfg)), encoding="utf-8")
    assert assess_photo(det, SeverityConfig.load(path))[0].decision == "repair"


def test_multiple_implausible_damages_still_abstain():
    result = assess_photo(detection([instance("scratch", mask(0, 8)),
                                    instance("dent", mask(10, 20))],
                          [instance("wheel", mask())]), SeverityConfig.load())[0]
    assert result.decision == "expert_review"
    assert "damage_part_mismatch" in result.reasons


def test_unknown_damage_is_not_silently_ignored_in_mixed_line():
    result = assess_photo(detection([instance("unknown", mask(0, 8)),
                                    instance("scratch", mask(10, 20))],
                          [instance("door", mask())]), SeverityConfig.load())[0]
    assert result.decision == "expert_review"
    assert "unsupported_damage" in result.reasons


@pytest.mark.parametrize("damage,width", [("dent", 60), ("crack", 15), ("lamp_broken", 60)])
def test_csv_decision_change_controls_assessment_and_pricing(tmp_path, damage, width):
    import csv
    import shutil
    from src.pricing.engine import PriceBook, price_claim
    from src.pricing.severity import ROOT
    from src.pricing.types import CarInfo

    directory = tmp_path / "pricing"
    shutil.copytree(ROOT / "pricing", directory)
    path = directory / "repair_rules.csv"
    with path.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        rows, fields = list(reader), reader.fieldnames
    for row in rows:
        if row["damage_type"] == damage:
            row["decision"] = "repair"
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    book = PriceBook(directory)
    label = "headlight" if damage == "lamp_broken" else "door"
    assessed = assess_photo(detection([instance(damage, mask(0, width))],
                            [instance(label, mask())]), SeverityConfig.load(), book.tables["repair_rules"])
    assert assessed[0].decision == "repair"
    estimate = price_claim(assessed, CarInfo("economy"), book)
    assert estimate.lines[0].decision == "repair"
    assert "part" not in estimate.lines[0].breakdown["components"]


def test_mixed_types_use_their_own_csv_severity():
    from src.pricing.engine import PriceBook, price_claim
    from src.pricing.types import CarInfo

    # 8% is moderate crack but minor dent. The crack must not promote the dent.
    det = detection([instance("crack", mask(0, 8)), instance("dent", mask(0, 8))],
                    [instance("door", mask())])
    book = PriceBook()
    for row in book.tables["repair_rules"]:
        if row["damage_type"] == "crack":
            row["decision"] = "repair"
        if row["damage_type"] == "dent" and row["severity"] == "moderate":
            row["decision"] = "replace"
    assessed = assess_photo(det, SeverityConfig.load(), book.tables["repair_rules"])
    assert assessed[0].rule_severities == {"crack": "moderate", "dent": "minor"}
    assert assessed[0].decision == "repair"
    assert price_claim(assessed, CarInfo("economy"), book).lines[0].decision == "repair"


def test_missing_csv_rule_abstains():
    result = assess_photo(detection([instance("dent", mask(0, 8))],
                          [instance("door", mask())]), SeverityConfig.load(), [])[0]
    assert result.decision == "expert_review"
    assert "missing_repair_rule" in result.reasons
