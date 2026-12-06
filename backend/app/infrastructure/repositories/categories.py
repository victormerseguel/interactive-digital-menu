from __future__ import annotations

from uuid import UUID

from sqlalchemy import exists, func, select

from app.domain.categories import Category
from app.infrastructure.orm import CategoryModel, ProductModel

from .base import SqlRepository, copy_to_model, to_entity, to_model


class SqlCategoryRepository(SqlRepository):
    def add(self, category: Category) -> None:
        self.session.add(to_model(category, CategoryModel))
        self.session.flush()

    def _model(self, restaurant_id: UUID, category_id: UUID) -> CategoryModel | None:
        return self.session.scalar(
            select(CategoryModel).where(
                CategoryModel.id == category_id, CategoryModel.restaurant_id == restaurant_id
            )
        )

    def get(self, restaurant_id: UUID, category_id: UUID) -> Category | None:
        model = self._model(restaurant_id, category_id)
        return to_entity(model, Category) if model else None

    def list(self, restaurant_id: UUID) -> list[Category]:
        rows = self.session.scalars(
            select(CategoryModel)
            .where(CategoryModel.restaurant_id == restaurant_id)
            .order_by(CategoryModel.display_order, CategoryModel.name)
        )
        return [to_entity(m, Category) for m in rows]

    def name_exists(self, restaurant_id: UUID, name: str, *, exclude_id: UUID | None = None) -> bool:
        condition = (CategoryModel.restaurant_id == restaurant_id) & (
            func.lower(CategoryModel.name) == name.lower()
        )
        if exclude_id is not None:
            condition &= CategoryModel.id != exclude_id
        return bool(self.session.scalar(select(exists().where(condition))))

    def next_display_order(self, restaurant_id: UUID) -> int:
        current = self.session.scalar(
            select(func.max(CategoryModel.display_order)).where(CategoryModel.restaurant_id == restaurant_id)
        )
        return 0 if current is None else current + 1

    def count_products(self, restaurant_id: UUID, category_id: UUID) -> int:
        return int(
            self.session.scalar(
                select(func.count())
                .select_from(ProductModel)
                .where(ProductModel.restaurant_id == restaurant_id, ProductModel.category_id == category_id)
            )
            or 0
        )

    def update(self, category: Category) -> None:
        model = self._model(category.restaurant_id, category.id)
        if model is None:  # pragma: no cover
            raise LookupError("category not found")
        copy_to_model(category, model, exclude=frozenset({"id", "created_at", "restaurant_id"}))
        self.session.flush()

    def delete(self, category: Category) -> None:
        model = self._model(category.restaurant_id, category.id)
        if model is not None:
            self.session.delete(model)
            self.session.flush()
