from uuid import UUID

from fastapi import APIRouter, Response, status

from app.application import categories as use_cases
from app.application.common import UNSET
from app.presentation.dependencies import AuthDep, UowDep
from app.presentation.schemas.categories import (
    CategoryCreateRequest,
    CategoryResponse,
    CategoryUpdateRequest,
    OrderRequest,
)
from app.presentation.schemas.common import ERROR_RESPONSES

router = APIRouter(prefix="/categories", tags=["Categorias"], responses=ERROR_RESPONSES)


@router.get("", response_model=list[CategoryResponse])
def list_categories(context: AuthDep, uow: UowDep) -> list[CategoryResponse]:
    """Categorias do estabelecimento, na ordem configurada."""
    return [CategoryResponse.model_validate(c) for c in use_cases.list_categories(uow, context)]


@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(payload: CategoryCreateRequest, context: AuthDep, uow: UowDep) -> CategoryResponse:
    """RF03 — cria uma categoria (nome único no estabelecimento) ao final da ordenação."""
    category = use_cases.create_category(
        uow, context, name=payload.name, description=payload.description, is_active=payload.is_active
    )
    return CategoryResponse.model_validate(category)


@router.put("/order", response_model=list[CategoryResponse])
def reorder_categories(payload: OrderRequest, context: AuthDep, uow: UowDep) -> list[CategoryResponse]:
    """Define a ordem das categorias. A lista deve conter todas as categorias exatamente uma vez."""
    return [
        CategoryResponse.model_validate(c) for c in use_cases.reorder_categories(uow, context, payload.ids)
    ]


@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(category_id: UUID, context: AuthDep, uow: UowDep) -> CategoryResponse:
    return CategoryResponse.model_validate(use_cases.get_category(uow, context, category_id))


@router.patch("/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: UUID, payload: CategoryUpdateRequest, context: AuthDep, uow: UowDep
) -> CategoryResponse:
    """Edita nome, descrição ou situação (categorias inativas não aparecem no cardápio público)."""
    provided = payload.model_dump(exclude_unset=True)
    changes = use_cases.CategoryChanges(**{k: provided.get(k, UNSET) for k in provided})
    return CategoryResponse.model_validate(use_cases.update_category(uow, context, category_id, changes))


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id: UUID, context: AuthDep, uow: UowDep) -> Response:
    """Exclui a categoria se não houver produtos associados."""
    use_cases.delete_category(uow, context, category_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
