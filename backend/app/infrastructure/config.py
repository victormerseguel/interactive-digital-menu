"""Application settings loaded from environment variables."""

from functools import lru_cache
from typing import Annotated, Literal

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

INSECURE_DEFAULT_SECRET = "change-me-development-only-secret-key-0000"  # noqa: S105


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: Literal["development", "test", "production"] = "development"
    log_level: str = "INFO"

    database_url: str = "postgresql+psycopg://menu:menu@localhost:5433/menu"

    jwt_secret: SecretStr = SecretStr(INSECURE_DEFAULT_SECRET)
    session_cookie_name: str = "idm_session"
    csrf_cookie_name: str = "idm_csrf"
    cookie_secure: bool | None = None  # defaults to True in production

    # Origins allowed to send state-changing requests (frontend origin) and CORS origins.
    allowed_origins: Annotated[list[str], NoDecode] = Field(default_factory=lambda: ["http://localhost:3000"])
    trusted_proxy_count: int = Field(default=0, ge=0, le=5)

    s3_endpoint_url: str | None = "http://localhost:9000"
    s3_region: str = "us-east-1"
    s3_bucket: str = "menu-media"
    s3_access_key_id: SecretStr = SecretStr("")
    s3_secret_access_key: SecretStr = SecretStr("")
    s3_auto_create_bucket: bool = False
    media_public_base_url: str = "http://localhost:9000/menu-media"

    expose_api_docs: bool | None = None  # defaults to False in production

    @field_validator("allowed_origins", mode="before")
    @classmethod
    def _split_origins(cls, value: object) -> object:
        if isinstance(value, str):
            return [item.strip().rstrip("/") for item in value.split(",") if item.strip()]
        return value

    @model_validator(mode="after")
    def _production_safety(self) -> "Settings":
        if self.is_production:
            secret = self.jwt_secret.get_secret_value()
            if secret == INSECURE_DEFAULT_SECRET or len(secret) < 32:
                raise ValueError(
                    "JWT_SECRET must be set to a random value of at least 32 characters in production"
                )
            if self.cookie_secure is False:
                raise ValueError("COOKIE_SECURE cannot be disabled in production")
            if self.s3_auto_create_bucket:
                raise ValueError("S3_AUTO_CREATE_BUCKET must be disabled in production")
        return self

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @property
    def secure_cookies(self) -> bool:
        return self.is_production if self.cookie_secure is None else self.cookie_secure

    @property
    def docs_enabled(self) -> bool:
        return (not self.is_production) if self.expose_api_docs is None else self.expose_api_docs


@lru_cache
def get_settings() -> Settings:
    return Settings()
