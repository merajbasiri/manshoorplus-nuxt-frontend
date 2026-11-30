"""Request validation for the /api/v1 contract."""
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator

from app.cms_schemas import validate_safe_url, validate_text

Mode = Literal["online", "in_person"]
Level = Literal["beginner", "intermediate", "advanced"]
LeadStatus = Literal["new", "contacted", "interested", "paid", "no_answer", "not_interested", "cancelled"]
CallResult = Literal["answered", "no_answer", "busy", "wrong_number"]


class CourseInput(BaseModel):
    slug: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$", min_length=2, max_length=140)
    title: str = Field(min_length=2, max_length=200)
    summary: str = Field(default="", max_length=600)
    description: str = Field(default="", max_length=25000)
    level: Level
    image_url: str | None = Field(default=None, max_length=2048)
    category: str | None = Field(default=None, min_length=2, max_length=100)
    duration_hours: int | None = Field(default=None, gt=0, le=3000)
    syllabus: list[str] = Field(default_factory=list, max_length=100)
    prerequisites: list[str] = Field(default_factory=list, max_length=100)
    instructors: list[str] = Field(default_factory=list, max_length=50)
    is_active: bool = True

    @field_validator("image_url")
    @classmethod
    def safe_course_image(cls, value: str | None) -> str | None:
        return validate_safe_url(value)

    @field_validator("category")
    @classmethod
    def normalize_course_category(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = " ".join(value.split())
        if len(value) < 2:
            raise ValueError("دسته‌بندی باید حداقل دو کاراکتر باشد")
        return validate_text(value)


class SessionInput(BaseModel):
    mode: Mode
    city: str | None = Field(default=None, max_length=100)
    venue: str | None = Field(default=None, max_length=200)
    start_date: date
    schedule: str = Field(min_length=2, max_length=250)
    price: int = Field(ge=0, le=10_000_000_000)
    capacity: int = Field(ge=1, le=100_000)
    registration_open: bool = True
    is_active: bool = True

    @model_validator(mode="after")
    def validate_location(self):
        if self.mode == "in_person" and not self.city:
            raise ValueError("شهر برای دوره حضوری ضروری است")
        return self


class SessionStatus(BaseModel):
    registration_open: bool | None = None
    is_active: bool | None = None

    @model_validator(mode="after")
    def nonempty(self):
        if self.registration_open is None and self.is_active is None:
            raise ValueError("حداقل یک وضعیت باید فرستاده شود")
        return self


class CourseStatus(BaseModel):
    is_active: bool


class UTM(BaseModel):
    source: str | None = Field(default=None, max_length=120)
    medium: str | None = Field(default=None, max_length=120)
    campaign: str | None = Field(default=None, max_length=120)


class RegistrationInput(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    phone: str
    course_id: str = Field(min_length=36, max_length=36)
    session_id: str | None = None
    preferred_mode: Mode
    city: str | None = Field(default=None, max_length=100)
    message: str | None = Field(default=None, max_length=1500)
    consent: bool
    verification_token: str | None = None
    utm: UTM | None = None

    @field_validator("full_name")
    @classmethod
    def normalize_name(cls, v: str) -> str:
        cleaned = " ".join(v.strip().split())
        if len(cleaned) < 2:
            raise ValueError("نام باید حداقل دو کاراکتر باشد")
        return cleaned

    @field_validator("phone")
    @classmethod
    def normalize_phone(cls, v: str) -> str:
        # Normalize Persian/Arabic digits and common separators without changing the 09 contract.
        tr = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
        v = v.translate(tr).replace(" ", "").replace("-", "")
        if len(v) != 11 or not v.startswith("09") or not v.isascii() or not v.isdecimal():
            raise ValueError("شماره موبایل باید به صورت 09xxxxxxxxx باشد")
        return v


class RegistrationPatch(BaseModel):
    status: LeadStatus | None = None
    assigned_to: str | None = None
    session_id: str | None = None
    next_follow_up_at: datetime | None = None


class NoteInput(BaseModel):
    note: str = Field(min_length=2, max_length=2000)
    call_result: CallResult | None = None
    next_follow_up_at: datetime | None = None


class ConvertInput(BaseModel):
    session_id: str | None = None
    amount: int = Field(ge=0, le=10_000_000_000)
    payment_method: str = Field(min_length=2, max_length=40)


class StaffCreate(BaseModel):
    email: EmailStr
    role: Literal["support", "admin"] = "support"


class StaffPatch(BaseModel):
    role: Literal["support", "admin"] | None = None
    is_active: bool | None = None


class Pagination(BaseModel):
    total: int
    page: int
    page_size: int
    items: list
