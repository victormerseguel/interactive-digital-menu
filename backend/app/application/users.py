"""Administrative user management (owner only)."""

from dataclasses import dataclass
from uuid import UUID

from app.domain.auth import Permission, Role, User, normalize_email, validate_password
from app.domain.common import require_text, utc_now
from app.domain.exceptions import BusinessRuleError, ConflictError, DomainValidationError, NotFoundError

from .common import UNSET, Maybe, is_set
from .context import AuthContext
from .ports import PasswordHasher, UnitOfWork

ASSIGNABLE_ROLES = frozenset({Role.MANAGER, Role.EDITOR})


def list_users(uow: UnitOfWork, ctx: AuthContext) -> list[User]:
    ctx.require(Permission.MANAGE_USERS)
    with uow:
        return uow.users.list(ctx.restaurant_id)


@dataclass(frozen=True, slots=True)
class NewUser:
    name: str
    email: str
    password: str
    role: Role


def create_user(uow: UnitOfWork, hasher: PasswordHasher, ctx: AuthContext, data: NewUser) -> User:
    ctx.require(Permission.MANAGE_USERS)
    if data.role not in ASSIGNABLE_ROLES:
        raise DomainValidationError("Perfil inválido. Escolha gerente ou editor.", field="role")
    email = normalize_email(data.email)
    validate_password(data.password, email=email)
    user = User.create(
        restaurant_id=ctx.restaurant_id,
        name=data.name,
        email=email,
        password_hash=hasher.hash(data.password),
        role=data.role,
    )
    with uow:
        if uow.users.email_exists(email):
            raise ConflictError("Este email não pode ser utilizado.", code="email_unavailable")
        uow.users.add(user)
        uow.commit()
    return user


def update_user(
    uow: UnitOfWork,
    ctx: AuthContext,
    user_id: UUID,
    *,
    name: Maybe[str] = UNSET,
    role: Maybe[Role] = UNSET,
    is_active: Maybe[bool] = UNSET,
) -> User:
    ctx.require(Permission.MANAGE_USERS)
    with uow:
        user = uow.users.get(ctx.restaurant_id, user_id)
        if user is None:
            raise NotFoundError("Usuário não encontrado.")
        if user.role is Role.OWNER and (is_set(role) or is_set(is_active)):
            raise BusinessRuleError("O perfil e a situação do proprietário não podem ser alterados.")
        if is_set(name):
            user.name = require_text(name, field="name", label="Nome", max_length=120)  # type: ignore[arg-type]
        if is_set(role):
            if role not in ASSIGNABLE_ROLES:
                raise DomainValidationError("Perfil inválido. Escolha gerente ou editor.", field="role")
            user.role = role  # type: ignore[assignment]
        if is_set(is_active):
            user.is_active = bool(is_active)
        user.updated_at = utc_now()
        uow.users.update(user)
        uow.commit()
        return user
