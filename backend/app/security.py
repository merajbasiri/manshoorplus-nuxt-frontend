import hashlib
import uuid
from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from fastapi import HTTPException, status
from jwt import InvalidTokenError

from app.config import get_settings
from app.models import AuthSession, User, utc_now

_hasher = PasswordHasher()
ACCESS_TOKEN_SECONDS = 15 * 60


def normalize_email(email: str) -> str:
    return email.strip().lower()


def hash_password(password: str) -> str:
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return _hasher.verify(password_hash, password)
    except (VerificationError, InvalidHashError):
        return False


def sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def require_bearer(value: str | None) -> str:
    if not value:
        raise HTTPException(status_code=401, detail="توکن ارسال نشده است")
    parts = value.split()
    if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1]:
        raise HTTPException(status_code=401, detail="قالب توکن باید Bearer باشد")
    return parts[1]


def make_jwt(user_id: str, session_id: str, kind: str, expires: datetime) -> str:
    now = datetime.now(timezone.utc)
    settings = get_settings()
    return jwt.encode(
        {
            "sub": user_id,
            "sid": session_id,
            "typ": kind,
            "jti": str(uuid.uuid4()),
            "iss": settings.jwt_issuer,
            "aud": settings.jwt_audience,
            "iat": int(now.timestamp()),
            "nbf": int(now.timestamp()),
            "exp": int(expires.timestamp()),
        },
        settings.jwt_secret_key,
        algorithm="HS256",
    )


def decode_token(token: str, expected_kind: str) -> dict:
    settings = get_settings()
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=["HS256"],
            audience=settings.jwt_audience,
            issuer=settings.jwt_issuer,
            options={"require": ["sub", "sid", "jti", "typ", "exp", "iat", "nbf", "iss", "aud"]},
        )
        if payload.get("typ") != expected_kind or not all(
            isinstance(payload.get(key), str) and payload[key] for key in ("sub", "sid", "jti")
        ):
            raise InvalidTokenError("wrong token type or missing identifiers")
        return payload
    except InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="توکن معتبر نیست یا منقضی شده است") from None


def issue_tokens(user_id: str, session: AuthSession) -> tuple[str, str]:
    now = datetime.now(timezone.utc)
    expires = session.expires_at.replace(tzinfo=timezone.utc)
    access = make_jwt(user_id, session.id, "access", now + timedelta(seconds=ACCESS_TOKEN_SECONDS))
    refresh = make_jwt(user_id, session.id, "refresh", expires)
    return access, refresh


def new_session(user: User) -> tuple[AuthSession, str, str]:
    settings = get_settings()
    session = AuthSession(
        id=str(uuid.uuid4()),
        user_id=user.id,
        token_hash="",  # only SHA-256 of current refresh JWT is persisted
        expires_at=utc_now() + timedelta(days=settings.session_lifetime_days),
    )
    access, refresh = issue_tokens(user.id, session)
    session.token_hash = sha256(refresh)
    return session, access, refresh
