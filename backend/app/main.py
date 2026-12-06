"""Application factory."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.domain.media import MAX_UPLOAD_BYTES, MB
from app.infrastructure.config import Settings, get_settings
from app.infrastructure.storage import S3MediaStorage
from app.presentation.api.v1.router import api_router
from app.presentation.errors import register_error_handlers
from app.presentation.middleware import (
    BodySizeLimitMiddleware,
    OriginCheckMiddleware,
    SecurityHeadersMiddleware,
)


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    logging.basicConfig(level=settings.log_level, format="%(asctime)s %(levelname)s %(name)s %(message)s")

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        if settings.s3_auto_create_bucket:
            try:
                S3MediaStorage(settings).ensure_bucket()
            except Exception:  # storage may start after the API in development
                logging.getLogger(__name__).warning("Could not create or configure the media bucket")
        yield

    app = FastAPI(
        title="Cardápio Digital Interativo — API",
        version="0.1.0",
        description="API REST da plataforma multiestabelecimento de cardápios digitais audiovisuais.",
        docs_url="/api/docs" if settings.docs_enabled else None,
        redoc_url=None,
        openapi_url="/api/openapi.json" if settings.docs_enabled else None,
        lifespan=lifespan,
    )
    register_error_handlers(app)
    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(OriginCheckMiddleware, allowed_origins=settings.allowed_origins)
    app.add_middleware(
        BodySizeLimitMiddleware,
        default_limit=1 * MB,
        upload_limit=MAX_UPLOAD_BYTES + 1 * MB,  # multipart overhead
        upload_paths=("/api/v1/media",),
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Content-Type", "X-CSRF-Token"],
    )
    app.include_router(api_router)
    return app


app = create_app()
