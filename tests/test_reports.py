import base64
import re
import zlib
from unittest.mock import Mock

import pytest
from PIL import Image

from backend.app.reports import AnnotatedPhoto, report_pdf


def pdf_content(data):
    """Decode ReportLab content streams without adding a PDF dependency."""
    return b"\n".join(zlib.decompress(base64.a85decode(stream.strip(), adobe=True))
                      for stream in re.findall(rb"stream\r?\n(.*?)endstream", data, re.S)
                      if stream.strip().endswith(b"~>"))


def test_polygon_scales_and_flips_photo_coordinates(tmp_path):
    path = tmp_path / "blurred.jpg"
    Image.new("RGB", (400, 200), "blue").save(path)
    photo = AnnotatedPhoto(path, [{"polygon": [[40, 20], [120, 20], [120, 80]]},
                                  {"polygon": []}])
    photo.canv = Mock()
    photo.draw()
    assert (photo.width, photo.height) == (260, 130)
    photo.canv.drawImage.assert_called_once_with(photo.image, 0, 0, 260, 130)
    polygon = photo.canv.beginPath.return_value
    polygon.moveTo.assert_called_once_with(26, 117)
    assert polygon.lineTo.call_args_list[0].args == (78, 117)
    assert polygon.lineTo.call_args_list[1].args == (78, 78)
    polygon.close.assert_called_once()
    photo.canv.drawPath.assert_called_once_with(polygon)


@pytest.mark.parametrize("demo", [True, False])
def test_report_table_paginates_and_repeats_disclaimer(demo):
    payload = {
        "id": "test-claim", "status": "expert_review", "created_at": "2026-11-24",
        "model_version": "fake-test", "pricing_version": "csv-test",
        "car": {"make": "Kia <test>", "model": "Rio & trim", "year": 2020, "car_class": "mid"},
        "estimate": {"prices_are_demo": demo, "total_low": 12, "total_high": 20,
                     "warnings": ["damage_part_mismatch"], "lines": [
                         {"part": "windshield", "damages": ["dent"], "severity": "n/a",
                          "decision": "expert_review", "cost_low": None, "cost_high": None},
                         *[{"part": f"door {i}", "damages": ["scratch"], "severity": "minor",
                            "decision": "repair", "cost_low": 12, "cost_high": 20,
                            **({"needs_expert_confirmation": True} if i == 0 else {})} for i in range(45)]]},
        "photos": [{"photo_id": "missing", "damages": []}], "review_signals": []}
    data = report_pdf(payload)
    text = pdf_content(data)
    pages = len(re.findall(rb"/Type /Page\b", data))
    assert pages >= 2
    assert text.count(b"Part / damage") == pages
    banner = b"DEMO PRICES" if demo else b"Indicative estimate - human review required"
    assert text.count(banner) == pages
    assert (b"DEMO PRICES" in text) == demo
    # Escaped XML entities may be emitted as separate PDF text operations.
    strings = b"".join(re.findall(rb"\(((?:\\.|[^\\()])*)\) Tj", text))
    for value in (b"Unpriced", b"expert_review", b"12.00 - 20.00", b"damage_part_mismatch",
                  b"Stored photo unavailable.", b"Kia <test>", b"Rio & trim"):
        assert value in strings
    # Wrapped table cells emit separate text operations without boundary spaces.
    assert b"priced-needsexpertconfirmation" in re.sub(rb"\s+", b"", strings)
