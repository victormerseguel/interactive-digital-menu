"""Centralized error handling with a consistent JSON error format.

Responses never include stack traces; unexpected errors are logged server-side only.
"""

import logging
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.domain.exceptions import (
    AuthenticationError,
    BusinessRuleError,
    ConflictError,
    DomainError,
    DomainValidationError,
    NotFoundError,
    PayloadTooLargeError,
    PermissionDeniedError,
    ServiceUnavailableError,
    TooManyAttemptsError,
)

logger = logging.getLogger("app.errors")

_STATUS: list[tuple[type[DomainError], int]] = [
    (DomainValidationError, status.HTTP_422_UNPROCESSABLE_CONTENT),
    (NotFoundError, status.HTTP_404_NOT_FOUND),
    (ConflictError, status.HTTP_409_CONFLICT),
    (BusinessRuleError, status.HTTP_409_CONFLICT),
    (AuthenticationError, status.HTTP_401_UNAUTHORIZED),
    (PermissionDeniedError, status.HTTP_403_FORBIDDEN),
    (TooManyAttemptsError, status.HTTP_429_TOO_MANY_REQUESTS),
    (PayloadTooLargeError, status.HTTP_413_CONTENT_TOO_LARGE),
    (ServiceUnavailableError, status.HTTP_503_SERVICE_UNAVAILABLE),
]

# Portuguese messages for the most common Pydantic error types.
_VALIDATION_MESSAGES = {
    "missing": "Campo obrigatório.",
    "string_too_short": "Texto muito curto.",
    "string_too_long": "Texto muito longo.",
    "string_type": "Informe um texto.",
    "uuid_parsing": "Identificador inválido.",
    "uuid_type": "Identificador inválido.",
    "bool_parsing": "Informe verdadeiro ou falso.",
    "bool_type": "Informe verdadeiro ou falso.",
    "int_parsing": "Informe um número inteiro.",
    "decimal_parsing": "Informe um número válido.",
    "decimal_max_places": "Use no máximo duas casas decimais.",
    "greater_than_equal": "Valor abaixo do mínimo permitido.",
    "less_than_equal": "Valor acima do máximo permitido.",
    "enum": "Valor não permitido.",
    "literal_error": "Valor não permitido.",
    "value_error": "Valor inválido.",
    "json_invalid": "JSON inválido.",
    "extra_forbidden": "Campo não permitido.",
    "too_short": "Lista muito curta.",
    "too_long": "Lista muito longa.",
}


def error_body(code: str, message: str, details: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    return {"error": {"code": code, "message": message, "details": details or []}}


def _field_name(loc: tuple[Any, ...]) -> str:
    parts = [str(p) for p in loc if p not in ("body", "query", "path", "header", "cookie")]
    return ".".join(parts) or "request"


def _validation_message(err: dict[str, Any]) -> str:
    if err.get("type") == "value_error":
        # Custom validators raise ValueError with a Portuguese message from the domain.
        ctx_error = err.get("ctx", {}).get("error")
        if ctx_error is not None:
            return str(ctx_error)
    return _VALIDATION_MESSAGES.get(err.get("type", ""), "Valor inválido.")


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(DomainError)
    async def _domain_error(_: Request, exc: DomainError) -> JSONResponse:
        status_code = next(
            (code for cls, code in _STATUS if isinstance(exc, cls)), status.HTTP_400_BAD_REQUEST
        )
        details = [{"field": e.field, "message": e.message} for e in exc.errors]
        headers = None
        if isinstance(exc, TooManyAttemptsError):
            headers = {"Retry-After": str(exc.retry_after_seconds)}
        return JSONResponse(
            error_body(exc.code, exc.message, details), status_code=status_code, headers=headers
        )

    @app.exception_handler(RequestValidationError)
    async def _request_validation(_: Request, exc: RequestValidationError) -> JSONResponse:
        details = [
            {"field": _field_name(tuple(e["loc"])), "message": _validation_message(e)} for e in exc.errors()
        ]
        return JSONResponse(
            error_body("validation_error", "Verifique os dados informados.", details),
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        )

    @app.exception_handler(StarletteHTTPException)
    async def _http_error(_: Request, exc: StarletteHTTPException) -> JSONResponse:
        messages = {
            404: "Recurso não encontrado.",
            405: "Método não permitido.",
            413: "Arquivo ou requisição muito grande.",
        }
        message = exc.detail if isinstance(exc.detail, str) and exc.status_code not in messages else None
        return JSONResponse(
            error_body(
                f"http_{exc.status_code}", message or messages.get(exc.status_code, "Erro na requisição.")
            ),
            status_code=exc.status_code,
            headers=getattr(exc, "headers", None),
        )

    @app.exception_handler(Exception)
    async def _unexpected(request: Request, exc: Exception) -> JSONResponse:
        logger.exception("Unhandled error on %s %s", request.method, request.url.path)
        return JSONResponse(
            error_body("internal_error", "Ocorreu um erro inesperado. Tente novamente."),
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )
