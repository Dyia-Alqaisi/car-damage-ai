"""Download the CarDD training split (2,816 images) from the Hugging Face mirror.

Research use only. The official full dataset (4,000 images) needs the signed
license form, see docs/cardd_license_request.md.
"""
from pathlib import Path

from huggingface_hub import snapshot_download

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "data" / "raw" / "cardd_hf"


def main() -> None:
    DEST.mkdir(parents=True, exist_ok=True)
    snapshot_download(
        repo_id="harpreetsahota/CarDD",
        repo_type="dataset",
        local_dir=DEST,
        ignore_patterns=["*.gif"],  # 57 MB preview animation, not needed
        max_workers=8,
    )
    print("CarDD saved to", DEST)


if __name__ == "__main__":
    main()
