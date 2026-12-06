from __future__ import annotations

from uuid import UUID

from sqlalchemy import func, select

from app.application.ports import ProductFilter
from app.domain.products import Product
from app.infrastructure.orm import CategoryModel, ProductModel

from .base import SqlRepository, copy_to_model, to_entity, to_model


def _escape_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


class SqlProductRepository(SqlRepository):
    def add(self, product: Product) -> None:
        self.session.add(to_model(product, ProductModel))
        self.session.flush()

    def _model(self, restaurant_id: UUID, product_id: UUID) -> ProductModel | None:
        return self.session.scalar(
            select(ProductModel).where(
                ProductModel.id == product_id, ProductModel.restaurant_id == restaurant_id
            )
        )

    def get(self, restaurant_id: UUID, product_id: UUID) -> Product | None:
        model = self._model(restaurant_id, product_id)
        return to_entity(model, Product) if model else None

    def list(
        self, restaurant_id: UUID, filters: ProductFilter, *, offset: int, limit: int
    ) -> tuple[list[Product], int]:
        conditions = [ProductModel.restaurant_id == restaurant_id]
        if filters.category_id is not None:
            conditions.append(ProductModel.category_id == filters.category_id)
        if filters.search:
            conditions.append(ProductModel.name.ilike(f"%{_escape_like(filters.search)}%", escape="\\"))
        if filters.is_active is not None:
            conditions.append(ProductModel.is_active.is_(filters.is_active))
        if filters.is_available is not None:
            conditions.append(ProductModel.is_available.is_(filters.is_available))

        total = self.session.scalar(select(func.count()).select_from(ProductModel).where(*conditions)) or 0
        rows = self.session.scalars(
            select(ProductModel)
            .join(
                CategoryModel,
                (CategoryModel.id == ProductModel.category_id)
                & (CategoryModel.restaurant_id == ProductModel.restaurant_id),
            )
            .where(*conditions)
            .order_by(CategoryModel.display_order, CategoryModel.name, ProductModel.name, ProductModel.id)
            .offset(offset)
            .limit(limit)
        )
        return [to_entity(m, Product) for m in rows], int(total)

    def update(self, product: Product) -> None:
        model = self._model(product.restaurant_id, product.id)
        if model is None:  # pragma: no cover
            raise LookupError("product not found")
        copy_to_model(product, model, exclude=frozenset({"id", "created_at", "restaurant_id"}))
        self.session.flush()

    def delete(self, product: Product) -> None:
        model = self._model(product.restaurant_id, product.id)
        if model is not None:
            self.session.delete(model)
            self.session.flush()
