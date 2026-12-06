"""Password hashing (Argon2id) and session tokens (JWT)."""

import secrets
import uuid
from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher

from app.application.ports import IssuedSession, SessionClaims
from app.domain.auth import SESSION_DURATION
from app.domain.exceptions import AuthenticationError


class Argon2PasswordHasher:
    """Argon2id via pwdlib with its recommended parameters."""

    def __init__(self) -> None:
        self._hasher = PasswordHash((Argon2Hasher(),))
        self._dummy_hash = self._hasher.hash(secrets.token_urlsafe(16))

    def hash(self, password: str) -> str:
        return self._hasher.hash(password)

    def verify(self, password: str, password_hash: str) -> bool:
        try:
            return self._hasher.verify(password, password_hash)
        except Exception:  # malformed hash must never authenticate
            return False

    def verify_dummy(self, password: str) -> None:
        self._hasher.verify(password, self._dummy_hash)


class JwtTokenService:
    ALGORITHM = "HS256"
    AUDIENCE = "interactive-digital-menu-admin"

    def __init__(self, secret: str, *, ttl: timedelta = SESSION_DURATION):
        self._secret = secret
        self._ttl = ttl

    def issue(self, *, user_id: uuid.UUID, restaurant_id: uuid.UUID) -> IssuedSession:
        now = datetime.now(UTC)
        claims = SessionClaims(
            user_id=user_id,
            restaurant_id=restaurant_id,
            jti=uuid.uuid4(),
            csrf_token=secrets.token_urlsafe(32),
            expires_at=(now + self._ttl).replace(microsecond=0),
        )
        payload = {
            "sub": str(user_id),
            "rid": str(restaurant_id),
            "jti": str(claims.jti),
            "csrf": claims.csrf_token,
            "aud": self.AUDIENCE,
            "iat": int(now.timestamp()),
            "exp": int(claims.expires_at.timestamp()),
        }
        token = jwt.encode(payload, self._secret, algorithm=self.ALGORITHM)
        return IssuedSession(token=token, claims=claims)

    def decode(self, token: str) -> SessionClaims:
        try:
            payload = jwt.decode(
                token,
                self._secret,
                algorithms=[self.ALGORITHM],
                audience=self.AUDIENCE,
                options={"require": ["sub", "rid", "jti", "csrf", "exp", "iat", "aud"]},
            )
            return SessionClaims(
                user_id=uuid.UUID(payload["sub"]),
                restaurant_id=uuid.UUID(payload["rid"]),
                jti=uuid.UUID(payload["jti"]),
                csrf_token=str(payload["csrf"]),
                expires_at=datetime.fromtimestamp(payload["exp"], UTC),
            )
        except jwt.ExpiredSignatureError:
            raise AuthenticationError(
                "Sua sessão expirou. Entre novamente.", code="session_expired"
            ) from None
        except (jwt.InvalidTokenError, ValueError, KeyError):
            raise AuthenticationError("Sessão inválida. Entre novamente.") from None
