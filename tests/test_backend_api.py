import io
from dataclasses import replace
from uuid import uuid4
import pytest
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import select
from backend.app.main import create_app
from backend.app.settings import Settings
from backend.app.assessor import FakeAssessor
from backend.app.auth import hash_password
from backend.app.models import AuditLog, User
from src.pricing.types import ClaimEstimate
from src.pricing.engine import PriceBook


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DEMO_CUSTOMER_PASSWORD", "test-customer-password")
    monkeypatch.setenv("DEMO_INSURER_PASSWORD", "test-insurer-password")
    app = create_app(Settings(database_url="sqlite://", storage_dir=tmp_path, secret_key="test-secret-key-at-least-32-bytes!"), FakeAssessor())
    with TestClient(app) as c:
        yield c


def auth(client, role="customer"):
    response = client.post("/api/v1/auth/login", data={"username": f"demo_{role}", "password": f"test-{role}-password"})
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def photo():
    stream = io.BytesIO()
    im = Image.new("RGB", (100, 80), "blue")
    exif = Image.Exif(); exif[306] = "2020:01:01 12:00:00"; exif[315] = "Private author"
    im.save(stream, format="JPEG", exif=exif)
    return stream.getvalue()


def create(client, headers=None, key="one", data=None, files=None):
    return client.post("/api/v1/claims", headers={**(headers or auth(client)), "Idempotency-Key": key},
        data=data or {"car_class": "economy", "make": "Kia", "model": "Picanto", "year": "2022", "accident_date": "2026-11-01"},
        files=files or [("photos[]", ("car.jpg", photo(), "image/jpeg"))])


def test_claim_flow_audit_pdf_and_idempotency(client):
    customer = auth(client)
    response = create(client, customer)
    assert response.status_code == 201, response.text
    claim = response.json(); cid = claim["id"]
    assert claim["estimate"]["prices_are_demo"]
    assert claim["model_version"].startswith("fake")
    assert claim["pricing_version"]
    assert claim["photos"][0]["damages"][0]["polygon"]
    assert any(s["code"] == "exif_date_mismatch" for s in claim["review_signals"])
    assert create(client, customer).json()["id"] == cid
    assert create(client, customer, data={"car_class": "mid", "make": "Kia", "model": "Picanto", "year": "2022", "accident_date": "2026-11-01"}).status_code == 409
    assert len(client.get("/api/v1/claims", headers=customer).json()) == 1
    assert client.get(f"/api/v1/claims/{cid}", headers=customer).status_code == 200
    image = client.get(claim["photos"][0]["url"], headers=customer)
    assert not Image.open(io.BytesIO(image.content)).getexif()
    assert client.get(f"/api/v1/claims/{cid}/report.pdf", headers=customer).content.startswith(b"%PDF")
    assert client.patch(f"/api/v1/claims/{cid}", headers=customer, json={"status": "approved", "note": "ok"}).status_code == 403
    insurer = auth(client, "insurer")
    assert client.patch(f"/api/v1/claims/{cid}", headers=insurer, json={"status": "approved", "note": "Reviewed"}).json()["status"] == "approved"
    with client.app.state.sessions() as db:
        audit = db.scalar(select(AuditLog))
        assert (audit.old_status, audit.new_status, audit.note) == ("submitted", "approved", "Reviewed")
    duplicate = create(client, customer, key="two").json()
    assert any(s["code"] == "duplicate_photo" for s in duplicate["review_signals"])


def test_ownership(client):
    claim = create(client).json()
    with client.app.state.sessions() as db:
        db.add(User(id=str(uuid4()), username="other", password_hash=hash_password("other-password"), role="customer")); db.commit()
    login = client.post("/api/v1/auth/login", data={"username": "other", "password": "other-password"}).json()
    headers = {"Authorization": f"Bearer {login['access_token']}"}
    assert client.get("/api/v1/claims", headers=headers).json() == []
    for url in [f"/api/v1/claims/{claim['id']}", f"/api/v1/claims/{claim['id']}/report.pdf", claim["photos"][0]["url"]]:
        assert client.get(url, headers=headers).status_code == 404


def test_limits_and_invalid_login(client):
    assert client.post("/api/v1/auth/login", data={"username": "demo_customer", "password": "bad"}).status_code == 401
    assert create(client, files=[("photos[]", ("x.jpg", b"x", "image/jpeg"))] * 9).status_code == 413
    assert create(client, files=[("photos[]", ("x.jpg", b"x" * (10*1024*1024+1), "image/jpeg"))]).status_code == 413
    assert create(client, files=[("photos[]", ("x.jpg", b"invalid", "image/jpeg"))]).status_code == 422


def test_high_total_is_only_review_signal(client):
    class HighPriceBook(PriceBook):
        pricing_version = "test-high-prices"

        def rule(self, damage, severity):
            return {"decision": "repair", "body_hours_low": "1", "body_hours_high": "2", "needs_paint": "no"}

        def labour(self, item):
            return (2000, 3000), False

    client.app.state.prices = HighPriceBook()
    response = create(client)
    assert response.status_code == 201, response.text
    claim = response.json()
    assert claim["status"] == "submitted"
    assert any(s["code"] == "high_total_for_class" for s in claim["review_signals"])


def test_backend_assessment_uses_active_csv_rules(client):
    for row in client.app.state.prices.tables["repair_rules"]:
        if row["damage_type"] == "dent" and row["severity"] == "minor":
            row["decision"] = "replace"
    response = create(client)
    assert response.status_code == 201, response.text
    line = response.json()["estimate"]["lines"][0]
    assert line["severity"] == "minor"
    assert line["decision"] == "replace"
    assert "part" in line["breakdown"]["components"]


def test_mixed_photo_decisions_keep_price_and_confirmation_in_api(client):
    class MixedViewAssessor(FakeAssessor):
        def assess(self, images, photo_ids):
            detections = super().assess(images, photo_ids)
            detections[0].damages[0].mask = detections[0].parts[0].mask.copy()
            detections[1].damages[0].label = "unknown_damage"
            return detections

    client.app.state.assessor = MixedViewAssessor()
    headers = auth(client)
    response = create(client, headers, files=[("photos[]", ("car.jpg", photo(), "image/jpeg"))] * 2)
    assert response.status_code == 201, response.text
    claim = response.json()
    assert claim["status"] == "expert_review"
    line = claim["estimate"]["lines"][0]
    assert line["decision"] == "replace"
    assert line["needs_expert_confirmation"] is True
    assert 0 < line["cost_low"] < line["cost_high"]
    assert claim["estimate"]["total_low"] == line["cost_low"]
    assert any("another photo of this part needs expert review: " in w
               and "unsupported_damage" in w for w in claim["estimate"]["warnings"])
    stored = client.get(f"/api/v1/claims/{claim['id']}", headers=headers).json()
    assert stored["estimate"] == claim["estimate"]
    assert create(client, headers, files=[("photos[]", ("car.jpg", photo(), "image/jpeg"))] * 2).json() == stored
    assert client.get(f"/api/v1/claims/{claim['id']}/report.pdf", headers=headers).content.startswith(b"%PDF")


def test_no_part_abstains_and_report_works(client):
    class MissingPartAssessor(FakeAssessor):
        def assess(self, images, photo_ids):
            return [replace(d, parts=[]) for d in super().assess(images, photo_ids)]

    client.app.state.assessor = MissingPartAssessor()
    claim = create(client).json()
    assert claim["status"] == "expert_review"
    assert claim["estimate"]["lines"][0]["cost_low"] is None
    assert client.get(f"/api/v1/claims/{claim['id']}/report.pdf", headers=auth(client)).content.startswith(b"%PDF")


def test_decoded_pixels_auth_and_total_body_limit(client):
    headers = auth(client)
    client.app.state.settings.max_image_pixels = 100
    assert create(client, headers).status_code == 413
    assert client.get("/api/v1/claims", headers={"Authorization": "Bearer invalid"}).status_code == 401
    # Test the actual streaming middleware without allocating an 80 MiB body.
    from backend.app.limits import UploadBodyLimit
    from fastapi import FastAPI
    app = FastAPI()
    app.add_middleware(UploadBodyLimit, max_bytes=100)
    with TestClient(app) as bounded:
        assert bounded.post("/test", content=iter([b"x" * 60, b"x" * 60])).status_code == 413
