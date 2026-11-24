"""Manual end-to-end smoke test: real models behind the real API (not run by pytest).

Starts the backend on a temporary database with random demo passwords, logs in as
customer and insurer, submits a 2-photo claim, changes its status, checks the
customer cannot approve, downloads the PDF, and writes a JSON record.

Run:  .venv\\Scripts\\python tests\\manual\\smoke_real_models.py
Needs weights (DAMAGE_WEIGHTS / PARTS_WEIGHTS env or runs/*/weights/best.pt).
Output: runs/smoke_test/record.json + report.pdf
"""
import json
import os
import secrets
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "runs" / "smoke_test"
PHOTOS = ["003229", "000257"]  # CarDD test photos (local only)
PORT = 8765


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp())
    cp, ip = secrets.token_urlsafe(16), secrets.token_urlsafe(16)
    env = {**os.environ, "SECRET_KEY": secrets.token_urlsafe(48), "DEMO_CUSTOMER_PASSWORD": cp,
           "DEMO_INSURER_PASSWORD": ip, "STORAGE_DIR": str(tmp / "storage"),
           "DATABASE_URL": f"sqlite:///{(tmp / 'claims.db').as_posix()}",
           "ASSESSOR_FACTORY": "src.pipeline.inference:RealAssessor"}
    srv = subprocess.Popen([sys.executable, "-m", "uvicorn", "backend.app.main:app", "--port", str(PORT)],
                           cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    B = f"http://localhost:{PORT}/api/v1"
    rec = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "steps": []}
    try:
        for _ in range(120):
            try:
                rec["health"] = httpx.get(B + "/health").json(); break
            except httpx.HTTPError:
                time.sleep(1)
        tok = lambda u, p: httpx.post(B + "/auth/login", data={"username": u, "password": p}).json()["access_token"]
        ct, it = tok("demo_customer", cp), tok("demo_insurer", ip)
        files = [("photos[]", (f"{n}.jpg", open(ROOT / f"data/processed/yolo_damage/images/test/{n}.jpg", "rb"), "image/jpeg"))
                 for n in PHOTOS]
        r = httpx.post(B + "/claims", headers={"Authorization": f"Bearer {ct}", "Idempotency-Key": str(uuid.uuid4())},
                       data={"car_class": "mid", "make": "Hyundai", "model": "Elantra", "year": "2018",
                             "accident_date": "2026-11-20"}, files=files, timeout=600)
        c = r.json()
        rec["steps"].append({"step": "customer creates claim", "status": r.status_code})
        rec["claim"] = {"model_version": c.get("model_version"), "pricing_version": c.get("pricing_version"),
                        "estimate": c.get("estimate"), "review_signals": c.get("review_signals"),
                        "photos": [{"damages": len(p["damages"]), "parts": len(p["parts"])} for p in c.get("photos", [])]}
        cid = c["id"]
        p = httpx.patch(B + f"/claims/{cid}", headers={"Authorization": f"Bearer {it}"}, json={"status": "expert_review", "note": "smoke"})
        rec["steps"].append({"step": "insurer sets expert_review", "status": p.status_code})
        p = httpx.patch(B + f"/claims/{cid}", headers={"Authorization": f"Bearer {ct}"}, json={"status": "approved", "note": "x"})
        rec["steps"].append({"step": "customer tries to approve (must be 403)", "status": p.status_code})
        pdf = httpx.get(B + f"/claims/{cid}/report.pdf", headers={"Authorization": f"Bearer {it}"})
        rec["steps"].append({"step": "insurer downloads PDF", "status": pdf.status_code, "bytes": len(pdf.content)})
        (OUT / "report.pdf").write_bytes(pdf.content)
    finally:
        srv.terminate()
    (OUT / "record.json").write_text(json.dumps(rec, indent=2, default=str))
    print(json.dumps(rec["steps"], indent=2)); print("total", rec["claim"]["estimate"]["total_low"], "-", rec["claim"]["estimate"]["total_high"])


if __name__ == "__main__":
    main()
