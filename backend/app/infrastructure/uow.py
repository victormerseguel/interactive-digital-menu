"""SQLAlchemy Unit of Work: one session and transaction per use case."""

from types import TracebackType
from typing import Self

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from app.domain.exceptions import ConflictError

from .repositories.categories import SqlCategoryRepository
from .repositories.media import SqlMediaRepository
from .repositories.products import SqlProductRepository
from .repositories.publications import SqlPublicationRepository
from .repositories.restaurants import SqlRestaurantRepository
from .repositories.security import SqlLoginAttemptRepository, SqlRevokedTokenRepository
from .repositories.users import SqlUserRepository


class SqlAlchemyUnitOfWork:
    def __init__(self, session_factory: sessionmaker[Session]):
        self._session_factory = session_factory
        self._session: Session | None = None
        self._depth = 0

    def __enter__(self) -> Self:
        if self._depth == 0:
            self._session = self._session_factory()
            self.restaurants = SqlRestaurantRepository(self._session)
            self.users = SqlUserRepository(self._session)
            self.login_attempts = SqlLoginAttemptRepository(self._session)
            self.revoked_tokens = SqlRevokedTokenRepository(self._session)
            self.categories = SqlCategoryRepository(self._session)
            self.products = SqlProductRepository(self._session)
            self.media = SqlMediaRepository(self._session)
            self.publications = SqlPublicationRepository(self._session)
        self._depth += 1
        return self

    def __exit__(
        self, exc_type: type[BaseException] | None, exc: BaseException | None, tb: TracebackType | None
    ) -> None:
        self._depth -= 1
        if self._depth == 0 and self._session is not None:
            try:
                self._session.rollback()  # no-op after commit; discards anything uncommitted
            finally:
                self._session.close()
                self._session = None
        if isinstance(exc, IntegrityError):
            # Race conditions that slipped past application checks surface as a conflict.
            raise ConflictError("Operação conflita com dados existentes.", code="integrity_conflict") from exc

    @property
    def session(self) -> Session:
        if self._session is None:
            raise RuntimeError("Unit of work is not active")
        return self._session

    def commit(self) -> None:
        self.session.commit()

    def rollback(self) -> None:
        self.session.rollback()
