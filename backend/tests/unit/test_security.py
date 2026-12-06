import uuid
from datetime import timedelta

import jwt
import pytest

from app.domain.exceptions import AuthenticationError
from app.infrastructure.security import Argon2PasswordHasher, JwtTokenService

SECRET = "unit-test-secret-with-more-than-thirty-two-chars"


@pytest.fixture(scope="module")
def hasher():
    return Argon2PasswordHasher()


def test_password_hash_uses_argon2id(hasher):
    hashed = hasher.hash("uma-senha-bem-segura")
    assert hashed.startswith("$argon2id$")
    assert "uma-senha-bem-segura" not in hashed


def test_password_verification(hasher):
    hashed = hasher.hash("uma-senha-bem-segura")
    assert hasher.verify("uma-senha-bem-segura", hashed)
    assert not hasher.verify("outra-senha-qualquer", hashed)


def test_hashes_are_salted(hasher):
    assert hasher.hash("mesma-senha-123") != hasher.hash("mesma-senha-123")


def test_malformed_hash_never_verifies(hasher):
    assert not hasher.verify("x", "not-a-hash")


def test_dummy_verification_does_not_raise(hasher):
    hasher.verify_dummy("qualquer")


def test_token_roundtrip_contains_session_claims():
    service = JwtTokenService(SECRET)
    user_id, restaurant_id = uuid.uuid4(), uuid.uuid4()
    issued = service.issue(user_id=user_id, restaurant_id=restaurant_id)
    claims = service.decode(issued.token)
    assert claims.user_id == user_id
    assert claims.restaurant_id == restaurant_id
    assert claims.jti == issued.claims.jti
    assert len(claims.csrf_token) >= 32


def test_session_lasts_thirty_minutes():
    issued = JwtTokenService(SECRET).issue(user_id=uuid.uuid4(), restaurant_id=uuid.uuid4())
    payload = jwt.decode(issued.token, options={"verify_signature": False})
    assert payload["exp"] - payload["iat"] in (1799, 1800)


def test_expired_token_rejected():
    service = JwtTokenService(SECRET, ttl=timedelta(seconds=-1))
    issued = service.issue(user_id=uuid.uuid4(), restaurant_id=uuid.uuid4())
    with pytest.raises(AuthenticationError) as exc:
        service.decode(issued.token)
    assert exc.value.code == "session_expired"


def test_token_signed_with_other_secret_rejected():
    issued = JwtTokenService("another-secret-with-more-than-thirty-two-chars").issue(
        user_id=uuid.uuid4(), restaurant_id=uuid.uuid4()
    )
    with pytest.raises(AuthenticationError):
        JwtTokenService(SECRET).decode(issued.token)


def test_unsigned_token_rejected():
    token = jwt.encode({"sub": str(uuid.uuid4())}, key=None, algorithm="none")
    with pytest.raises(AuthenticationError):
        JwtTokenService(SECRET).decode(token)


def test_each_session_has_unique_jti_and_csrf():
    service = JwtTokenService(SECRET)
    a = service.issue(user_id=uuid.uuid4(), restaurant_id=uuid.uuid4())
    b = service.issue(user_id=uuid.uuid4(), restaurant_id=uuid.uuid4())
    assert a.claims.jti != b.claims.jti
    assert a.claims.csrf_token != b.claims.csrf_token
