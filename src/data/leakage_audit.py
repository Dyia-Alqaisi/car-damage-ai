"""Leakage audit: find near-identical photos that sit in different splits.

Uses a 64-bit difference hash (dHash) on the image and on its horizontal flip,
so flipped copies are caught too. Pairs with Hamming distance <= THRESH
in different splits are reported and written to reports/leakage_audit.csv.

Run: .venv\\Scripts\\python src\\data\\leakage_audit.py
"""
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[2]
PROC = ROOT / "data" / "processed"
THRESH = 6


def dhash(im: Image.Image) -> int:
    a = np.asarray(im.convert("L").resize((9, 8), Image.LANCZOS), dtype=np.int16)
    bits = (a[:, 1:] > a[:, :-1]).flatten()
    return int("".join("1" if b else "0" for b in bits), 2)


def hashes(files):
    out = []
    for f in files:
        with Image.open(f) as im:
            out.append((dhash(im), dhash(ImageOps.mirror(im))))
    return np.array(out, dtype=np.uint64)


def popcount64(x: np.ndarray) -> np.ndarray:
    x = x.astype(np.uint64)
    c = np.zeros(x.shape, dtype=np.uint8)
    for _ in range(64):
        c += (x & np.uint64(1)).astype(np.uint8)
        x >>= np.uint64(1)
    return c


def audit(name: str, df: pd.DataFrame, split_col: str) -> pd.DataFrame:
    h = hashes(df.file)
    rows = []
    for i in range(len(df)):
        d = np.minimum(popcount64(h[i, 0] ^ h[:, 0]), popcount64(h[i, 1] ^ h[:, 0]))
        for j in np.where(d <= THRESH)[0]:
            if j > i and df[split_col].iat[i] != df[split_col].iat[j]:
                rows.append({"dataset": name, "a": df.image_id.iat[i], "b": df.image_id.iat[j],
                             "split_a": df[split_col].iat[i], "split_b": df[split_col].iat[j], "distance": int(d[j])})
    res = pd.DataFrame(rows)
    print(f"{name}: {len(df)} photos, {len(res)} cross-split near-duplicate pairs (distance <= {THRESH})")
    return res


def main():
    import sys
    sys.path.insert(0, str(ROOT))
    from src.data.load import load_cardd, load_carparts

    cimg, _ = load_cardd(with_masks=False)
    cimg = cimg.merge(pd.read_csv(PROC / "cardd_split.csv", dtype={"image_id": str}), on="image_id")
    pimg, _, _ = load_carparts()
    pimg = pimg.merge(pd.read_csv(PROC / "carparts_split.csv")[["image_id", "clean_split"]], on="image_id")

    res = pd.concat([audit("cardd", cimg, "split"), audit("carparts", pimg, "clean_split")])
    res.to_csv(ROOT / "reports" / "leakage_audit.csv", index=False)
    if len(res):
        print(res.groupby(["dataset", "distance"]).size().rename("pairs"))


if __name__ == "__main__":
    main()
