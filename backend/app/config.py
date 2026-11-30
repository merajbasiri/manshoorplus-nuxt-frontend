import secrets
from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    environment: Literal["development", "test", "production"] = "development"
    database_url: str = "sqlite:///./manshoorplus-auth.db"
    # Required for production. In dev, a missing key is generated per process,
    # so logins stop surviving restarts until a persistent value is configured.
    jwt_secret_key: str | None = None
    jwt_issuer: str = "manshoorplus-auth"
    jwt_audience: str = "manshoorplus-nuxt"
    session_lifetime_days: int = Field(default=7, ge=1, le=30)

    @field_validator("database_url", mode="before")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        if not isinstance(value, str):
            return value
        value = value.strip()
        if value.startswith("postgres://"):
            return "postgresql+psycopg://" + value.removeprefix("postgres://")
        if value.startswith("postgresql://"):
            return "postgresql+psycopg://" + value.removeprefix("postgresql://")
        return value

    @model_validator(mode="after")
    def validate_security(self):
        if self.environment == "production":
            if not self.jwt_secret_key or len(self.jwt_secret_key) < 32:
                raise ValueError("Production requires a persistent JWT_SECRET_KEY of at least 32 characters")
            if not self.database_url.startswith("postgresql+"):
                raise ValueError("Production requires a PostgreSQL DATABASE_URL")
        elif not self.jwt_secret_key:
            self.jwt_secret_key = secrets.token_urlsafe(48)
        if len(self.jwt_secret_key or "") < 32:
            raise ValueError("JWT_SECRET_KEY must contain at least 32 characters")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
