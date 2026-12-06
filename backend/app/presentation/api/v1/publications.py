from uuid import UUID

from fastapi import APIRouter, Response, status

from app.application import publications as use_cases
from app.application import restaurants as restaurant_use_cases
from app.application.common import UNSET
from app.application.context import AuthContext
from app.application.ports import UnitOfWork
from app.infrastructure.config import Settings
from app.presentation.dependencies import AuthDep, SettingsDep, UowDep
from app.presentation.mappers import publication_response
from app.presentation.schemas.categories import OrderRequest
from app.presentation.schemas.common import ERROR_RESPONSES
from app.presentation.schemas.publications import (
    PublicationCreateRequest,
    PublicationResponse,
    SlideCreateRequest,
    SlideUpdateRequest,
)

router = APIRouter(prefix="/publications", tags=["Publicações"], responses=ERROR_RESPONSES)


def _respond(
    view: use_cases.PublicationView, uow: UnitOfWork, ctx: AuthContext, settings: Settings
) -> PublicationResponse:
    restaurant = restaurant_use_cases.get_restaurant(uow, ctx)
    return publication_response(view, settings, restaurant_active=restaurant.is_active)


@router.get("", response_model=list[PublicationResponse])
def list_publications(context: AuthDep, settings: SettingsDep, uow: UowDep) -> list[PublicationResponse]:
    """Publicações na ordem de apresentação do cardápio."""
    active = restaurant_use_cases.get_restaurant(uow, context).is_active
    return [
        publication_response(v, settings, restaurant_active=active)
        for v in use_cases.list_publications(uow, context)
    ]


@router.post("", response_model=PublicationResponse, status_code=status.HTTP_201_CREATED)
def create_publication(
    payload: PublicationCreateRequest, context: AuthDep, settings: SettingsDep, uow: UowDep
) -> PublicationResponse:
    """RF07 — cria a publicação (inativa) de um produto, já com a tela de informações do produto."""
    return _respond(use_cases.create_publication(uow, context, payload.product_id), uow, context, settings)


@router.put("/order", status_code=status.HTTP_204_NO_CONTENT)
def reorder_publications(payload: OrderRequest, context: AuthDep, uow: UowDep) -> Response:
    """Define a ordem do feed. A lista deve conter todas as publicações exatamente uma vez."""
    use_cases.reorder_publications(uow, context, payload.ids)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{publication_id}", response_model=PublicationResponse)
def get_publication(
    publication_id: UUID, context: AuthDep, settings: SettingsDep, uow: UowDep
) -> PublicationResponse:
    return _respond(use_cases.get_publication(uow, context, publication_id), uow, context, settings)


@router.delete("/{publication_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_publication(publication_id: UUID, context: AuthDep, uow: UowDep) -> Response:
    use_cases.delete_publication(uow, context, publication_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{publication_id}/activate", response_model=PublicationResponse)
def activate(
    publication_id: UUID, context: AuthDep, settings: SettingsDep, uow: UowDep
) -> PublicationResponse:
    """Ativa a publicação. Exige pelo menos uma tela com foto ou vídeo válida."""
    return _respond(
        use_cases.set_publication_active(uow, context, publication_id, True), uow, context, settings
    )


@router.post("/{publication_id}/deactivate", response_model=PublicationResponse)
def deactivate(
    publication_id: UUID, context: AuthDep, settings: SettingsDep, uow: UowDep
) -> PublicationResponse:
    return _respond(
        use_cases.set_publication_active(uow, context, publication_id, False), uow, context, settings
    )


@router.post(
    "/{publication_id}/slides", response_model=PublicationResponse, status_code=status.HTTP_201_CREATED
)
def add_slide(
    publication_id: UUID, payload: SlideCreateRequest, context: AuthDep, settings: SettingsDep, uow: UowDep
) -> PublicationResponse:
    """Adiciona uma tela ao final da publicação (imagem, vídeo, texto ou informações do produto)."""
    view = use_cases.add_slide(uow, context, publication_id, use_cases.SlideInput(**payload.model_dump()))
    return _respond(view, uow, context, settings)


@router.put("/{publication_id}/slides/order", response_model=PublicationResponse)
def reorder_slides(
    publication_id: UUID, payload: OrderRequest, context: AuthDep, settings: SettingsDep, uow: UowDep
) -> PublicationResponse:
    return _respond(
        use_cases.reorder_slides(uow, context, publication_id, payload.ids), uow, context, settings
    )


@router.patch("/{publication_id}/slides/{slide_id}", response_model=PublicationResponse)
def update_slide(
    publication_id: UUID,
    slide_id: UUID,
    payload: SlideUpdateRequest,
    context: AuthDep,
    settings: SettingsDep,
    uow: UowDep,
) -> PublicationResponse:
    """Edita mídia, capa, descrição alternativa ou texto de uma tela."""
    provided = payload.model_dump(exclude_unset=True)
    changes = use_cases.SlideChanges(**{k: provided.get(k, UNSET) for k in provided})
    return _respond(
        use_cases.update_slide(uow, context, publication_id, slide_id, changes), uow, context, settings
    )


@router.delete("/{publication_id}/slides/{slide_id}", response_model=PublicationResponse)
def delete_slide(
    publication_id: UUID, slide_id: UUID, context: AuthDep, settings: SettingsDep, uow: UowDep
) -> PublicationResponse:
    return _respond(use_cases.delete_slide(uow, context, publication_id, slide_id), uow, context, settings)
