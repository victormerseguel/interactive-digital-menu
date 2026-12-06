"""Restaurant (tenant) entity and rules."""

import re
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from .common import new_id, optional_text, require_text, utc_now
from .exceptions import DomainValidationError

SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SLUG_MIN_LENGTH = 3
SLUG_MAX_LENGTH = 60
RESERVED_SLUGS = frozenset(
    {"admin", "api", "app", "login", "logout", "register", "m", "static", "_next", "health", "www", "assets"}
)
HEX_COLOR = re.compile(r"^#[0-9a-fA-F]{6}$")
SUPPORTED_CURRENCIES = frozenset({"EUR", "BRL", "USD", "GBP", "CHF"})
DEFAULT_CURRENCY = "EUR"


def validate_slug(slug: str) -> str:
    value = slug.strip().lower()
    if not SLUG_MIN_LENGTH <= len(value) <= SLUG_MAX_LENGTH:
        raise DomainValidationError(
            f"O endereço deve ter entre {SLUG_MIN_LENGTH} e {SLUG_MAX_LENGTH} caracteres.", field="slug"
        )
    if not SLUG_PATTERN.match(value):
        raise DomainValidationError(
            "Use apenas letras minúsculas sem acento, números e hífens (ex.: meu-restaurante).", field="slug"
        )
    if value in RESERVED_SLUGS:
        raise DomainValidationError("Este endereço é reservado. Escolha outro.", field="slug")
    return value


def validate_color(value: str | None, *, field: str) -> str | None:
    if value is None or value.strip() == "":
        return None
    value = value.strip()
    if not HEX_COLOR.match(value):
        raise DomainValidationError("Informe a cor no formato hexadecimal #RRGGBB.", field=field)
    return value.lower()


def validate_currency(value: str) -> str:
    code = value.strip().upper()
    if code not in SUPPORTED_CURRENCIES:
        raise DomainValidationError("Moeda não suportada.", field="currency")
    return code


@dataclass(slots=True)
class Restaurant:
    id: UUID
    name: str
    slug: str
    description: str | None
    logo_key: str | None
    primary_color: str | None
    accent_color: str | None
    currency: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    @classmethod
    def create(
        cls,
        *,
        name: str,
        slug: str,
        description: str | None = None,
        primary_color: str | None = None,
        accent_color: str | None = None,
        currency: str = DEFAULT_CURRENCY,
    ) -> "Restaurant":
        now = utc_now()
        return cls(
            id=new_id(),
            name=validate_name(name),
            slug=validate_slug(slug),
            description=validate_description(description),
            logo_key=None,
            primary_color=validate_color(primary_color, field="primary_color"),
            accent_color=validate_color(accent_color, field="accent_color"),
            currency=validate_currency(currency),
            is_active=True,
            created_at=now,
            updated_at=now,
        )


def validate_name(name: str) -> str:
    return require_text(name, field="name", label="Nome do estabelecimento", max_length=120)


def validate_description(description: str | None) -> str | None:
    return optional_text(description, field="description", label="Descrição", max_length=1000)
