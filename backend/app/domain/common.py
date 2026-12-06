"""Small shared helpers for domain entities."""

import re
import uuid
from datetime import UTC, datetime
from uuid import UUID

from .exceptions import DomainValidationError


def utc_now() -> datetime:
    return datetime.now(UTC)


def new_id() -> UUID:
    return uuid.uuid4()


def clean_text(value: str | None) -> str | None:
    """Strips surrounding whitespace; empty strings become ``None``."""
    if value is None:
        return None
    value = value.strip()
    return value or None


def require_text(value: str | None, *, field: str, label: str, max_length: int) -> str:
    cleaned = clean_text(value)
    if not cleaned:
        raise DomainValidationError(f"{label} é obrigatório.", field=field)
    if len(cleaned) > max_length:
        raise DomainValidationError(f"{label} deve ter no máximo {max_length} caracteres.", field=field)
    return cleaned


def optional_text(value: str | None, *, field: str, label: str, max_length: int) -> str | None:
    cleaned = clean_text(value)
    if cleaned and len(cleaned) > max_length:
        raise DomainValidationError(f"{label} deve ter no máximo {max_length} caracteres.", field=field)
    return cleaned


_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def strip_control_chars(value: str) -> str:
    return _CONTROL_CHARS.sub("", value)


def validate_full_order(requested: list[UUID], existing: set[UUID], *, field: str = "ids") -> list[UUID]:
    """Validates a reorder request: it must list every existing id exactly once."""
    if len(requested) != len(set(requested)):
        raise DomainValidationError("A lista de ordenação contém itens repetidos.", field=field)
    if set(requested) != existing:
        raise DomainValidationError(
            "A lista de ordenação deve conter exatamente todos os itens existentes.", field=field
        )
    return requested
