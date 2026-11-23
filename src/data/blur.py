"""Blur licence plates and faces in our own Jordanian photos, and remove metadata.

Usage:
    python src/data/blur.py                      # data/jordan/original -> data/jordan/blurred
    python src/data/blur.py --in DIR --out DIR

Saving through OpenCV drops all EXIF metadata (GPS, date, phone model).
The detectors are simple (OpenCV Haar cascades), so ALWAYS look at the
"_check" contact sheet it makes and blur any missed plate by hand.
"""
import argparse
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
IMG_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}

CASCADES = {
    "face": cv2.data.haarcascades + "haarcascade_frontalface_default.xml",
    "plate": cv2.data.haarcascades + "haarcascade_russian_plate_number.xml",
}


def detect(gray: np.ndarray, detectors: dict) -> list[tuple[int, int, int, int]]:
    boxes = []
    for name, det in detectors.items():
        min_size = (40, 40) if name == "face" else (60, 15)
        found = det.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4, minSize=min_size)
        boxes += [tuple(map(int, b)) for b in found]
    return boxes


def blur_boxes(img: np.ndarray, boxes) -> np.ndarray:
    out = img.copy()
    for x, y, w, h in boxes:
        pad = int(0.15 * max(w, h))
        x0, y0 = max(0, x - pad), max(0, y - pad)
        x1, y1 = min(img.shape[1], x + w + pad), min(img.shape[0], y + h + pad)
        roi = out[y0:y1, x0:x1]
        k = max(31, (min(roi.shape[:2]) // 2) * 2 + 1)
        out[y0:y1, x0:x1] = cv2.GaussianBlur(roi, (k, k), 0)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="src", default=ROOT / "data/jordan/original", type=Path)
    ap.add_argument("--out", dest="dst", default=ROOT / "data/jordan/blurred", type=Path)
    args = ap.parse_args()
    args.dst.mkdir(parents=True, exist_ok=True)

    detectors = {k: cv2.CascadeClassifier(v) for k, v in CASCADES.items()}
    files = sorted(p for p in args.src.iterdir() if p.suffix.lower() in IMG_EXT)
    if not files:
        print(f"No photos in {args.src}. Put your photos there first.")
        return

    thumbs = []
    for i, p in enumerate(files, 1):
        img = cv2.imread(str(p))
        if img is None:
            print("skip (cannot read):", p.name)
            continue
        boxes = detect(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), detectors)
        out = blur_boxes(img, boxes)
        name = f"jo_{i:04d}.jpg"  # new neutral name, no original file name kept
        cv2.imwrite(str(args.dst / name), out, [cv2.IMWRITE_JPEG_QUALITY, 92])
        print(f"{name}: {len(boxes)} area(s) blurred  <- {p.name}")
        t = cv2.resize(out, (320, int(320 * out.shape[0] / out.shape[1])))
        cv2.putText(t, name, (6, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        thumbs.append(t[:240] if t.shape[0] >= 240 else cv2.copyMakeBorder(t, 0, 240 - t.shape[0], 0, 0, cv2.BORDER_CONSTANT))

    # contact sheet to check every photo by eye
    rows = [np.hstack(thumbs[i:i + 4] + [np.zeros_like(thumbs[0])] * (4 - len(thumbs[i:i + 4])))
            for i in range(0, len(thumbs), 4)]
    cv2.imwrite(str(args.dst / "_check.jpg"), np.vstack(rows))
    print(f"\nDone. Open {args.dst / '_check.jpg'} and check no plate or face is visible.")


if __name__ == "__main__":
    main()
