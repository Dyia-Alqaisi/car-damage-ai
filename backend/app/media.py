import io
from datetime import datetime
import cv2
import numpy as np
from PIL import Image, ImageOps


def decode_photo(raw: bytes, max_pixels: int) -> tuple[Image.Image, str | None]:
    with Image.open(io.BytesIO(raw)) as image:
        if image.format not in {"JPEG", "PNG"}:
            raise ValueError("Only JPEG and PNG images are accepted")
        if image.width * image.height > max_pixels:
            raise ValueError("Image exceeds pixel limit")
        date = image.getexif().get(36867) or image.getexif().get(306)
        if not date:
            date = image.getexif().get_ifd(34665).get(36867)
        image = ImageOps.exif_transpose(image).convert("RGB")
        # A new pixel-only image discards EXIF, GPS, comments and other metadata.
        clean = Image.fromarray(np.asarray(image).copy())
        return clean, str(date) if date else None


def perceptual_hash(image: Image.Image) -> str:
    gray = np.asarray(image.convert("L").resize((32, 32)), dtype=np.float32)
    coefficients = cv2.dct(gray)[:8, :8].flatten()
    bits = coefficients > np.median(coefficients[1:])
    return f"{sum(int(b) << i for i, b in enumerate(bits)):016x}"


def polygon(mask: np.ndarray) -> list[list[int]]:
    contours, _ = cv2.findContours(mask.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return []
    # The v1 contract has one polygon. Largest contour only; masks remain private.
    contour = max(contours, key=cv2.contourArea)
    return cv2.approxPolyDP(contour, .002 * cv2.arcLength(contour, True), True).reshape(-1, 2).tolist()
