from datetime import timedelta

from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.exception_handlers import http_exception_handler, request_validation_exception_handler
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import delete, func, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import get_settings
from app.db import get_db
from app.models import AuthSession, LoginAttempt, User, utc_now
from app.schemas import AuthResponse, LoginRequest, RegisterRequest, UserResponse
from app.security import (
    ACCESS_TOKEN_SECONDS,
    decode_token,
    hash_password,
    issue_tokens,
    new_session,
    normalize_email,
    require_bearer,
    sha256,
    verify_password,
)

app = FastAPI(
    title="Manshoor Plus API",
    description="Private FastAPI backend; JWT access token in Authorization header, refresh token in X-Refresh-Token header. Expose only via trusted Nuxt proxy.",
    version="0.6.0",
    docs_url="/docs" if get_settings().environment != "production" else None,
    redoc_url=None,
)
access_scheme = HTTPBearer(auto_error=False, scheme_name="AccessToken")


@app.get("/health")
def health():
    return {"status": "ok"}


def require_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(access_scheme),
    db: Session = Depends(get_db),
) -> User:
    if not credentials or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Authorization: Bearer access_token لازم است")
    claims = decode_token(credentials.credentials, "access")
    active = db.scalar(
        select(AuthSession).where(
            AuthSession.id == claims["sid"],
            AuthSession.user_id == claims["sub"],
            AuthSession.expires_at > utc_now(),
        )
    )
    if active is None:
        raise HTTPException(status_code=401, detail="نشست غیرفعال شده است")
    user = db.get(User, claims["sub"])
    if user is None:
        raise HTTPException(status_code=401, detail="کاربر پیدا نشد")
    return user


def token_response(user: User, access: str, refresh: str) -> AuthResponse:
    return AuthResponse(
        user=UserResponse.model_validate(user),
        access_token=access,
        refresh_token=refresh,
        expires_in=ACCESS_TOKEN_SECONDS,
    )


@app.post("/auth/register", status_code=status.HTTP_201_CREATED, response_model=AuthResponse)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    email = normalize_email(str(data.email))
    user = User(full_name=data.full_name, email=email, password_hash=hash_password(data.password))
    db.add(user)
    try:
        db.flush()
        session, access, refresh = new_session(user)
        db.add(session)
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="این ایمیل قبلاً ثبت شده است") from None
    return token_response(user, access, refresh)


@app.post("/auth/login", response_model=AuthResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    email = normalize_email(str(data.email))
    email_hash = sha256(email)
    now = utc_now()
    cutoff = now - timedelta(minutes=15)
    attempts = db.scalar(
        select(func.count(LoginAttempt.id)).where(
            LoginAttempt.email_hash == email_hash, LoginAttempt.occurred_at >= cutoff
        )
    ) or 0
    if attempts >= 5:
        raise HTTPException(status_code=429, detail="تلاش‌های زیادی انجام شده؛ ۱۵ دقیقه بعد دوباره تلاش کنید")

    user = db.scalar(select(User).where(User.email == email))
    if not user or not verify_password(data.password, user.password_hash):
        db.add(LoginAttempt(email_hash=email_hash, occurred_at=now))
        db.commit()
        raise HTTPException(status_code=401, detail="ایمیل یا رمز عبور اشتباه است")

    db.execute(delete(LoginAttempt).where(LoginAttempt.email_hash == email_hash))
    session, access, refresh = new_session(user)
    db.add(session)
    db.commit()
    return token_response(user, access, refresh)


@app.get("/auth/me", response_model=UserResponse)
def me(user: User = Depends(require_user)):
    return UserResponse.model_validate(user)


@app.post("/auth/refresh", response_model=AuthResponse)
def refresh(x_refresh_token: str | None = Header(default=None, alias="X-Refresh-Token"), db: Session = Depends(get_db)):
    token = require_bearer(x_refresh_token)
    claims = decode_token(token, "refresh")
    active = db.scalar(
        select(AuthSession).where(
            AuthSession.id == claims["sid"],
            AuthSession.user_id == claims["sub"],
            AuthSession.expires_at > utc_now(),
        )
    )
    if active is None:
        raise HTTPException(status_code=401, detail="نشست منقضی یا باطل شده است")
    if active.token_hash != sha256(token):
        # Replayed/stale tokens cannot rotate; do not revoke a newer token from
        # a concurrently refreshed browser request (separate Nuxt workers).
        raise HTTPException(status_code=401, detail="Refresh Token قدیمی یا نامعتبر است")
    user = db.get(User, claims["sub"])
    if user is None:
        raise HTTPException(status_code=401, detail="کاربر پیدا نشد")
    access, new_refresh = issue_tokens(user.id, active)
    # Compare-and-swap prevents two refresh calls from both succeeding.
    result = db.execute(
        update(AuthSession)
        .where(AuthSession.id == active.id, AuthSession.token_hash == sha256(token))
        .values(token_hash=sha256(new_refresh))
    )
    if result.rowcount != 1:
        db.rollback()
        raise HTTPException(status_code=409, detail="توکن هم‌زمان تمدید شده؛ مجدداً وارد شوید")
    db.commit()
    return token_response(user, access, new_refresh)


@app.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(x_refresh_token: str | None = Header(default=None, alias="X-Refresh-Token"), db: Session = Depends(get_db)):
    token = require_bearer(x_refresh_token)
    claims = decode_token(token, "refresh")
    db.execute(
        delete(AuthSession).where(
            AuthSession.id == claims["sid"],
            AuthSession.user_id == claims["sub"],
            AuthSession.token_hash == sha256(token),
        )
    )
    db.commit()



# BFF-ready account session lifecycle. Kept additive so previous integrations
# and the existing access/refresh header contract continue unchanged.
@app.get("/auth/sessions")
def list_auth_sessions(user: User = Depends(require_user),
                       authorization: str | None = Header(default=None),
                       db: Session = Depends(get_db)):
    claims = decode_token(require_bearer(authorization), "access")
    rows = db.scalars(
        select(AuthSession).where(AuthSession.user_id == user.id,
                                  AuthSession.expires_at > utc_now())
        .order_by(AuthSession.created_at.desc(), AuthSession.id)
    ).all()
    return {"items": [
        {"id": row.id, "created_at": row.created_at,
         "expires_at": row.expires_at, "current": row.id == claims["sid"]}
        for row in rows
    ]}


@app.delete("/auth/sessions/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def revoke_auth_session(session_id: str, user: User = Depends(require_user),
                        db: Session = Depends(get_db)):
    # A caller cannot revoke, read, or even distinguish another user's session.
    result = db.execute(
        delete(AuthSession).where(AuthSession.id == session_id,
                                  AuthSession.user_id == user.id)
    )
    if result.rowcount != 1:
        db.rollback()
        raise HTTPException(status_code=404, detail="نشست یافت نشد")
    db.commit()


@app.post("/auth/logout-all", status_code=status.HTTP_204_NO_CONTENT)
def logout_all_sessions(user: User = Depends(require_user),
                        db: Session = Depends(get_db)):
    # Invalidates access AND refresh JWTs immediately because all authenticated
    # endpoints verify the backing session exists.
    db.execute(delete(AuthSession).where(AuthSession.user_id == user.id))
    db.commit()


# The existing /auth endpoints remain backwards compatible for the Nuxt frontend.
# New course/CRM routes use the additive /api/v1 namespace.
from app.course_helpers import APIError
from app.course_public import router as public_courses_router
from app.contact_public import router as contact_router
from app.course_admin_catalog import router as admin_catalog_router
from app.course_admin_regs import router as admin_registrations_router
from app.cms_public import router as public_content_router
from app.articles_public import router as public_articles_router
from app.courses_catalog import router as public_courses_catalog_router
from app.course_chatbot import router as course_chatbot_router
from app.course_chat_preview import router as chatbot_preview_router
from app.cms_admin import router as admin_content_router
from app.blog_preview import router as staging_blog_preview_router

app.include_router(public_courses_router)
app.include_router(contact_router)
app.include_router(admin_catalog_router)
app.include_router(admin_registrations_router)
app.include_router(public_content_router)
app.include_router(public_articles_router)
app.include_router(public_courses_catalog_router)
app.include_router(course_chatbot_router)
app.include_router(chatbot_preview_router)
app.include_router(admin_content_router)
app.include_router(staging_blog_preview_router)


@app.exception_handler(APIError)
async def course_api_error(request: Request, exc: APIError):
    return JSONResponse(status_code=exc.status, content={
        "error": {"code": exc.code, "message": exc.message, "fields": exc.fields}
    })


@app.exception_handler(RequestValidationError)
async def course_validation_error(request: Request, exc: RequestValidationError):
    if request.url.path.startswith(("/api/v1/", "/api/v2/")):
        fields = {".".join(str(part) for part in e["loc"]): e["msg"] for e in exc.errors()}
        return JSONResponse(status_code=422, content={
            "error": {"code": "validation_error", "message": "اطلاعات درخواست نامعتبر است",
                      "fields": fields}
        })
    return await request_validation_exception_handler(request, exc)


@app.exception_handler(HTTPException)
async def course_http_error(request: Request, exc: HTTPException):
    if request.url.path.startswith("/api/v1/"):
        return JSONResponse(status_code=exc.status_code, content={
            "error": {"code": "http_error", "message": str(exc.detail), "fields": {}}
        })
    return await http_exception_handler(request, exc)


@app.middleware("http")
async def auth_no_store(request: Request, call_next):
    response = await call_next(request)
    path = request.url.path
    if (path.startswith("/api/v1/chatbot/") or path.startswith("/auth/") or path.startswith("/api/v1/admin/")
            or path == "/api/v1/contact" or path.startswith("/api/v1/registrations") or path.startswith("/api/v1/otp/")):
        # Explicitly override Vercel default cache-control for sensitive payloads.
        response.headers["Cache-Control"] = "private, no-store, max-age=0"
        response.headers["Pragma"] = "no-cache"
        response.headers["Vary"] = "Authorization"
    elif (path == "/api/v1/content" or path.startswith("/api/v1/content/")) and response.status_code == 200:
        response.headers["Cache-Control"] = "public, max-age=30, s-maxage=60, stale-while-revalidate=30"
        response.headers["Vary"] = "Accept-Encoding"
    elif (path == "/api/v1/articles" or path.startswith("/api/v1/articles/")) and response.status_code == 200:
        response.headers["Cache-Control"] = "public, max-age=30, s-maxage=60, stale-while-revalidate=30"
        response.headers["Vary"] = "Accept-Encoding"
    elif (path == "/api/v2/courses" or path.startswith("/api/v2/courses/")) and response.status_code == 200:
        response.headers["Cache-Control"] = "public, max-age=30, s-maxage=60, stale-while-revalidate=30"
        response.headers["Vary"] = "Accept-Encoding"
    return response
