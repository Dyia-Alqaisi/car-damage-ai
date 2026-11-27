import hashlib
import importlib
import json
import logging
import os
from contextlib import asynccontextmanager
from dataclasses import asdict
from datetime import date, datetime, timezone
from typing import Annotated, Literal
from uuid import uuid4

import jwt
from fastapi import Depends, FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.responses import FileResponse, Response
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from src.pricing.engine import PriceBook, price_claim
from src.pricing.severity import SeverityConfig, assess_photo
from src.pricing.types import CarInfo

from .assessor import Assessor, FakeAssessor
from .auth import create_token, seed_users, verify_password
from .limits import UploadBodyLimit
from .models import AuditLog, Base, Claim, Photo, User
from .photos import PrivacyFilter, decode_photo, mask_polygon
from .reports import report_pdf
from .settings import Settings

logger = logging.getLogger(__name__)
oauth2 = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


class StatusPatch(BaseModel):
    status: Literal["submitted", "approved", "rejected", "expert_review"]
    note: str = Field(min_length=1, max_length=2000)


def load_assessor() -> Assessor:
    factory = os.getenv("ASSESSOR_FACTORY")
    if factory:
        module, name = factory.split(":", 1)
        try:
            return getattr(importlib.import_module(module), name)()
        except (ImportError, FileNotFoundError):
            logger.warning("Model files/dependencies unavailable; using deterministic FakeAssessor")
    else:
        logger.warning("ASSESSOR_FACTORY is unset; using deterministic FakeAssessor")
    return FakeAssessor()


def create_app(settings: Settings | None = None, assessor: Assessor | None = None,
               prices: PriceBook | None = None) -> FastAPI:
    settings = settings or Settings()
    kwargs = {"connect_args": {"check_same_thread": False}} if settings.database_url.startswith("sqlite") else {}
    if settings.database_url in {"sqlite://", "sqlite:///:memory:"}:
        kwargs["poolclass"] = StaticPool
    engine = create_engine(settings.database_url, **kwargs)
    sessions = sessionmaker(engine, expire_on_commit=False)

    @asynccontextmanager
    async def lifespan(app):
        settings.storage_dir.mkdir(parents=True, exist_ok=True)
        Base.metadata.create_all(engine)
        with sessions() as session:
            seed_users(session)
        app.state.assessor = assessor if assessor is not None else load_assessor()
        app.state.prices = prices if prices is not None else PriceBook()
        app.state.severity = SeverityConfig.load()
        app.state.privacy_filter = PrivacyFilter()
        try:
            yield
        finally:
            engine.dispose()

    app = FastAPI(title="Car Damage Assessment", lifespan=lifespan)
    app.state.sessions = sessions
    app.state.settings = settings
    app.add_middleware(UploadBodyLimit, max_bytes=settings.max_photo_bytes * settings.max_photos + 65536)

    def db():
        with sessions() as session:
            yield session

    def current_user(token: Annotated[str, Depends(oauth2)], session=Depends(db)):
        try:
            claims = jwt.decode(token, settings.secret_key, algorithms=["HS256"],
                                options={"require": ["sub", "exp", "iat"]})
            user = session.get(User, claims["sub"])
            if user is None or user.role not in {"customer", "insurer"}:
                raise ValueError("Unknown user")
            return user
        except (jwt.PyJWTError, ValueError, TypeError):
            raise HTTPException(401, "Invalid or expired token", headers={"WWW-Authenticate": "Bearer"}) from None

    def owned_claim(claim_id, user, session):
        claim = session.get(Claim, claim_id)
        if claim is None or (user.role != "insurer" and claim.customer_id != user.id):
            raise HTTPException(404, "Claim not found")
        return claim

    def claim_out(claim):
        return {**claim.payload, "status": claim.status}

    @app.get("/api/v1/health")
    def health():
        return {"status": "ok", "model_version": getattr(app.state.assessor, "model_version", type(app.state.assessor).__name__)}

    @app.post("/api/v1/auth/login")
    def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], session=Depends(db)):
        user = session.scalar(select(User).where(User.username == form.username))
        if user is None or not verify_password(form.password, user.password_hash):
            raise HTTPException(401, "Incorrect username or password", headers={"WWW-Authenticate": "Bearer"})
        return {"access_token": create_token(user, settings), "token_type": "bearer", "role": user.role}

    @app.post("/api/v1/claims", status_code=201)
    def create_claim(
        photos: Annotated[list[UploadFile], File(alias="photos[]")],
        car_class: Annotated[Literal["economy", "mid", "suv"], Form()],
        make: Annotated[str, Form(min_length=1, max_length=100)],
        model: Annotated[str, Form(min_length=1, max_length=100)],
        year: Annotated[int, Form(ge=1900, le=date.today().year + 1)],
        accident_date: Annotated[date, Form()],
        idempotency_key: Annotated[str, Header(alias="Idempotency-Key", min_length=1, max_length=200)],
        user=Depends(current_user), session=Depends(db),
    ):
        if user.role != "customer":
            raise HTTPException(403, "Only customers submit claims")
        if not 1 <= len(photos) <= settings.max_photos:
            raise HTTPException(413, f"Upload 1-{settings.max_photos} photos")
        if accident_date > date.today():
            raise HTTPException(422, "accident_date cannot be in the future")
        car = CarInfo(car_class, make.strip(), model.strip(), year)
        if not car.make or not car.model:
            raise HTTPException(422, "make and model cannot be blank")
        fingerprint = hashlib.sha256(json.dumps({**asdict(car), "accident_date": accident_date.isoformat()}, sort_keys=True).encode())
        raws = []
        try:
            for photo in photos:
                raw = photo.file.read(settings.max_photo_bytes + 1)
                if len(raw) > settings.max_photo_bytes:
                    raise HTTPException(413, "Each photo must be at most 10 MB")
                if photo.content_type not in {"image/jpeg", "image/png"}:
                    raise HTTPException(415, "Only JPEG and PNG photos are supported")
                fingerprint.update(hashlib.sha256(raw).digest())
                raws.append(raw)
        finally:
            for photo in photos:
                photo.file.close()
        request_hash = fingerprint.hexdigest()

        def previous_result():
            prior = session.scalar(select(Claim).where(Claim.customer_id == user.id, Claim.idempotency_key == idempotency_key))
            if prior is not None:
                if prior.request_hash != request_hash:
                    raise HTTPException(409, "Idempotency-Key was already used with different content")
                return claim_out(prior)
            return None

        previous = previous_result()
        if previous is not None:
            return previous
        decoded = [decode_photo(raw, settings, app.state.privacy_filter) for raw in raws]
        photo_ids = [str(uuid4()) for _ in decoded]
        # RealAssessor consumes OpenCV BGR arrays; decoding/storage use RGB.
        detections = app.state.assessor.assess([p[0][:, :, ::-1].copy() for p in decoded], photo_ids)
        if len(detections) != len(decoded) or any(
            det.photo_id != pid or (det.height, det.width) != image.shape[:2]
            for det, pid, (image, *_) in zip(detections, photo_ids, decoded)
        ):
            raise HTTPException(500, "Assessor violated the photo contract")
        assessed = [assess_photo(det, app.state.severity, app.state.prices.tables["repair_rules"])
                    for det in detections]
        estimate = price_claim([part for parts in assessed for part in parts], car, app.state.prices)
        model_version = getattr(app.state.assessor, "model_version",
                                getattr(app.state.assessor, "version", type(app.state.assessor).__name__))
        if isinstance(app.state.assessor, FakeAssessor):
            estimate.warnings.append("FakeAssessor: deterministic demo detections, not a trained model.")
        signals = []
        prior_hashes = session.execute(select(Photo.perceptual_hash)).scalars().all()
        for pid, (_, _, phash, captured) in zip(photo_ids, decoded):
            if any((int(phash, 16) ^ int(old, 16)).bit_count() <= 4 for old in prior_hashes):
                signals.append({"code": "duplicate_photo", "message": f"Photo {pid} resembles a photo in another claim; manual review only."})
            if captured and (captured > accident_date or (accident_date - captured).days > 30):
                signals.append({"code": "exif_date_mismatch", "message": f"Photo {pid} metadata date differs from accident date; metadata may be inaccurate."})
        if estimate.total_high > settings.review_high_totals[car_class]:
            signals.append({"code": "high_total_for_class", "message": "Total exceeds the provisional car-class review threshold; this norm is not calibrated."})
        no_parts = any(not any(p.confidence >= .4 for p in det.parts) for det in detections)
        if no_parts:
            signals.append({"code": "no_reliable_car_part", "message": "A photo has no car part at confidence >= 0.4; manual review required."})
        status = "expert_review" if no_parts or any(
            l.decision == "expert_review" or l.needs_expert_confirmation for l in estimate.lines
        ) else "submitted"
        claim_id = str(uuid4())
        created = datetime.now(timezone.utc)
        photo_payloads = []
        for det, parts in zip(detections, assessed):
            damages = []
            for d in det.damages:
                assignments = [p for p in parts if p.part_instance_index >= 0 and
                    d.label in p.damages and d.mask.sum() > 0 and
                    (d.mask & det.parts[p.part_instance_index].mask).sum() / d.mask.sum() >= app.state.severity.assignment_overlap]
                if not assignments and d.mask.any():
                    assignments = [p for p in parts if p.part_instance_index < 0 and d.label in p.damages]
                # Repeat a polygon when one damage belongs to multiple instances.
                for part in assignments:
                    damages.append({"label": d.label, "confidence": float(d.confidence), "polygon": mask_polygon(d.mask),
                                    "part": part.part, "severity": part.severity})
            photo_payloads.append({"photo_id": det.photo_id,
                "url": f"/api/v1/claims/{claim_id}/photos/{det.photo_id}",
                "width": det.width, "height": det.height, "damages": damages,
                "parts": [{"label": p.label, "polygon": mask_polygon(p.mask)} for p in det.parts],
                "photo_check": det.photo_check})
        payload = {"id": claim_id, "status": status, "created_at": created.isoformat(),
                   "car": {**asdict(car), "accident_date": accident_date.isoformat()},
                   "photos": photo_payloads, "estimate": asdict(estimate), "review_signals": signals,
                   "model_version": model_version, "pricing_version": estimate.pricing_version}
        stored = []
        try:
            session.add(Claim(id=claim_id, customer_id=user.id, status=status, created_at=created,
                idempotency_key=idempotency_key, request_hash=request_hash, model_version=model_version,
                pricing_version=estimate.pricing_version, payload=payload))
            session.flush()  # Reserve unique customer/key before writing files.
            for pid, (_, clean, phash, _) in zip(photo_ids, decoded):
                path = settings.storage_dir / f"{pid}.jpg"
                stored.append(path)
                path.write_bytes(clean)
                session.add(Photo(id=pid, claim_id=claim_id, path=str(path.resolve()), perceptual_hash=phash))
            session.commit()
        except IntegrityError:
            session.rollback()
            for path in stored:
                path.unlink(missing_ok=True)
            prior = previous_result()
            if prior is None:
                raise
            return prior
        except Exception:
            session.rollback()
            for path in stored:
                path.unlink(missing_ok=True)
            raise
        return payload

    @app.get("/api/v1/claims")
    def list_claims(user=Depends(current_user), session=Depends(db)):
        query = select(Claim).order_by(Claim.created_at.desc())
        if user.role == "customer":
            query = query.where(Claim.customer_id == user.id)
        return [claim_out(c) for c in session.scalars(query)]

    @app.get("/api/v1/claims/{claim_id}")
    def get_claim(claim_id: str, user=Depends(current_user), session=Depends(db)):
        return claim_out(owned_claim(claim_id, user, session))

    @app.patch("/api/v1/claims/{claim_id}")
    def patch_claim(claim_id: str, patch: StatusPatch, user=Depends(current_user), session=Depends(db)):
        if user.role != "insurer":
            raise HTTPException(403, "Insurer role required")
        claim = owned_claim(claim_id, user, session)
        # UPDATE with the observed status prevents a concurrent reviewer silently
        # overwriting a newer decision; audit and status commit atomically.
        from sqlalchemy import update
        old_status = claim.status
        result = session.execute(update(Claim).where(Claim.id == claim.id, Claim.status == old_status)
                                 .values(status=patch.status).execution_options(synchronize_session=False))
        if result.rowcount != 1:
            session.rollback()
            raise HTTPException(409, "Claim changed; reload before reviewing")
        session.add(AuditLog(claim_id=claim.id, actor_id=user.id, old_status=old_status,
                             new_status=patch.status, note=patch.note))
        session.commit()
        session.refresh(claim)
        return claim_out(claim)

    @app.get("/api/v1/claims/{claim_id}/report.pdf")
    def get_report(claim_id: str, user=Depends(current_user), session=Depends(db)):
        claim = owned_claim(claim_id, user, session)
        photo_paths = {photo.id: photo.path for photo in session.scalars(
            select(Photo).where(Photo.claim_id == claim.id))}
        return Response(report_pdf(claim_out(claim), photo_paths), media_type="application/pdf",
                        headers={"Content-Disposition": f'attachment; filename="claim-{claim.id}.pdf"'})

    @app.get("/api/v1/claims/{claim_id}/photos/{photo_id}")
    def get_photo(claim_id: str, photo_id: str, user=Depends(current_user), session=Depends(db)):
        owned_claim(claim_id, user, session)
        photo = session.get(Photo, photo_id)
        if photo is None or photo.claim_id != claim_id:
            raise HTTPException(404, "Photo not found")
        return FileResponse(photo.path, media_type="image/jpeg", headers={"Cache-Control": "private, no-store"})

    return app


app = create_app()
