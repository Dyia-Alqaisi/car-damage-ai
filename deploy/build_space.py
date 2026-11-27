"""Build and (optionally) upload the Hugging Face Space.

    .venv\\Scripts\\python deploy\\build_space.py            # only assemble runs/hf_space/ (check it)
    .venv\\Scripts\\python deploy\\build_space.py --upload   # + private model repo + Space + secrets

Needs `hf auth login` (Write token) for --upload.
- Model files go to a PRIVATE model repo (CarDD licence); the Space downloads them with an HF_TOKEN secret.
- Login passwords for the two demo users are generated here, stored only in
  deploy/.space_credentials.json (gitignored) and set as Space secrets.
"""
import argparse
import json
import secrets
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAGE = ROOT / "runs" / "hf_space"
USER = "Dyia-Alqaisi"
SPACE = f"{USER}/muayin"
MODEL_REPO = f"{USER}/car-damage-models"
CRED = ROOT / "deploy" / ".space_credentials.json"
WEIGHTS = {
    "damage_yolo26m_seg_640.pt": ROOT / "runs/damage_640/weights/best.pt",
    "parts_yolo26m_seg_640.pt": ROOT / "runs/parts/weights/best.pt",
    "cnn_efficientnet_b0.pt": ROOT / "runs/cnn/best.pt",
}
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", "storage", "node_modules", "dist", "output", ".pytest_tmp", "*.db", "*.jpg", "*.png")

SPACE_README = """---
title: Mu'ayin · مُعاين
emoji: 🚗
colorFrom: green
colorTo: gray
sdk: docker
app_port: 7860
pinned: false
short_description: AI car-damage inspection and repair estimate demo (Jordan)
---

# Mu'ayin · مُعاين — demo

Internship project (TJDEED Technology, Amman). Upload photos of a damaged car → AI finds the damage and the
damaged parts → repair or replace → estimated cost range in JOD → insurer review → PDF report.

* **Login required** (demo accounts are shared privately).
* **Prices are DEMO examples**, not real Jordanian garage prices.
* Research prototype: estimates need human review. Models trained on the CarDD dataset (research use only).
"""


def assemble():
    shutil.rmtree(STAGE, ignore_errors=True)
    STAGE.mkdir(parents=True)
    for d in ["backend", "pricing", "frontend", "src/pricing", "src/pipeline"]:
        shutil.copytree(ROOT / d, STAGE / d, ignore=IGNORE)
    for f in ["src/__init__.py", "src/training/__init__.py", "src/training/train_cnn.py",
              "src/data/__init__.py", "src/data/blur.py", "deploy/hf_app.py"]:
        (STAGE / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / f, STAGE / f)
    shutil.copy2(ROOT / "deploy/Dockerfile", STAGE / "Dockerfile")
    shutil.copy2(ROOT / "deploy/requirements-deploy.txt", STAGE / "requirements-deploy.txt")
    (STAGE / "README.md").write_text(SPACE_README, encoding="utf-8")
    n = sum(1 for p in STAGE.rglob("*") if p.is_file())
    mb = sum(p.stat().st_size for p in STAGE.rglob("*") if p.is_file()) / 1e6
    print(f"Space folder ready: {STAGE}  ({n} files, {mb:.1f} MB) — contains no model files and no photos")


def upload():
    from huggingface_hub import HfApi

    api = HfApi()
    print("logged in as", api.whoami()["name"])
    api.create_repo(MODEL_REPO, repo_type="model", private=True, exist_ok=True)
    for name, path in WEIGHTS.items():
        api.upload_file(path_or_fileobj=str(path), path_in_repo=name, repo_id=MODEL_REPO,
                        commit_message=f"Upload {name}")
    print("models uploaded to PRIVATE repo", MODEL_REPO)

    if not CRED.exists():
        CRED.write_text(json.dumps({"demo_customer": secrets.token_urlsafe(10),
                                    "demo_insurer": secrets.token_urlsafe(10),
                                    "secret_key": secrets.token_urlsafe(48)}, indent=2))
    c = json.loads(CRED.read_text())
    api.create_repo(SPACE, repo_type="space", space_sdk="docker", private=False, exist_ok=True)
    # The Space reads the private model repo with an HF_TOKEN secret. The owner adds that secret
    # herself (a fine-grained READ token) — this script never copies a login token anywhere.
    for k, v in {"SECRET_KEY": c["secret_key"],
                 "DEMO_CUSTOMER_PASSWORD": c["demo_customer"], "DEMO_INSURER_PASSWORD": c["demo_insurer"]}.items():
        api.add_space_secret(SPACE, k, v)
    api.upload_folder(folder_path=str(STAGE), repo_id=SPACE, repo_type="space", commit_message="Deploy Mu'ayin demo")
    print(f"Space uploaded: https://huggingface.co/spaces/{SPACE}")
    print(f"Demo logins are in {CRED} (local only).")
    print("NEXT: add a Space secret named HF_TOKEN (a READ token) in the Space settings, then restart the Space.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--upload", action="store_true")
    a = ap.parse_args()
    assemble()
    if a.upload:
        upload()
