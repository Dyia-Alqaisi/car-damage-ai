"""Start the backend locally with the REAL models and local test users.

Test passwords are generated once and saved in backend/storage/dev_credentials.json (gitignored).
Run: .venv\Scripts\python scripts\dev_backend.py   -> http://127.0.0.1:8000
"""
import json
import os
import secrets
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
cred_file = ROOT / "backend" / "storage" / "dev_credentials.json"
cred_file.parent.mkdir(parents=True, exist_ok=True)
if not cred_file.exists():
    cred_file.write_text(json.dumps({"demo_customer": secrets.token_urlsafe(12),
                                     "demo_insurer": secrets.token_urlsafe(12),
                                     "secret_key": secrets.token_urlsafe(48)}, indent=2))
c = json.loads(cred_file.read_text())
os.environ.setdefault("SECRET_KEY", c["secret_key"])
os.environ.setdefault("DEMO_CUSTOMER_PASSWORD", c["demo_customer"])
os.environ.setdefault("DEMO_INSURER_PASSWORD", c["demo_insurer"])
os.environ.setdefault("ASSESSOR_FACTORY", "src.pipeline.inference:RealAssessor")
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)
import uvicorn  # noqa: E402

uvicorn.run("backend.app.main:app", host="127.0.0.1", port=int(os.getenv("PORT", "8000")))
