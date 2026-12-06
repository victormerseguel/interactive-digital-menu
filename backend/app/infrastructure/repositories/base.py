"""Mapping helpers between ORM models and domain dataclasses."""

from dataclasses import fields
from typing import Any

from sqlalchemy.orm import Session

from app.infrastructure.orm import Base


def to_entity[E](model: Base, entity_cls: type[E]) -> E:
    return entity_cls(**{f.name: getattr(model, f.name) for f in fields(entity_cls)})  # type: ignore[arg-type]


def to_model[M: Base](entity: Any, model_cls: type[M]) -> M:
    return model_cls(**{f.name: getattr(entity, f.name) for f in fields(entity)})


def copy_to_model(
    entity: Any, model: Base, *, exclude: frozenset[str] = frozenset({"id", "created_at"})
) -> None:
    for f in fields(entity):
        if f.name not in exclude:
            setattr(model, f.name, getattr(entity, f.name))


class SqlRepository:
    def __init__(self, session: Session):
        self.session = session
