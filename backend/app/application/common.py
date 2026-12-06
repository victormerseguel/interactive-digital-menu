"""Shared application-layer helpers."""

from dataclasses import dataclass
from typing import Final, TypeVar

T = TypeVar("T")


class _Unset:
    """Marks a field absent from a partial update (distinct from an explicit ``None``)."""

    _instance: "_Unset | None" = None

    def __new__(cls) -> "_Unset":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __repr__(self) -> str:
        return "UNSET"

    def __bool__(self) -> bool:
        return False


UNSET: Final = _Unset()

type Maybe[T] = T | _Unset


def is_set(value: object) -> bool:
    return value is not UNSET


@dataclass(frozen=True, slots=True)
class Page[T]:
    items: list[T]
    total: int
    offset: int
    limit: int
