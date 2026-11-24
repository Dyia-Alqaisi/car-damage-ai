import io
import warnings
from datetime import datetime
from threading import Lock

import cv2
import numpy as np
from fastapi import HTTPException
from PIL import Image, ImageOps, UnidentifiedImageError

from src.data.blur import CASCADES, blur_boxes, detect


class PrivacyFilter:
    """Reuse the repo's provisional Haar detectors; manual privacy QA still needed."""
    def __init__(self):
        self.detectors = {name: cv2.CascadeClassifier(path) for name, path in CASCADES.items()}
        if any(detector.empty() for detector in self.detectors.values()):
            raise RuntimeError("Privacy cascade unavailable; refusing to store unfiltered photos")
        self.lock = Lock()

    def redact(self, pixels):
        with self.lock:
            boxes = detect(cv2.cvtColor(pixels, cv2.COLOR_RGB2GRAY), self.detectors)
        return blur_boxes(pixels, boxes)


def decode_photo(raw: bytes, settings, privacy_filter: PrivacyFilter):
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(raw)) as original:
                if original.format not in {"JPEG", "PNG"}:
                    raise HTTPException(415, "Only JPEG and PNG photos are supported")
                if original.width * original.height > settings.max_image_pixels:
                    raise HTTPException(413, "Photo exceeds decoded pixel limit")
                exif = original.getexif()
                nested = exif.get_ifd(34665) if 34665 in exif else {}
                timestamp = nested.get(36867) or exif.get(36867) or exif.get(306)
                captured = None
                if timestamp:
                    try:
                        captured = datetime.strptime(str(timestamp), "%Y:%m:%d %H:%M:%S").date()
                    except ValueError:
                        pass
                image = ImageOps.exif_transpose(original).convert("RGB")
                image.load()
                pixels = np.asarray(image).copy()
        # Reconstruct from pixels so PNG metadata and all EXIF/ICC/XMP are dropped.
        clean = Image.fromarray(privacy_filter.redact(pixels))
        output = io.BytesIO()
        clean.save(output, format="JPEG", quality=90)
        grey = cv2.cvtColor(pixels, cv2.COLOR_RGB2GRAY)
        small = cv2.resize(grey, (32, 32), interpolation=cv2.INTER_AREA).astype(np.float32)
        dct = cv2.dct(small)[:8, :8].flatten()
        bits = dct > np.median(dct[1:])
        bits[0] = False
        phash = f"{int(''.join('1' if x else '0' for x in bits), 2):016x}"
        return pixels, output.getvalue(), phash, captured
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError, Image.DecompressionBombWarning):
        raise HTTPException(422, "Invalid or unsafe image") from None


def mask_polygon(mask: np.ndarray) -> list[list[int]]:
    contours, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return []
    # Contract permits one polygon. Largest outer contour is used for display only;
    # severity always uses the complete original mask (including disconnected areas).
    contour = max(contours, key=cv2.contourArea)
    contour = cv2.approxPolyDP(contour, .002 * cv2.arcLength(contour, True), True)
    return contour.reshape(-1, 2).astype(int).tolist()
