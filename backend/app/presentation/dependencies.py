"""FastAPI dependencies: composition root for use-case collaborators and authentication."""

import ipaddress
import secrets
from collections.abc import Iterator
from functools import lru_cache
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.application import auth as auth_use_cases
from app.application.context import AuthContext
from app.application.ports import ImageProcessor, MediaStorage, PasswordHasher, TokenService, UnitOfWork
from app.domain.exceptions import PermissionDeniedError
from app.infrastructure.config import Settings, get_settings
from app.infrastructure.database import build_engine, build_session_factory
from app.infrastructure.images import PillowImageProcessor
from app.infrastructure.security import Argon2PasswordHasher, JwtTokenService
from app.infrastructure.storage import S3MediaStorage
from app.infrastructure.uow import SqlAlchemyUnitOfWork

SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})
CSRF_HEADER = "X-CSRF-Token"


@lru_cache
def get_engine() -> Engine:
    return build_engine(get_settings().database_url)


@lru_cache
def get_session_factory() -> sessionmaker[Session]:
    return build_session_factory(get_engine())


@lru_cache
def get_password_hasher() -> PasswordHasher:
    return Argon2PasswordHasher()


@lru_cache
def get_token_service() -> TokenService:
    return JwtTokenService(get_settings().jwt_secret.get_secret_value())


@lru_cache
def get_storage() -> MediaStorage:
    return S3MediaStorage(get_settings())


@lru_cache
def get_image_processor() -> ImageProcessor:
    return PillowImageProcessor()


def get_uow() -> Iterator[UnitOfWork]:
    yield SqlAlchemyUnitOfWork(get_session_factory())


SettingsDep = Annotated[Settings, Depends(get_settings)]
UowDep = Annotated[UnitOfWork, Depends(get_uow)]
HasherDep = Annotated[PasswordHasher, Depends(get_password_hasher)]
TokensDep = Annotated[TokenService, Depends(get_token_service)]
StorageDep = Annotated[MediaStorage, Depends(get_storage)]
ImagesDep = Annotated[ImageProcessor, Depends(get_image_processor)]


def client_ip(request: Request, settings: Settings) -> str:
    """Client address, honoring X-Forwarded-For only for the configured number of trusted proxies."""
    candidate = request.client.host if request.client else ""
    if settings.trusted_proxy_count > 0:
        forwarded = [p.strip() for p in request.headers.get("x-forwarded-for", "").split(",") if p.strip()]
        if len(forwarded) >= settings.trusted_proxy_count:
            candidate = forwarded[-settings.trusted_proxy_count]
    try:
        return str(ipaddress.ip_address(candidate))
    except ValueError:
        return "unknown"


def get_auth_context(request: Request, settings: SettingsDep, uow: UowDep, tokens: TokensDep) -> AuthContext:
    """Authenticates the session cookie and enforces CSRF protection on unsafe methods."""
    context = auth_use_cases.authenticate(uow, tokens, request.cookies.get(settings.session_cookie_name))
    if request.method not in SAFE_METHODS:
        header = request.headers.get(CSRF_HEADER, "")
        if not header or not secrets.compare_digest(header, context.csrf_token):
            raise PermissionDeniedError(
                "Falha na verificação de segurança da requisição. Recarregue a página.", code="csrf_failed"
            )
    return context


AuthDep = Annotated[AuthContext, Depends(get_auth_context)]
