"""HTTP middleware: origin verification and security headers."""

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.types import ASGIApp

from .dependencies import SAFE_METHODS
from .errors import error_body


class OriginCheckMiddleware(BaseHTTPMiddleware):
    """Rejects state-changing requests whose Origin header is not an allowed origin.

    Complements the CSRF token (defense in depth) and also covers login and registration.
    Requests without an Origin header (non-browser clients) rely on the CSRF token.
    """

    def __init__(self, app: ASGIApp, allowed_origins: list[str]):
        super().__init__(app)
        self.allowed = {o.rstrip("/") for o in allowed_origins}

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        origin = request.headers.get("origin")
        if request.method not in SAFE_METHODS and origin and origin.rstrip("/") not in self.allowed:
            return JSONResponse(
                error_body("origin_not_allowed", "Origem da requisição não permitida."), status_code=403
            )
        return await call_next(request)


class BodySizeLimitMiddleware(BaseHTTPMiddleware):
    """Rejects oversized bodies before they are parsed (uploads have a larger, explicit limit)."""

    def __init__(self, app: ASGIApp, *, default_limit: int, upload_limit: int, upload_paths: tuple[str, ...]):
        super().__init__(app)
        self.default_limit = default_limit
        self.upload_limit = upload_limit
        self.upload_paths = upload_paths

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        if request.method in SAFE_METHODS:
            return await call_next(request)
        limit = self.upload_limit if request.url.path in self.upload_paths else self.default_limit
        length = request.headers.get("content-length")
        if length is None:
            if request.headers.get("transfer-encoding", "").lower() == "chunked":
                return JSONResponse(
                    error_body("length_required", "Envie o tamanho da requisição (Content-Length)."),
                    status_code=411,
                )
        elif not length.isdigit() or int(length) > limit:
            return JSONResponse(
                error_body("payload_too_large", "Arquivo ou requisição muito grande."), status_code=413
            )
        return await call_next(request)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        path = request.url.path
        if path.startswith("/api/") and not path.startswith(("/api/docs", "/api/openapi.json")):
            response.headers.setdefault(
                "Content-Security-Policy", "default-src 'none'; frame-ancestors 'none'"
            )
            # Administrative data must not be cached; public menu routes set their own policy.
            if not path.startswith("/api/v1/public/"):
                response.headers.setdefault("Cache-Control", "no-store")
        return response
