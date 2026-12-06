"""Authentication use cases: registration, login, session validation and logout."""

from dataclasses import dataclass
from datetime import datetime

from app.domain.auth import (
    LOCKOUT_DURATION,
    MAX_FAILED_ATTEMPTS_PER_ACCOUNT,
    MAX_FAILED_ATTEMPTS_PER_IP,
    Role,
    User,
    lockout_remaining,
    normalize_email,
    validate_password,
)
from app.domain.common import utc_now
from app.domain.exceptions import (
    AuthenticationError,
    ConflictError,
    DomainValidationError,
    TooManyAttemptsError,
)
from app.domain.restaurants import Restaurant

from .context import AuthContext
from .ports import IssuedSession, PasswordHasher, TokenService, UnitOfWork

INVALID_CREDENTIALS = "Email ou senha inválidos."
LOCKED_MESSAGE = "Muitas tentativas de acesso. Aguarde alguns minutos e tente novamente."
_ATTEMPT_RETENTION = LOCKOUT_DURATION * 4


@dataclass(frozen=True, slots=True)
class RegistrationCommand:
    restaurant_name: str
    slug: str
    owner_name: str
    email: str
    password: str
    currency: str = "EUR"


@dataclass(frozen=True, slots=True)
class SessionResult:
    user: User
    restaurant: Restaurant
    session: IssuedSession


def register_restaurant(
    uow: UnitOfWork, hasher: PasswordHasher, tokens: TokenService, command: RegistrationCommand
) -> SessionResult:
    """RF01: creates a restaurant and its owner in a single transaction."""
    restaurant = Restaurant.create(name=command.restaurant_name, slug=command.slug, currency=command.currency)
    email = normalize_email(command.email)
    validate_password(command.password, email=email)
    owner = User.create(
        restaurant_id=restaurant.id,
        name=command.owner_name,
        email=email,
        password_hash=hasher.hash(command.password),
        role=Role.OWNER,
    )
    with uow:
        if uow.restaurants.slug_exists(restaurant.slug):
            raise ConflictError("Este endereço já está em uso. Escolha outro.", code="slug_taken")
        if uow.users.email_exists(owner.email):
            raise ConflictError(
                "Não foi possível concluir o cadastro com este email. Use outro email ou entre na sua conta.",
                code="email_unavailable",
            )
        uow.restaurants.add(restaurant)
        uow.users.add(owner)
        uow.commit()
    return SessionResult(owner, restaurant, tokens.issue(user_id=owner.id, restaurant_id=restaurant.id))


def login(
    uow: UnitOfWork,
    hasher: PasswordHasher,
    tokens: TokenService,
    *,
    email: str,
    password: str,
    ip_address: str,
    now: datetime | None = None,
) -> SessionResult:
    """RF02 / RNF01: verifies credentials with lockouts per account + origin, per account and per origin."""
    now = now or utc_now()
    try:
        normalized = normalize_email(email)
    except DomainValidationError:
        hasher.verify_dummy(password)
        raise AuthenticationError(INVALID_CREDENTIALS, code="invalid_credentials") from None

    with uow:
        window_start = now - LOCKOUT_DURATION * 2
        locks = [
            lockout_remaining(
                uow.login_attempts.account_failures(
                    email=normalized, ip_address=ip_address, since=window_start
                ),
                now,
            ),
            lockout_remaining(
                uow.login_attempts.account_wide_failures(email=normalized, since=window_start),
                now,
                threshold=MAX_FAILED_ATTEMPTS_PER_ACCOUNT,
            ),
            lockout_remaining(
                uow.login_attempts.ip_failures(ip_address=ip_address, since=window_start),
                now,
                threshold=MAX_FAILED_ATTEMPTS_PER_IP,
            ),
        ]
        remaining = max((lock for lock in locks if lock), default=None)
        if remaining:
            raise TooManyAttemptsError(LOCKED_MESSAGE, retry_after_seconds=int(remaining.total_seconds()) + 1)

        user = uow.users.get_by_email(normalized)
        valid = False
        if user is None:
            hasher.verify_dummy(password)
        else:
            valid = hasher.verify(password, user.password_hash) and user.is_active

        uow.login_attempts.record(email=normalized, ip_address=ip_address, succeeded=valid, at=now)
        uow.login_attempts.purge_before(now - _ATTEMPT_RETENTION)
        uow.commit()

        if not valid or user is None:
            raise AuthenticationError(INVALID_CREDENTIALS, code="invalid_credentials")
        restaurant = uow.restaurants.get(user.restaurant_id)
        if restaurant is None:  # pragma: no cover - prevented by foreign key
            raise AuthenticationError(INVALID_CREDENTIALS, code="invalid_credentials")
    return SessionResult(user, restaurant, tokens.issue(user_id=user.id, restaurant_id=user.restaurant_id))


def authenticate(uow: UnitOfWork, tokens: TokenService, token: str | None) -> AuthContext:
    """Validates a session token and reloads the user so role and status are always current."""
    if not token:
        raise AuthenticationError("Sessão não encontrada. Entre novamente.")
    claims = tokens.decode(token)
    with uow:
        if uow.revoked_tokens.is_revoked(claims.jti):
            raise AuthenticationError("Sessão encerrada. Entre novamente.", code="session_revoked")
        user = uow.users.get_by_id(claims.user_id)
    if user is None or not user.is_active or user.restaurant_id != claims.restaurant_id:
        raise AuthenticationError("Sessão inválida. Entre novamente.")
    return AuthContext(
        user_id=user.id,
        restaurant_id=user.restaurant_id,
        role=user.role,
        session_id=claims.jti,
        session_expires_at=claims.expires_at,
        csrf_token=claims.csrf_token,
    )


def logout(uow: UnitOfWork, context: AuthContext) -> None:
    """Revokes the current session until its natural expiry."""
    with uow:
        uow.revoked_tokens.revoke(jti=context.session_id, expires_at=context.session_expires_at)
        uow.revoked_tokens.purge_expired(utc_now())
        uow.commit()


def current_session(uow: UnitOfWork, context: AuthContext) -> tuple[User, Restaurant]:
    with uow:
        user = uow.users.get(context.restaurant_id, context.user_id)
        restaurant = uow.restaurants.get(context.restaurant_id)
    if user is None or restaurant is None:  # pragma: no cover - authenticate() already checked
        raise AuthenticationError("Sessão inválida. Entre novamente.")
    return user, restaurant
