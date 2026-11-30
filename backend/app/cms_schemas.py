"""Typed validation for the public and admin CMS API."""
import json
import math
import re
from datetime import datetime, timezone
from typing import Any, Literal
from urllib.parse import unquote, urlsplit

from pydantic import BaseModel, Field, field_validator, model_validator

ContentType = Literal["about", "banner", "faq", "article", "instructor"]
ContentStatus = Literal["draft", "published", "archived"]
_LOCALE = re.compile(r"^[a-z]{2,3}(?:-[A-Z]{2})?$")
_RAW_HTML = re.compile(r"<\s*/?\s*[a-zA-Z][^>]*>")


def validate_safe_url(value: str | None) -> str | None:
    if value is None or value == "":
        return value
    if len(value) > 2048 or "\\" in value:
        raise ValueError("آدرس تصویر یا لینک معتبر نیست")
    if value.startswith("/"):
        if value.startswith("//"):
            raise ValueError("آدرس نسبی نباید به دامنه دیگری اشاره کند")
        parts = [unquote(part) for part in urlsplit(value).path.split("/")]
        if any(part in (".", "..") for part in parts):
            raise ValueError("مسیر تصویر معتبر نیست")
        return value
    try:
        parsed = urlsplit(value)
        _ = parsed.port
    except ValueError as exc:
        raise ValueError("آدرس HTTPS معتبر نیست") from exc
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("فقط آدرس HTTPS یا مسیر نسبی امن مجاز است")
    path_parts = [unquote(part) for part in parsed.path.split("/")]
    if any(part in (".", "..") for part in path_parts):
        raise ValueError("مسیر تصویر معتبر نیست")
    return value


def _validate_data(value: Any, depth: int = 0, key: str = "") -> None:
    if depth > 5:
        raise ValueError("ساختار داده حداکثر پنج سطح می‌تواند داشته باشد")
    if isinstance(value, dict):
        if len(value) > 100:
            raise ValueError("هر بخش داده حداکثر ۱۰۰ کلید می‌تواند داشته باشد")
        for name, item in value.items():
            if not isinstance(name, str) or not name or len(name) > 80:
                raise ValueError("نام کلید داده معتبر نیست")
            if name.lower() in {"password", "access_token", "refresh_token", "secret", "api_key"}:
                raise ValueError("ذخیره اطلاعات محرمانه در محتوای سایت مجاز نیست")
            if name.lower() in {"url", "href"} or name.lower().endswith("_url"):
                if item is not None and not isinstance(item, str):
                    raise ValueError("مقدار لینک باید متن باشد")
                if isinstance(item, str):
                    validate_safe_url(item)
            _validate_data(item, depth + 1, name)
    elif isinstance(value, list):
        if len(value) > 100:
            raise ValueError("هر فهرست داده حداکثر ۱۰۰ عضو می‌تواند داشته باشد")
        for item in value:
            _validate_data(item, depth + 1, key)
    elif isinstance(value, str):
        if len(value) > 4000:
            raise ValueError("طول مقدار متنی داده بیش از حد مجاز است")
        if (key.lower() in {"url", "href"} or key.lower().endswith("_url")
                or value.lower().startswith(("javascript:", "data:", "http://", "//"))):
            validate_safe_url(value)
        validate_text(value)
    elif isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("عدد داده معتبر نیست")
    elif value is not None and not isinstance(value, (bool, int)):
        raise ValueError("نوع داده پشتیبانی نمی‌شود")


def validate_text(value: str) -> str:
    if _RAW_HTML.search(value):
        raise ValueError("HTML خام مجاز نیست؛ متن یا Markdown بدون HTML ارسال کنید")
    return value


class CMSContentCreate(BaseModel):
    content_type: ContentType
    locale: str = Field(default="fa", min_length=2, max_length=10)
    slug: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", min_length=2, max_length=160)
    title: str = Field(min_length=2, max_length=240)
    summary: str = Field(default="", max_length=1000)
    body: str = Field(default="", max_length=50000)
    image_url: str | None = Field(default=None, max_length=2048)
    image_alt: str | None = Field(default=None, max_length=300)
    data: dict[str, Any] = Field(default_factory=dict)
    seo_title: str | None = Field(default=None, max_length=70)
    seo_description: str | None = Field(default=None, max_length=170)
    status: ContentStatus = "draft"
    sort_order: int = Field(default=0, ge=0, le=1_000_000)
    is_featured: bool = False
    published_at: datetime | None = None

    @field_validator("locale")
    @classmethod
    def validate_locale(cls, value: str) -> str:
        if not _LOCALE.fullmatch(value):
            raise ValueError("زبان باید مانند fa، en یا fa-IR باشد")
        return value

    @field_validator("title", "summary", "body", "image_alt", "seo_title", "seo_description")
    @classmethod
    def plain_text_only(cls, value):
        if value is not None:
            validate_text(value)
        return value

    @field_validator("image_url")
    @classmethod
    def safe_image(cls, value):
        return validate_safe_url(value)

    @field_validator("data")
    @classmethod
    def safe_json_data(cls, value):
        _validate_data(value)
        try:
            encoded = json.dumps(value, ensure_ascii=False, allow_nan=False).encode("utf-8")
        except (TypeError, ValueError) as exc:
            raise ValueError("ساختار داده باید JSON معتبر باشد") from exc
        if len(encoded) > 12000:
            raise ValueError("حجم داده تکمیلی بیش از ۱۲ کیلوبایت است")
        return value

    @field_validator("published_at")
    @classmethod
    def utc_datetime(cls, value):
        if value is not None and value.tzinfo is not None:
            return value.astimezone(timezone.utc).replace(tzinfo=None)
        return value

    @model_validator(mode="after")
    def publication_date_matches_status(self):
        if self.status != "published" and self.published_at is not None:
            raise ValueError("تاریخ انتشار فقط برای محتوای منتشرشده مجاز است")
        return self


class CMSContentUpdate(BaseModel):
    locale: str | None = Field(default=None, min_length=2, max_length=10)
    slug: str | None = Field(default=None, pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", min_length=2, max_length=160)
    title: str | None = Field(default=None, min_length=2, max_length=240)
    summary: str | None = Field(default=None, max_length=1000)
    body: str | None = Field(default=None, max_length=50000)
    image_url: str | None = Field(default=None, max_length=2048)
    image_alt: str | None = Field(default=None, max_length=300)
    data: dict[str, Any] | None = None
    seo_title: str | None = Field(default=None, max_length=70)
    seo_description: str | None = Field(default=None, max_length=170)
    status: ContentStatus | None = None
    sort_order: int | None = Field(default=None, ge=0, le=1_000_000)
    is_featured: bool | None = None
    published_at: datetime | None = None

    @field_validator("locale")
    @classmethod
    def validate_locale(cls, value):
        if value is not None and not _LOCALE.fullmatch(value):
            raise ValueError("زبان باید مانند fa، en یا fa-IR باشد")
        return value

    @field_validator("title", "summary", "body", "image_alt", "seo_title", "seo_description")
    @classmethod
    def plain_text_only(cls, value):
        if value is not None:
            validate_text(value)
        return value

    @field_validator("image_url")
    @classmethod
    def safe_image(cls, value):
        return validate_safe_url(value)

    @field_validator("data")
    @classmethod
    def safe_json_data(cls, value):
        if value is None:
            return value
        _validate_data(value)
        try:
            encoded = json.dumps(value, ensure_ascii=False, allow_nan=False).encode("utf-8")
        except (TypeError, ValueError) as exc:
            raise ValueError("ساختار داده باید JSON معتبر باشد") from exc
        if len(encoded) > 12000:
            raise ValueError("حجم داده تکمیلی بیش از ۱۲ کیلوبایت است")
        return value

    @field_validator("published_at")
    @classmethod
    def utc_datetime(cls, value):
        if value is not None and value.tzinfo is not None:
            return value.astimezone(timezone.utc).replace(tzinfo=None)
        return value

    @model_validator(mode="after")
    def nonempty_patch(self):
        if not self.model_fields_set:
            raise ValueError("حداقل یک فیلد برای ویرایش ارسال کنید")
        nullable_fields = {"image_url", "image_alt", "seo_title", "seo_description"}
        if any(
            getattr(self, field) is None and field not in nullable_fields
            for field in self.model_fields_set
        ):
            raise ValueError("فیلدهای الزامی نمی‌توانند null باشند")
        return self
