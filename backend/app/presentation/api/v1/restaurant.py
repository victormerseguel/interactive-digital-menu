from fastapi import APIRouter

from app.application import restaurants as use_cases
from app.application.common import UNSET
from app.presentation.dependencies import AuthDep, SettingsDep, UowDep
from app.presentation.mappers import restaurant_response
from app.presentation.schemas.common import ERROR_RESPONSES
from app.presentation.schemas.restaurants import (
    DashboardStatsResponse,
    RestaurantResponse,
    RestaurantUpdateRequest,
)

router = APIRouter(prefix="/restaurant", tags=["Estabelecimento"], responses=ERROR_RESPONSES)


@router.get("", response_model=RestaurantResponse)
def get_restaurant(context: AuthDep, settings: SettingsDep, uow: UowDep) -> RestaurantResponse:
    """Dados do estabelecimento do usuário autenticado."""
    return restaurant_response(use_cases.get_restaurant(uow, context), settings)


@router.patch("", response_model=RestaurantResponse)
def update_restaurant(
    payload: RestaurantUpdateRequest, context: AuthDep, settings: SettingsDep, uow: UowDep
) -> RestaurantResponse:
    """Atualiza identidade e dados do estabelecimento (owner/manager; slug e situação: owner)."""
    provided = payload.model_dump(exclude_unset=True)
    changes = use_cases.RestaurantChanges(**{k: provided.get(k, UNSET) for k in provided})
    return restaurant_response(use_cases.update_restaurant(uow, context, changes), settings)


@router.get("/stats", response_model=DashboardStatsResponse)
def get_stats(context: AuthDep, uow: UowDep) -> DashboardStatsResponse:
    """Contagens simples para o painel (sem analytics)."""
    return DashboardStatsResponse.model_validate(use_cases.get_stats(uow, context))
