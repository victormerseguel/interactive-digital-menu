from uuid import UUID

from sqlalchemy import exists, select

from app.domain.auth import User
from app.infrastructure.orm import UserModel

from .base import SqlRepository, copy_to_model, to_entity, to_model


class SqlUserRepository(SqlRepository):
    def add(self, user: User) -> None:
        self.session.add(to_model(user, UserModel))
        self.session.flush()

    def get_by_id(self, user_id: UUID) -> User | None:
        model = self.session.get(UserModel, user_id)
        return to_entity(model, User) if model else None

    def get(self, restaurant_id: UUID, user_id: UUID) -> User | None:
        model = self.session.scalar(
            select(UserModel).where(UserModel.id == user_id, UserModel.restaurant_id == restaurant_id)
        )
        return to_entity(model, User) if model else None

    def get_by_email(self, email: str) -> User | None:
        model = self.session.scalar(select(UserModel).where(UserModel.email == email))
        return to_entity(model, User) if model else None

    def email_exists(self, email: str) -> bool:
        return bool(self.session.scalar(select(exists().where(UserModel.email == email))))

    def list(self, restaurant_id: UUID) -> list[User]:
        rows = self.session.scalars(
            select(UserModel).where(UserModel.restaurant_id == restaurant_id).order_by(UserModel.created_at)
        )
        return [to_entity(m, User) for m in rows]

    def update(self, user: User) -> None:
        model = self.session.scalar(
            select(UserModel).where(UserModel.id == user.id, UserModel.restaurant_id == user.restaurant_id)
        )
        if model is None:  # pragma: no cover
            raise LookupError("user not found")
        copy_to_model(user, model, exclude=frozenset({"id", "created_at", "restaurant_id"}))
        self.session.flush()
