"""Idempotent demonstration data, created through the regular use cases.

All data is fictional (see docs/requirements.md): prices, ingredients and allergens do not
represent the real establishment. Running a seed again only creates what is missing; records
that already exist (including changes made in the admin area) are left untouched.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import timedelta
from decimal import Decimal
from uuid import UUID, uuid4

from app.domain.auth import Role
from app.domain.common import utc_now
from app.domain.media import MediaAsset
from app.domain.products import Product
from app.domain.publications import ContentType

from . import categories as category_uc
from . import media as media_uc
from . import products as product_uc
from . import publications as publication_uc
from . import restaurants as restaurant_uc
from .auth import RegistrationCommand, register_restaurant
from .context import AuthContext
from .ports import ImageProcessor, MediaStorage, PasswordHasher, ProductFilter, TokenService, UnitOfWork

FICTIONAL_NOTE = "Dados fictícios de demonstração."
LoadMedia = Callable[[str], bytes]


@dataclass(frozen=True, slots=True)
class SlideSpec:
    content_type: ContentType
    media: str | None = None
    poster: str | None = None
    alt_text: str | None = None
    caption: str | None = None


@dataclass(frozen=True, slots=True)
class ProductSpec:
    category: str
    name: str
    description: str
    ingredients: str
    allergens: str
    price: Decimal
    slides: tuple[SlideSpec, ...]
    is_available: bool = True
    additional_info: str | None = FICTIONAL_NOTE


@dataclass(frozen=True, slots=True)
class RestaurantSpec:
    name: str
    slug: str
    description: str
    primary_color: str
    accent_color: str
    categories: tuple[str, ...]
    products: tuple[ProductSpec, ...]
    currency: str = "EUR"
    logo: str | None = None
    owner_name: str = "Gestão (demonstração)"


@dataclass(slots=True)
class SeedReport:
    slug: str
    restaurant_created: bool = False
    owner_email: str | None = None
    categories_created: list[str] = field(default_factory=list)
    products_created: list[str] = field(default_factory=list)
    publications_created: list[str] = field(default_factory=list)


def _photo(media: str, alt: str, caption: str | None = None) -> SlideSpec:
    return SlideSpec(ContentType.IMAGE, media=media, alt_text=alt, caption=caption)


INFO = SlideSpec(ContentType.PRODUCT_INFO)

# Feed order is the product order below. The burger is intentionally not first so that the
# validation task T02 ("find the Hambúrguer Artesanal") requires vertical navigation.
DEMO = RestaurantSpec(
    name="Mangaba Brunch & Burger",
    slug="mangaba",
    description=(
        "Cardápio de demonstração acadêmica com dados fictícios: preços, ingredientes e alergênicos "
        "não representam informações oficiais do estabelecimento."
    ),
    primary_color="#1f4d3a",
    accent_color="#d4a017",
    logo="logo.png",
    categories=("Brunch", "Burgers", "Bebidas"),
    products=(
        ProductSpec(
            category="Brunch",
            name="Bowl de Açaí",
            description="Açaí batido servido com frutas e granola.",
            ingredients="açaí, banana, morango, granola e mel",
            allergens="trigo e aveia (granola)",
            price=Decimal("8.50"),
            slides=(
                _photo(
                    "bowl-acai.jpg",
                    "Açaí com granola numa cuia, com colher de madeira; morangos e banana ao redor.",
                ),
                INFO,
            ),
        ),
        ProductSpec(
            category="Brunch",
            name="Tapioca de Queijo",
            description="Tapioca dobrada com recheio de queijo coalho.",
            ingredients="goma de tapioca, queijo coalho e manteiga",
            allergens="leite",
            price=Decimal("6.90"),
            slides=(
                _photo(
                    "tapioca.jpg",
                    "Tapioca dobrada e tostada sobre um prato branco, apoiado num sousplat de palha.",
                ),
                SlideSpec(ContentType.TEXT, caption="Feita na hora, na chapa."),
                INFO,
            ),
        ),
        ProductSpec(
            category="Burgers",
            name="Hambúrguer Artesanal",
            description="Hambúrguer artesanal no pão brioche.",
            ingredients="brioche, carne, cheddar, alface e molho da casa",
            allergens="trigo, leite e ovos",
            price=Decimal("12.90"),
            is_available=False,
            slides=(
                _photo(
                    "hamburguer.jpg",
                    "Hambúrguer com pão brioche, carne, queijo, alface e picles sobre uma tábua de madeira.",
                ),
                SlideSpec(
                    ContentType.VIDEO,
                    media="hamburguer-preparo.mp4",
                    poster="hamburguer-preparo-capa.jpg",
                    alt_text="Aproximação lenta sobre a foto do hambúrguer na tábua de madeira, sem áudio.",
                    caption="Vídeo ilustrativo.",
                ),
                INFO,
            ),
        ),
        ProductSpec(
            category="Brunch",
            name="Pão de Queijo",
            description="Porção com cinco unidades.",
            ingredients="polvilho, queijo, leite, ovos e óleo",
            allergens="leite e ovos",
            price=Decimal("3.50"),
            slides=(
                _photo(
                    "pao-de-queijo.jpg",
                    "Pães de queijo numa cesta de metal e sobre uma tábua, ao lado de polvilho.",
                ),
                INFO,
            ),
        ),
        ProductSpec(
            category="Bebidas",
            name="Suco de Mangaba",
            description="Suco da fruta mangaba, servido gelado.",
            ingredients="polpa de mangaba, água e açúcar",
            allergens="Nenhum alergênico declarado",
            price=Decimal("4.50"),
            slides=(
                _photo(
                    "suco-mangaba.jpg",
                    "Copos de suco claro com canudo, ao lado de frutas inteiras e cortadas em cubos.",
                ),
                INFO,
            ),
        ),
    ),
)

PERFORMANCE_CATEGORIES = ("Entradas", "Pratos", "Sobremesas", "Bebidas")


def performance_spec(product_count: int = 20) -> RestaurantSpec:
    """RNF03 measurement base: ``product_count`` products with 3 slides each (2 images + info)."""
    products = tuple(
        ProductSpec(
            category=PERFORMANCE_CATEGORIES[i % len(PERFORMANCE_CATEGORIES)],
            name=f"Produto de teste {i + 1:02d}",
            description="Item gerado para medição de desempenho.",
            ingredients="ingredientes fictícios",
            allergens="Nenhum alergênico declarado",
            price=Decimal(5 + i) + Decimal("0.90"),
            slides=(
                _photo(f"perf-{i + 1:02d}-a", f"Imagem de teste {i + 1}, quadro A."),
                _photo(f"perf-{i + 1:02d}-b", f"Imagem de teste {i + 1}, quadro B."),
                INFO,
            ),
        )
        for i in range(product_count)
    )
    return RestaurantSpec(
        name="Base de desempenho (fictícia)",
        slug="mangaba-desempenho",
        description="Estabelecimento fictício usado apenas para medições de desempenho.",
        primary_color="#1f4d3a",
        accent_color="#d4a017",
        categories=PERFORMANCE_CATEGORIES,
        products=products,
    )


@dataclass(frozen=True, slots=True)
class SeedServices:
    uow_factory: Callable[[], UnitOfWork]
    hasher: PasswordHasher
    tokens: TokenService
    storage: MediaStorage
    images: ImageProcessor
    load_media: LoadMedia


def _owner_context(services: SeedServices, slug: str) -> AuthContext | None:
    uow = services.uow_factory()
    with uow:
        restaurant = uow.restaurants.get_by_slug(slug)
        if restaurant is None:
            return None
        owner = next((u for u in uow.users.list(restaurant.id) if u.role is Role.OWNER), None)
    if owner is None:  # pragma: no cover - every restaurant is created with an owner
        raise RuntimeError(f"restaurant {slug} has no owner")
    return _context(owner.id, restaurant.id)


def _context(user_id: UUID, restaurant_id: UUID) -> AuthContext:
    return AuthContext(
        user_id=user_id,
        restaurant_id=restaurant_id,
        role=Role.OWNER,
        session_id=uuid4(),
        session_expires_at=utc_now() + timedelta(minutes=30),
        csrf_token="seed",  # noqa: S106 - not a credential; seeds never issue HTTP sessions
    )


def seed_restaurant(
    services: SeedServices, spec: RestaurantSpec, *, owner_email: str, owner_password: str
) -> SeedReport:
    report = SeedReport(slug=spec.slug)
    ctx = _owner_context(services, spec.slug)
    if ctx is None:
        result = register_restaurant(
            services.uow_factory(),
            services.hasher,
            services.tokens,
            RegistrationCommand(
                restaurant_name=spec.name,
                slug=spec.slug,
                owner_name=spec.owner_name,
                email=owner_email,
                password=owner_password,
                currency=spec.currency,
            ),
        )
        ctx = _context(result.user.id, result.restaurant.id)
        report.restaurant_created = True
        report.owner_email = result.user.email
        logo_id = None
        if spec.logo:
            logo_id = _upload(services, ctx, spec.logo).id
        restaurant_uc.update_restaurant(
            services.uow_factory(),
            ctx,
            restaurant_uc.RestaurantChanges(
                description=spec.description,
                primary_color=spec.primary_color,
                accent_color=spec.accent_color,
                logo_media_id=logo_id,
            ),
        )

    categories = {c.name.casefold(): c for c in category_uc.list_categories(services.uow_factory(), ctx)}
    for name in spec.categories:
        if name.casefold() not in categories:
            categories[name.casefold()] = category_uc.create_category(
                services.uow_factory(), ctx, name=name, description=None
            )
            report.categories_created.append(name)

    for product_spec in spec.products:
        product = _find_product(services, ctx, product_spec.name)
        if product is None:
            product = product_uc.create_product(
                services.uow_factory(),
                ctx,
                product_uc.ProductInput(
                    category_id=categories[product_spec.category.casefold()].id,
                    name=product_spec.name,
                    description=product_spec.description,
                    ingredients=product_spec.ingredients,
                    allergens=product_spec.allergens,
                    additional_info=product_spec.additional_info,
                    price=product_spec.price,
                    is_available=product_spec.is_available,
                ),
            )
            report.products_created.append(product_spec.name)
        _ensure_publication(services, ctx, product.id, product_spec, report)
    return report


def _find_product(services: SeedServices, ctx: AuthContext, name: str) -> Product | None:
    uow = services.uow_factory()
    with uow:
        items, _ = uow.products.list(ctx.restaurant_id, ProductFilter(search=name), offset=0, limit=50)
    return next((p for p in items if p.name.casefold() == name.casefold()), None)


def _upload(services: SeedServices, ctx: AuthContext, name: str) -> MediaAsset:
    return media_uc.upload_media(
        services.uow_factory(),
        services.storage,
        services.images,
        ctx,
        data=services.load_media(name),
        original_name=name,
    )


def _ensure_publication(
    services: SeedServices,
    ctx: AuthContext,
    product_id: UUID,
    spec: ProductSpec,
    report: SeedReport,
) -> None:
    uow = services.uow_factory()
    with uow:
        if uow.publications.get_for_product(ctx.restaurant_id, product_id) is not None:
            return
    view = publication_uc.create_publication(services.uow_factory(), ctx, product_id)
    info_slide = view.slides[0]  # created automatically with the publication
    order = []
    for slide in spec.slides:
        if slide.content_type is ContentType.PRODUCT_INFO:
            order.append(info_slide.id)
            continue
        media_id = _upload(services, ctx, slide.media).id if slide.media else None
        poster_id = _upload(services, ctx, slide.poster).id if slide.poster else None
        view = publication_uc.add_slide(
            services.uow_factory(),
            ctx,
            view.publication.id,
            publication_uc.SlideInput(
                content_type=slide.content_type,
                media_id=media_id,
                poster_id=poster_id,
                alt_text=slide.alt_text,
                caption=slide.caption,
            ),
        )
        order.append(view.slides[-1].id)
    if ContentType.PRODUCT_INFO not in {s.content_type for s in spec.slides}:
        publication_uc.delete_slide(services.uow_factory(), ctx, view.publication.id, info_slide.id)
    else:
        publication_uc.reorder_slides(services.uow_factory(), ctx, view.publication.id, order)
    publication_uc.set_publication_active(services.uow_factory(), ctx, view.publication.id, True)
    report.publications_created.append(spec.name)
