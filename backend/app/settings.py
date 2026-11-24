import os
import warnings
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


@dataclass
class Settings:
    database_url: str = field(default_factory=lambda: os.getenv("DATABASE_URL", f"sqlite:///{ROOT / 'storage/claims.db'}"))
    storage_dir: Path = field(default_factory=lambda: Path(os.getenv("STORAGE_DIR", str(ROOT / "storage"))))
    secret_key: str = field(default_factory=lambda: os.getenv("SECRET_KEY", "development-only-change-before-deployment"))
    token_minutes: int = 60
    max_photo_bytes: int = 10 * 1024 * 1024
    max_photos: int = 8
    max_image_pixels: int = 20_000_000
    # Provisional review thresholds, synthetic; not measured Jordanian class norms.
    review_high_totals: dict = field(default_factory=lambda: {
        "economy": float(os.getenv("REVIEW_HIGH_ECONOMY_JOD", "1500")),
        "mid": float(os.getenv("REVIEW_HIGH_MID_JOD", "2500")),
        "suv": float(os.getenv("REVIEW_HIGH_SUV_JOD", "4000"))})

    def __post_init__(self):
        self.storage_dir = Path(self.storage_dir)
        if self.secret_key == "development-only-change-before-deployment":
            warnings.warn("SECRET_KEY uses the public development default. Set a random secret before deployment.", stacklevel=2)
