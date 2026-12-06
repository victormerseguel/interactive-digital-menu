"""Session and CSRF cookies."""

from datetime import UTC, datetime

from fastapi import Response

from app.application.ports import IssuedSession
from app.infrastructure.config import Settings


def set_session_cookies(response: Response, session: IssuedSession, settings: Settings) -> None:
    max_age = max(0, int((session.claims.expires_at - datetime.now(UTC)).total_seconds()))
    response.set_cookie(
        settings.session_cookie_name,
        session.token,
        max_age=max_age,
        httponly=True,
        secure=settings.secure_cookies,
        samesite="lax",
        path="/",
    )
    # Readable by JavaScript so the frontend can echo it in the X-CSRF-Token header.
    response.set_cookie(
        settings.csrf_cookie_name,
        session.claims.csrf_token,
        max_age=max_age,
        httponly=False,
        secure=settings.secure_cookies,
        samesite="lax",
        path="/",
    )


def clear_session_cookies(response: Response, settings: Settings) -> None:
    for name in (settings.session_cookie_name, settings.csrf_cookie_name):
        response.delete_cookie(name, path="/", secure=settings.secure_cookies, samesite="lax")
