import csv
import shutil
from dataclasses import replace
from itertools import permutations

import pytest

from src.pricing.engine import PriceBook, merge_photos, price_claim
from src.pricing.severity import ROOT
from src.pricing.types import CarInfo, DamagedPart


def part(**kwargs):
    return replace(DamagedPart("door", 0, "one", ["dent"], .05, "minor", "repair"), **kwargs)


def test_demo_repair_and_exact_range():
    estimate = price_claim([part()], CarInfo("economy"), PriceBook())
    assert estimate.prices_are_demo is True
    assert (estimate.total_low, estimate.total_high) == (43, 105)
    assert estimate.currency == "JOD"
    assert any("NOT real Jordanian" in w for w in estimate.warnings)


@pytest.mark.parametrize("cls", ["economy", "mid", "suv"])
def test_replace_range_and_breakdown(cls):
    estimate = price_claim([part(severity="severe", decision="replace")], CarInfo(cls), PriceBook())
    line = estimate.lines[0]
    assert 0 < line.cost_low < line.cost_high
    assert "part" in line.breakdown["components"]
    assert estimate.total_high == line.cost_high


def test_two_doors_remain_two_lines_but_repeat_photo_merges():
    estimate = price_claim([part(), part(part_instance_index=1), part(photo_id="two")], CarInfo("mid"), PriceBook())
    assert len(estimate.lines) == 2
    assert estimate.total_low == 86


def test_worst_across_photos_and_side_marker():
    estimate = price_claim([part(), part(photo_id="two", severity="severe", decision="replace")], CarInfo("mid"), PriceBook())
    assert len(estimate.lines) == 1
    assert estimate.lines[0].decision == "replace"
    estimate = price_claim([part(side="left"), part(photo_id="two", side="right")], CarInfo("mid"), PriceBook())
    assert len(estimate.lines) == 2


def test_expert_review_is_unpriced():
    estimate = price_claim([part(part="roof", decision="expert_review")], CarInfo("mid"), PriceBook())
    assert estimate.lines[0].cost_low is None
    assert not estimate.prices_are_demo
    assert any("priced lines only" in w for w in estimate.warnings)


@pytest.mark.parametrize("decision,severity", [("repair", "minor"), ("replace", "severe")])
@pytest.mark.parametrize("reverse", [False, True])
def test_review_photo_keeps_priced_range(decision, severity, reverse):
    priced = part(decision=decision, severity=severity)
    review = part(photo_id="two", decision="expert_review", severity="severe",
                  damages=["unknown_damage"], reasons=["unsupported_damage"],
                  rule_severities={"unknown_damage": "severe"})
    views = [priced, review][::(-1 if reverse else 1)]
    expected = price_claim([priced], CarInfo("mid"), PriceBook())
    estimate = price_claim(views, CarInfo("mid"), PriceBook())
    line = estimate.lines[0]
    assert line.decision == decision
    assert (line.cost_low, line.cost_high) == (expected.total_low, expected.total_high)
    assert (estimate.total_low, estimate.total_high) == (expected.total_low, expected.total_high)
    assert line.breakdown["components"] == expected.lines[0].breakdown["components"]
    assert line.needs_expert_confirmation is True
    reason = "another photo of this part needs expert review: unsupported_damage"
    assert reason in line.breakdown["reasons"]
    assert f"door: {reason}" in estimate.warnings
    assert not expected.lines[0].needs_expert_confirmation
    assert priced.reasons == []  # Merging must not mutate photo assessments.


@pytest.mark.parametrize("order", list(permutations(range(3))))
def test_three_views_keep_worst_priced_decision(order):
    views = [part(), part(photo_id="two", decision="replace", severity="severe"),
             part(photo_id="three", decision="expert_review", reasons=["uncertain_view"])]
    expected = price_claim([views[1]], CarInfo("mid"), PriceBook())
    estimate = price_claim([views[i] for i in order], CarInfo("mid"), PriceBook())
    assert estimate.lines[0].decision == "replace"
    assert estimate.lines[0].needs_expert_confirmation
    assert (estimate.total_low, estimate.total_high) == (expected.total_low, expected.total_high)


def test_review_only_views_and_separate_sides_remain_unpriced():
    review = part(decision="expert_review", reasons=["first_reason"])
    second = part(photo_id="two", decision="expert_review", reasons=["second_reason"])
    line = price_claim([review, second], CarInfo("mid"), PriceBook()).lines[0]
    assert line.decision == "expert_review"
    assert line.cost_low is line.cost_high is None
    assert not line.needs_expert_confirmation
    assert line.breakdown["reasons"] == ["first_reason", "second_reason"]
    merged = merge_photos([part(side="left"), replace(second, side="right")])
    assert len(merged) == 2
    assert not any(p.needs_expert_confirmation for p in merged)


def test_review_reasons_accumulate_without_duplicates():
    views = [part(), part(photo_id="two", decision="expert_review", reasons=["uncertain"]),
             part(photo_id="three", decision="expert_review", reasons=["uncertain", "unsupported"])]
    merged = merge_photos(views)[0]
    assert merged.needs_expert_confirmation
    assert merged.reasons[-1] == "another photo of this part needs expert review: uncertain, unsupported"


def test_merge_keeps_effective_rules_and_spillover_explanations():
    first = part(damages=["dent", "lamp_broken"], rule_severities={"dent": "minor"},
                 reasons=["ignored_cross_family_damage:lamp_broken"])
    second = part(photo_id="two", damages=["scratch"], severity="severe",
                  rule_severities={"scratch": "severe"}, reasons=["second_view"])
    estimate = price_claim([first, second], CarInfo("economy"), PriceBook())
    line = estimate.lines[0]
    assert line.decision == "repair"  # Severe scratch must not promote the minor dent.
    assert "ignored_cross_family_damage:lamp_broken" in line.breakdown["reasons"]
    assert "second_view" in line.breakdown["reasons"]
    assert "part" not in line.breakdown["components"]


def test_exact_csv_rule_precedes_any_fallback():
    book = PriceBook()
    book.tables["repair_rules"].insert(0, {"damage_type": "dent", "severity": "any", "decision": "replace"})
    assert book.rule("dent", "minor")["decision"] == "repair"


def test_real_prices_and_specificity(tmp_path):
    directory = tmp_path / "pricing"
    shutil.copytree(ROOT / "pricing", directory)
    path = directory / "parts_prices.csv"
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows, fields = list(reader), reader.fieldnames
    for row in rows:
        if row["part"] == "door" and row["car_class"] == "economy":
            row.update(new_price_low_jd="100", new_price_high_jd="200")
            specific = {**row, "make": "Kia", "model": "Rio", "year_from": "2020", "year_to": "2024",
                        "part_quality": "new", "new_price_low_jd": "300", "new_price_high_jd": "400"}
    rows.append(specific)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fields)
        writer.writeheader()
        writer.writerows(rows)
    labour = directory / "labour_rates.csv"
    labour.write_text("item,price_low_jd,price_high_jd\nbody_work,10,20\npaint_one_panel,30,50\nfitting_part,5,10\n")
    book = PriceBook(directory)
    estimate = price_claim([part(decision="replace", severity="severe")], CarInfo("economy", "Kia", "Rio", 2022), book)
    assert not estimate.prices_are_demo
    assert (estimate.total_low, estimate.total_high) == (335, 460)
    assert book.part("door", CarInfo("economy", "Kia", "Rio", 2019))[0] == (100, 200)
    assert book.pricing_version != PriceBook().pricing_version
