import hashlib
import hmac
import os
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt
from sqlalchemy import select

from .models import User


def hash_password(password: str) -> str:
    salt = os.urandom(16).hex()
    derived = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 600_000).hex()
    return f"pbkdf2_sha256$600000${salt}${derived}"


def verify_password(password: str, encoded: str) -> bool:
    algorithm, iterations, salt, expected = encoded.split("$")
    if algorithm != "pbkdf2_sha256":
        return False
    actual = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), int(iterations)).hex()
    return hmac.compare_digest(actual, expected)


def create_token(user: User, settings) -> str:
    now = datetime.now(timezone.utc)
    return jwt.encode({"sub": user.id, "iat": now, "exp": now + timedelta(minutes=settings.token_minutes)},
                      settings.secret_key, algorithm="HS256")


def seed_users(session):
    """Explicit opt-in: passwords have no built-in default."""
    for role in ("customer", "insurer"):
        username = os.getenv(f"DEMO_{role.upper()}_USERNAME", f"demo_{role}")
        password = os.getenv(f"DEMO_{role.upper()}_PASSWORD")
        if password and session.scalar(select(User).where(User.username == username)) is None:
            session.add(User(id=str(uuid4()), username=username, password_hash=hash_password(password), role=role))
    session.commit()
