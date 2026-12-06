from uuid import UUID

from sqlalchemy import exists, func, select

from app.application.ports import DashboardStats
from app.domain.restaurants import Restaurant
from app.infrastructure.orm import CategoryModel, ProductModel, PublicationModel, RestaurantModel

from .base import SqlRepository, copy_to_model, to_entity, to_model


class SqlRestaurantRepository(SqlRepository):
    def add(self, restaurant: Restaurant) -> None:
        self.session.add(to_model(restaurant, RestaurantModel))
        self.session.flush()

    def get(self, restaurant_id: UUID) -> Restaurant | None:
        model = self.session.get(RestaurantModel, restaurant_id)
        return to_entity(model, Restaurant) if model else None

    def get_by_slug(self, slug: str) -> Restaurant | None:
        model = self.session.scalar(select(RestaurantModel).where(RestaurantModel.slug == slug))
        return to_entity(model, Restaurant) if model else None

    def slug_exists(self, slug: str) -> bool:
        return bool(self.session.scalar(select(exists().where(RestaurantModel.slug == slug))))

    def update(self, restaurant: Restaurant) -> None:
        model = self.session.get(RestaurantModel, restaurant.id)
        if model is None:  # pragma: no cover
            raise LookupError("restaurant not found")
        copy_to_model(restaurant, model)
        self.session.flush()

    def stats(self, restaurant_id: UUID) -> DashboardStats:
        def count(model, *conditions) -> int:
            stmt = (
                select(func.count())
                .select_from(model)
                .where(model.restaurant_id == restaurant_id, *conditions)
            )
            return int(self.session.scalar(stmt) or 0)

        return DashboardStats(
            categories=count(CategoryModel),
            active_categories=count(CategoryModel, CategoryModel.is_active.is_(True)),
            products=count(ProductModel),
            active_products=count(ProductModel, ProductModel.is_active.is_(True)),
            unavailable_products=count(ProductModel, ProductModel.is_available.is_(False)),
            publications=count(PublicationModel),
            active_publications=count(PublicationModel, PublicationModel.is_active.is_(True)),
        )
