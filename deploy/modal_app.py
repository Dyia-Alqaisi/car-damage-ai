"""Mu'ayin on Modal: one web container serves the React app, the API and the three models.

    # build the frontend first, then deploy (Git Bash: prefix MSYS_NO_PATHCONV=1 PYTHONUTF8=1)
    npm --prefix frontend run build
    .venv/Scripts/modal deploy deploy/modal_app.py

- The model files are baked into this PRIVATE image (workspace-only); they are never published (CarDD licence).
- Claims and photos live in the Modal Volume "muayin-storage" so they survive restarts.
- Demo passwords and the JWT key come from deploy/.space_credentials.json (gitignored, local) and are
  sent to Modal as a secret at deploy time; they are never printed.
- Scales to zero when idle (no cost); the first visit after idle takes ~30-60 s to wake up.
"""
import json
from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parents[1]
CRED = ROOT / "deploy" / ".space_credentials.json"
APP_DIR = "/root/app"
IGNORE = ["**/__pycache__", "**/*.pyc", "**/storage", "**/node_modules", "**/.pytest_tmp", "**/*.db"]

image = (
    modal.Image.debian_slim(python_version="3.12")
    .apt_install("libgl1", "libglib2.0-0")
    .pip_install("torch==2.11.0", "torchvision==0.26.0", index_url="https://download.pytorch.org/whl/cpu")
    .pip_install_from_requirements(str(ROOT / "deploy/requirements-deploy.txt"))
    # ultralytics pulls in opencv-python next to the headless build; two copies break cv2
    .run_commands("pip uninstall -y opencv-python opencv-python-headless", "pip install 'opencv-python-headless<5'")
    .env({"DAMAGE_WEIGHTS": "/models/damage.pt", "PARTS_WEIGHTS": "/models/parts.pt", "CNN_WEIGHTS": "/models/cnn.pt",
          "DAMAGE_IMGSZ": "640", "ASSESSOR_FACTORY": "src.pipeline.inference:RealAssessor",
          "STORAGE_DIR": "/data", "YOLO_CONFIG_DIR": "/tmp/ultralytics", "PYTHONPATH": APP_DIR})
    .add_local_file(str(ROOT / "runs/damage_640/weights/best.pt"), "/models/damage.pt", copy=True)
    .add_local_file(str(ROOT / "runs/parts/weights/best.pt"), "/models/parts.pt", copy=True)
    .add_local_file(str(ROOT / "runs/cnn/best.pt"), "/models/cnn.pt", copy=True)
    .add_local_dir(str(ROOT / "backend"), f"{APP_DIR}/backend", ignore=IGNORE)
    .add_local_dir(str(ROOT / "pricing"), f"{APP_DIR}/pricing", ignore=IGNORE)
    .add_local_dir(str(ROOT / "src"), f"{APP_DIR}/src", ignore=IGNORE + ["**/data/raw/**"])
    .add_local_file(str(ROOT / "deploy/hf_app.py"), f"{APP_DIR}/deploy/hf_app.py")
    .add_local_dir(str(ROOT / "frontend/dist"), f"{APP_DIR}/deploy/frontend_dist")
)

storage = modal.Volume.from_name("muayin-storage", create_if_missing=True)
app = modal.App("muayin")


def _secret() -> modal.Secret:
    c = json.loads(CRED.read_text()) if CRED.exists() else {}
    return modal.Secret.from_dict({"SECRET_KEY": c.get("secret_key", ""),
                                   "DEMO_CUSTOMER_PASSWORD": c.get("demo_customer", ""),
                                   "DEMO_INSURER_PASSWORD": c.get("demo_insurer", "")})


@app.function(image=image, volumes={"/data": storage}, secrets=[_secret()], cpu=2.0, memory=4096,
              scaledown_window=300, max_containers=1, timeout=600)
@modal.concurrent(max_inputs=8)
@modal.asgi_app(label="muayin")
def web():
    import sys
    sys.path.insert(0, APP_DIR)
    from deploy.hf_app import app as fastapi_app
    return fastapi_app
