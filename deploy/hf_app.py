"""Entry point for the Hugging Face Space (one container: web app + API + models).

1. Downloads the three model files from the PRIVATE model repo (needs HF_TOKEN secret).
2. Points the backend at them and at writable /tmp storage.
3. Serves the built React app at "/" and the API at "/api/v1".

The model files are never stored in the (public) Space repo — CarDD licence.
"""
import os
from pathlib import Path

from huggingface_hub import hf_hub_download

# Hugging Face: download the weights from the private model repo. Modal bakes them into its
# private image and sets DAMAGE_WEIGHTS etc. itself, so nothing is downloaded there.
if not os.getenv("DAMAGE_WEIGHTS"):
    if not os.getenv("HF_TOKEN"):
        raise SystemExit("HF_TOKEN secret is missing: add a READ token in the Space settings so the private models can download.")
    for env, name in [("DAMAGE_WEIGHTS", "damage_yolo26m_seg_640.pt"),
                      ("PARTS_WEIGHTS", "parts_yolo26m_seg_640.pt"),
                      ("CNN_WEIGHTS", "cnn_efficientnet_b0.pt")]:
        os.environ[env] = hf_hub_download(MODEL_REPO, name, local_dir=MODELS, token=os.getenv("HF_TOKEN"))

os.environ.setdefault("DAMAGE_IMGSZ", "640")
os.environ.setdefault("ASSESSOR_FACTORY", "src.pipeline.inference:RealAssessor")
os.environ.setdefault("STORAGE_DIR", "/tmp/storage")
os.environ.setdefault("DATABASE_URL", f"sqlite:///{os.environ['STORAGE_DIR']}/claims.db")
Path(os.environ["STORAGE_DIR"]).mkdir(parents=True, exist_ok=True)

from fastapi.responses import FileResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402

from backend.app.main import app  # noqa: E402

DIST = Path(__file__).resolve().parent / "frontend_dist"
app.mount("/assets", StaticFiles(directory=DIST / "assets"), name="assets")


@app.get("/{path:path}", include_in_schema=False)
def spa(path: str):
    """Any non-API path returns the React app (client-side routing)."""
    f = (DIST / path).resolve()
    inside = f.is_relative_to(DIST.resolve())
    return FileResponse(f if path and inside and f.is_file() else DIST / "index.html")
