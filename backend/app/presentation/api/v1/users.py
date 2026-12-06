from uuid import UUID

from fastapi import APIRouter, status

from app.application import users as use_cases
from app.application.common import UNSET
from app.presentation.dependencies import AuthDep, HasherDep, UowDep
from app.presentation.schemas.auth import UserResponse
from app.presentation.schemas.common import ERROR_RESPONSES
from app.presentation.schemas.users import UserCreateRequest, UserUpdateRequest

router = APIRouter(prefix="/users", tags=["Usuários"], responses=ERROR_RESPONSES)


@router.get("", response_model=list[UserResponse])
def list_users(context: AuthDep, uow: UowDep) -> list[UserResponse]:
    """Usuários do estabelecimento (somente proprietário)."""
    return [UserResponse.model_validate(u) for u in use_cases.list_users(uow, context)]


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreateRequest, context: AuthDep, uow: UowDep, hasher: HasherDep) -> UserResponse:
    """Cria gerente ou editor (somente proprietário)."""
    user = use_cases.create_user(
        uow,
        hasher,
        context,
        use_cases.NewUser(
            name=payload.name, email=str(payload.email), password=payload.password, role=payload.role
        ),
    )
    return UserResponse.model_validate(user)


@router.patch("/{user_id}", response_model=UserResponse)
def update_user(user_id: UUID, payload: UserUpdateRequest, context: AuthDep, uow: UowDep) -> UserResponse:
    """Altera nome, papel ou situação de um usuário (somente proprietário)."""
    provided = payload.model_dump(exclude_unset=True)
    user = use_cases.update_user(
        uow,
        context,
        user_id,
        name=provided.get("name", UNSET),
        role=provided.get("role", UNSET),
        is_active=provided.get("is_active", UNSET),
    )
    return UserResponse.model_validate(user)
