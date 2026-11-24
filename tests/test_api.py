import io
from datetime import date
from uuid import uuid4

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import select

from backend.app.assessor import FakeAssessor
from backend.app.auth import hash_password
from backend.app.main import create_app
from backend.app.models import AuditLog, Claim, Photo, User
from backend.app.settings import Settings


@pytest.fixture
def api(tmp_path):
    settings = Settings(database_url="sqlite://", storage_dir=tmp_path / "storage", secret_key="test-only-secret-key-with-at-least-32-bytes")
    app = create_app(settings, FakeAssessor())
    with TestClient(app) as client:
        with app.state.sessions() as session:
            for username, role in [("alice", "customer"), ("bob", "customer"), ("reviewer", "insurer")]:
                session.add(User(id=username, username=username, password_hash=hash_password("test-password"), role=role))
            session.commit()
        yield client, app


def auth(client, name="alice"):
    response = client.post("/api/v1/auth/login", data={"username": name, "password": "test-password"})
    assert response.status_code == 200
    return {"Authorization": "Bearer " + response.json()["access_token"]}


def image(exif_date=None):
    output = io.BytesIO()
    pixels = np.random.default_rng(42).integers(0, 256, (100, 100, 3), dtype=np.uint8)
    exif = Image.Exif()
    if exif_date:
        exif[306] = exif_date
    Image.fromarray(pixels).save(output, format="JPEG", exif=exif)
    return output.getvalue()


def submit(client, headers, key=None, raw=None, count=1, **kwargs):
    return client.post("/api/v1/claims", headers={**headers, "Idempotency-Key": key or str(uuid4())},
        data={"car_class": "economy", "make": "Kia", "model": "Rio", "year": "2020",
              "accident_date": "2026-01-01", **kwargs},
        files=[("photos[]", ("photo.jpg", raw if raw is not None else image(), "image/jpeg")) for _ in range(count)])


def test_login_and_unauthenticated(api):
    client, _ = api
    assert client.get("/api/v1/health").status_code == 200
    assert client.get("/api/v1/claims").status_code == 401
    assert client.post("/api/v1/auth/login", data={"username": "alice", "password": "bad"}).status_code == 401
    assert client.get("/api/v1/claims", headers={"Authorization": "Bearer invalid"}).status_code == 401


def test_create_list_get_pdf_and_private_photo(api):
    client, app = api
    headers = auth(client)
    response = submit(client, headers, raw=image("2025:01:01 12:00:00"))
    assert response.status_code == 201, response.text
    claim = response.json()
    assert claim["status"] == "submitted"
    assert claim["estimate"]["prices_are_demo"]
    assert claim["model_version"].startswith("fake")
    assert claim["pricing_version"] == claim["estimate"]["pricing_version"]
    assert claim["photos"][0]["damages"][0]["polygon"]
    assert any(s["code"] == "exif_date_mismatch" for s in claim["review_signals"])
    assert client.get("/api/v1/claims", headers=headers).json()[0]["id"] == claim["id"]
    assert client.get(f"/api/v1/claims/{claim['id']}", headers=headers).json() == claim
    report = client.get(f"/api/v1/claims/{claim['id']}/report.pdf", headers=headers)
    assert report.status_code == 200 and report.content.startswith(b"%PDF")
    photo_url = claim["photos"][0]["url"]
    assert client.get(photo_url).status_code == 401
    stored = client.get(photo_url, headers=headers)
    assert stored.status_code == 200
    with Image.open(io.BytesIO(stored.content)) as cleaned:
        assert not cleaned.getexif()
    with app.state.sessions() as session:
        record = session.get(Claim, claim["id"])
        assert record.model_version == claim["model_version"]
        assert record.pricing_version == claim["pricing_version"]


def test_report_embeds_each_stored_blurred_photo(api, monkeypatch):
    from backend.app import reports

    client, app = api
    colors = iter([(20, 80, 120), (130, 40, 70)])
    # Make redaction unmistakably different from the uploaded random pixels.
    monkeypatch.setattr(app.state.privacy_filter, "redact",
                        lambda pixels: np.full_like(pixels, next(colors)))
    headers = auth(client)
    claim = submit(client, headers, count=2).json()
    seen = []
    original_draw = reports.AnnotatedPhoto.draw

    def record_draw(photo):
        seen.append((photo.image.getRGBData(), photo.damages))
        original_draw(photo)

    monkeypatch.setattr(reports.AnnotatedPhoto, "draw", record_draw)
    response = client.get(f"/api/v1/claims/{claim['id']}/report.pdf", headers=headers)
    assert response.status_code == 200
    assert response.content.count(b"/Subtype /Image") == 2
    assert len(seen) == 2
    for actual, photo in zip(seen, claim["photos"]):
        stored = client.get(photo["url"], headers=headers)
        with Image.open(io.BytesIO(stored.content)) as image:
            assert actual[0] == image.convert("RGB").tobytes()
        assert actual[1] == photo["damages"]
        assert actual[1][0]["polygon"]


def test_idempotency_and_conflict(api):
    client, app = api
    headers = auth(client)
    first = submit(client, headers, key="same").json()
    again = submit(client, headers, key="same")
    assert again.status_code == 201 and again.json()["id"] == first["id"]
    assert submit(client, headers, key="same", model="Other").status_code == 409
    with app.state.sessions() as session:
        assert len(session.scalars(select(Claim)).all()) == 1
        assert len(session.scalars(select(Photo)).all()) == 1


def test_ownership_and_insurer_audit(api):
    client, app = api
    alice, bob, reviewer = [auth(client, name) for name in ("alice", "bob", "reviewer")]
    claim = submit(client, alice).json()
    path = f"/api/v1/claims/{claim['id']}"
    assert client.get(path, headers=bob).status_code == 404
    assert client.get(path + "/report.pdf", headers=bob).status_code == 404
    assert client.get(claim["photos"][0]["url"], headers=bob).status_code == 404
    assert client.get("/api/v1/claims", headers=bob).json() == []
    assert len(client.get("/api/v1/claims", headers=reviewer).json()) == 1
    assert client.patch(path, headers=alice, json={"status": "approved", "note": "ok"}).status_code == 403
    changed = client.patch(path, headers=reviewer, json={"status": "approved", "note": "Reviewed demo"})
    assert changed.status_code == 200 and changed.json()["status"] == "approved"
    with app.state.sessions() as session:
        audit = session.scalar(select(AuditLog))
        assert (audit.actor_id, audit.old_status, audit.new_status, audit.note) == ("reviewer", "submitted", "approved", "Reviewed demo")
    assert client.get(path, headers=alice).json()["status"] == "approved"


def test_upload_limits_and_validation(api):
    client, app = api
    headers = auth(client)
    assert submit(client, headers, count=9).status_code == 413
    assert submit(client, headers, raw=b"x" * (10 * 1024 * 1024 + 1)).status_code == 413
    assert submit(client, headers, raw=b"invalid image").status_code == 422
    assert submit(client, headers, car_class="luxury").status_code == 422
    assert submit(client, headers, accident_date="2999-01-01").status_code == 422
    assert list(app.state.settings.storage_dir.iterdir()) == []


def test_duplicate_and_high_total_review_signals(api):
    client, app = api
    headers = auth(client)
    assert submit(client, headers).status_code == 201
    app.state.settings.review_high_totals["economy"] = 1
    second = submit(client, headers).json()
    codes = {s["code"] for s in second["review_signals"]}
    assert {"duplicate_photo", "high_total_for_class"} <= codes
    assert second["status"] == "submitted"  # Signals alone do not judge a claim.


def test_no_reliable_part_routes_to_review(api):
    client, app = api
    class NoParts(FakeAssessor):
        def assess(self, images, photo_ids):
            result = super().assess(images, photo_ids)
            for det in result:
                det.parts = []
            return result
    app.state.assessor = NoParts()
    response = submit(client, auth(client))
    assert response.status_code == 201
    claim = response.json()
    assert claim["status"] == "expert_review"
    assert claim["estimate"]["lines"][0]["cost_low"] is None


def test_streamed_total_upload_limit(api):
    client, app = api
    # Exercise ASGI middleware without a Content-Length or multipart parsing.
    limit = app.state.settings.max_photo_bytes * app.state.settings.max_photos + 65536
    response = client.post("/api/v1/claims", content=(b"x" * 65536 for _ in range(limit // 65536 + 1)))
    assert response.status_code == 413
