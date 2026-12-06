"""Repositories for login throttling and session revocation."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import delete, exists, func, select
from sqlalchemy.dialects.postgresql import insert

from app.infrastructure.orm import LoginAttemptModel, RevokedTokenModel

from .base import SqlRepository


class SqlLoginAttemptRepository(SqlRepository):
    def record(self, *, email: str, ip_address: str, succeeded: bool, at: datetime) -> None:
        self.session.add(
            LoginAttemptModel(email=email, ip_address=ip_address, succeeded=succeeded, attempted_at=at)
        )
        self.session.flush()

    def account_failures(self, *, email: str, ip_address: str, since: datetime) -> list[datetime]:
        last_success = (
            select(func.max(LoginAttemptModel.attempted_at))
            .where(
                LoginAttemptModel.email == email,
                LoginAttemptModel.ip_address == ip_address,
                LoginAttemptModel.succeeded.is_(True),
            )
            .scalar_subquery()
        )
        stmt = select(LoginAttemptModel.attempted_at).where(
            LoginAttemptModel.email == email,
            LoginAttemptModel.ip_address == ip_address,
            LoginAttemptModel.succeeded.is_(False),
            LoginAttemptModel.attempted_at > since,
            LoginAttemptModel.attempted_at > func.coalesce(last_success, since),
        )
        return list(self.session.scalars(stmt))

    def account_wide_failures(self, *, email: str, since: datetime) -> list[datetime]:
        last_success = (
            select(func.max(LoginAttemptModel.attempted_at))
            .where(LoginAttemptModel.email == email, LoginAttemptModel.succeeded.is_(True))
            .scalar_subquery()
        )
        stmt = select(LoginAttemptModel.attempted_at).where(
            LoginAttemptModel.email == email,
            LoginAttemptModel.succeeded.is_(False),
            LoginAttemptModel.attempted_at > since,
            LoginAttemptModel.attempted_at > func.coalesce(last_success, since),
        )
        return list(self.session.scalars(stmt))

    def ip_failures(self, *, ip_address: str, since: datetime) -> list[datetime]:
        stmt = select(LoginAttemptModel.attempted_at).where(
            LoginAttemptModel.ip_address == ip_address,
            LoginAttemptModel.succeeded.is_(False),
            LoginAttemptModel.attempted_at > since,
        )
        return list(self.session.scalars(stmt))

    def purge_before(self, moment: datetime) -> None:
        self.session.execute(delete(LoginAttemptModel).where(LoginAttemptModel.attempted_at < moment))


class SqlRevokedTokenRepository(SqlRepository):
    def revoke(self, *, jti: UUID, expires_at: datetime) -> None:
        stmt = insert(RevokedTokenModel).values(jti=jti, expires_at=expires_at).on_conflict_do_nothing()
        self.session.execute(stmt)

    def is_revoked(self, jti: UUID) -> bool:
        return bool(self.session.scalar(select(exists().where(RevokedTokenModel.jti == jti))))

    def purge_expired(self, now: datetime) -> None:
        self.session.execute(delete(RevokedTokenModel).where(RevokedTokenModel.expires_at < now))
