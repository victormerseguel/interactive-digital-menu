from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Query, Response, status

from app.application import categories as category_use_cases
from app.application import products as use_cases
from app.application.common import UNSET
from app.application.context import AuthContext
from app.application.ports import ProductFilter, UnitOfWork
from app.domain.products import Product
from app.presentation.dependencies import AuthDep, UowDep
from app.presentation.schemas.common import ERROR_RESPONSES
from app.presentation.schemas.products import (
    AvailabilityRequest,
    ProductCategory,
    ProductCreateRequest,
    ProductPage,
    ProductResponse,
    ProductUpdateRequest,
)

router = APIRouter(prefix="/products", tags=["Produtos"], responses=ERROR_RESPONSES)


def _responses(uow: UnitOfWork, context: AuthContext, products: list[Product]) -> list[ProductResponse]:
    categories = {c.id: c for c in category_use_cases.list_categories(uow, context)}
    result = []
    for product in products:
        category = categories.get(product.category_id)
        response = ProductResponse.model_validate(product)
        if category:
            response.category = ProductCategory.model_validate(category)
        result.append(response)
    return result


@router.get("", response_model=ProductPage)
def list_products(
    context: AuthDep,
    uow: UowDep,
    category_id: UUID | None = None,
    q: Annotated[str | None, Query(max_length=100, description="Busca pelo nome")] = None,
    is_active: bool | None = None,
    is_available: bool | None = None,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
) -> ProductPage:
    """Lista paginada de produtos do estabelecimento, com filtros."""
    page = use_cases.list_products(
        uow,
        context,
        ProductFilter(
            category_id=category_id,
            search=q.strip() if q else None,
            is_active=is_active,
            is_available=is_available,
        ),
        offset=offset,
        limit=limit,
    )
    return ProductPage(
        items=_responses(uow, context, page.items), total=page.total, offset=page.offset, limit=page.limit
    )


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(payload: ProductCreateRequest, context: AuthDep, uow: UowDep) -> ProductResponse:
    """RF04 — cadastra um produto em uma categoria do próprio estabelecimento."""
    product = use_cases.create_product(uow, context, use_cases.ProductInput(**payload.model_dump()))
    return _responses(uow, context, [product])[0]


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(product_id: UUID, context: AuthDep, uow: UowDep) -> ProductResponse:
    return _responses(uow, context, [use_cases.get_product(uow, context, product_id)])[0]


@router.patch("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: UUID, payload: ProductUpdateRequest, context: AuthDep, uow: UowDep
) -> ProductResponse:
    """RF05 — atualiza o produto; o cardápio público passa a exibir os novos dados imediatamente."""
    provided = payload.model_dump(exclude_unset=True)
    for required in ("category_id", "name", "description", "ingredients", "allergens", "price"):
        if required in provided and provided[required] is None:
            provided.pop(required)
    changes = use_cases.ProductChanges(**{k: provided.get(k, UNSET) for k in provided})
    product = use_cases.update_product(uow, context, product_id, changes)
    return _responses(uow, context, [product])[0]


@router.patch("/{product_id}/availability", response_model=ProductResponse)
def set_availability(
    product_id: UUID, payload: AvailabilityRequest, context: AuthDep, uow: UowDep
) -> ProductResponse:
    """RF06 — altera a disponibilidade (permitido também ao editor)."""
    product = use_cases.set_availability(uow, context, product_id, payload.is_available)
    return _responses(uow, context, [product])[0]


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: UUID, context: AuthDep, uow: UowDep) -> Response:
    """Exclui o produto e sua publicação (as mídias permanecem na biblioteca)."""
    use_cases.delete_product(uow, context, product_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
