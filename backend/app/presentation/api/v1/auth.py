from fastapi import APIRouter, Request, Response, status

from app.application import auth as use_cases
from app.presentation.cookies import clear_session_cookies, set_session_cookies
from app.presentation.dependencies import AuthDep, HasherDep, SettingsDep, TokensDep, UowDep, client_ip
from app.presentation.mappers import session_response
from app.presentation.schemas.auth import LoginRequest, RegisterRequest, SessionResponse
from app.presentation.schemas.common import ERROR_RESPONSES

router = APIRouter(prefix="/auth", tags=["Autenticação"], responses=ERROR_RESPONSES)


@router.post("/register", status_code=status.HTTP_201_CREATED, response_model=SessionResponse)
def register(
    payload: RegisterRequest,
    response: Response,
    settings: SettingsDep,
    uow: UowDep,
    hasher: HasherDep,
    tokens: TokensDep,
) -> SessionResponse:
    """RF01 — cadastra o estabelecimento e o proprietário (transação única) e inicia a sessão."""
    result = use_cases.register_restaurant(
        uow,
        hasher,
        tokens,
        use_cases.RegistrationCommand(
            restaurant_name=payload.restaurant.name,
            slug=payload.restaurant.slug,
            currency=payload.restaurant.currency,
            owner_name=payload.owner.name,
            email=str(payload.owner.email),
            password=payload.owner.password,
        ),
    )
    set_session_cookies(response, result.session, settings)
    body = session_response(result.user, result.restaurant, settings)
    return body.model_copy(update={"expires_at": result.session.claims.expires_at})


@router.post(
    "/login", response_model=SessionResponse, responses={429: {"description": "Bloqueio temporário"}}
)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    settings: SettingsDep,
    uow: UowDep,
    hasher: HasherDep,
    tokens: TokensDep,
) -> SessionResponse:
    """RF02 — autentica por email e senha. Após 5 falhas (conta + origem) bloqueia por 15 minutos."""
    result = use_cases.login(
        uow,
        hasher,
        tokens,
        email=payload.email,
        password=payload.password,
        ip_address=client_ip(request, settings),
    )
    set_session_cookies(response, result.session, settings)
    body = session_response(result.user, result.restaurant, settings)
    return body.model_copy(update={"expires_at": result.session.claims.expires_at})


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(context: AuthDep, settings: SettingsDep, uow: UowDep) -> Response:
    """Revoga a sessão atual."""
    use_cases.logout(uow, context)
    response = Response(status_code=status.HTTP_204_NO_CONTENT)
    clear_session_cookies(response, settings)
    return response


@router.get("/me", response_model=SessionResponse)
def me(context: AuthDep, settings: SettingsDep, uow: UowDep) -> SessionResponse:
    """Sessão atual: usuário, papel, permissões e estabelecimento."""
    user, restaurant = use_cases.current_session(uow, context)
    return session_response(user, restaurant, settings, context)
