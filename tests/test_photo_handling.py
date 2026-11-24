import io

import numpy as np
from PIL import Image

from backend.app.photos import PrivacyFilter, decode_photo, mask_polygon
from backend.app.settings import Settings


def test_privacy_blur_is_applied_only_to_stored_photo(monkeypatch, tmp_path):
    pixels = np.random.default_rng(3).integers(0, 256, (100, 100, 3), dtype=np.uint8)
    stream = io.BytesIO()
    Image.fromarray(pixels).save(stream, format="PNG")
    monkeypatch.setattr("backend.app.photos.detect", lambda grey, detectors: [(20, 20, 60, 60)])
    settings = Settings(storage_dir=tmp_path, secret_key="a" * 32)
    original, encoded, _, _ = decode_photo(stream.getvalue(), settings, PrivacyFilter())
    stored = np.asarray(Image.open(io.BytesIO(encoded)))
    assert np.array_equal(original, pixels)
    assert stored[30:70, 30:70].std() < original[30:70, 30:70].std() / 4


def test_polygon_contract():
    mask = np.zeros((40, 40), dtype=bool)
    mask[10:30, 5:25] = True
    polygon = mask_polygon(mask)
    assert len(polygon) == 4
    assert all(len(point) == 2 and all(isinstance(v, int) for v in point) for point in polygon)
    assert mask_polygon(np.zeros_like(mask)) == []
