from datetime import UTC, datetime, timedelta

import pytest

from app.domain.auth import (
    LOCKOUT_DURATION,
    Permission,
    Role,
    ensure_permission,
    has_permission,
    lockout_remaining,
    normalize_email,
    validate_password,
)
from app.domain.exceptions import DomainValidationError, PermissionDeniedError

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=UTC)

# Approved matrix: (permission, owner, manager, editor)
MATRIX = [
    (Permission.VIEW_DASHBOARD, True, True, True),
    (Permission.EDIT_RESTAURANT, True, True, False),
    (Permission.ADMINISTER_RESTAURANT, True, False, False),
    (Permission.MANAGE_USERS, True, False, False),
    (Permission.MANAGE_CATEGORIES, True, True, False),
    (Permission.MANAGE_PRODUCTS, True, True, False),
    (Permission.CHANGE_AVAILABILITY, True, True, True),
    (Permission.UPLOAD_MEDIA, True, True, True),
    (Permission.DELETE_MEDIA, True, True, False),
    (Permission.MANAGE_PUBLICATIONS, True, True, True),
    (Permission.PUBLISH_PUBLICATIONS, True, True, True),
    (Permission.DELETE_PUBLICATIONS, True, True, False),
]


@pytest.mark.parametrize(("permission", "owner", "manager", "editor"), MATRIX)
def test_permission_matrix(permission, owner, manager, editor):
    assert has_permission(Role.OWNER, permission) is owner
    assert has_permission(Role.MANAGER, permission) is manager
    assert has_permission(Role.EDITOR, permission) is editor


def test_matrix_covers_every_permission():
    assert {row[0] for row in MATRIX} == set(Permission)


def test_ensure_permission_raises_for_missing_permission():
    with pytest.raises(PermissionDeniedError):
        ensure_permission(Role.EDITOR, Permission.MANAGE_PRODUCTS)
    ensure_permission(Role.MANAGER, Permission.MANAGE_PRODUCTS)


@pytest.mark.parametrize(
    ("raw", "expected"), [("  Ana@Example.COM ", "ana@example.com"), ("x@y.pt", "x@y.pt")]
)
def test_normalize_email(raw, expected):
    assert normalize_email(raw) == expected


@pytest.mark.parametrize("raw", ["", "no-at-sign", "a@b", "a b@c.pt", "a@" + "b" * 260 + ".pt"])
def test_normalize_email_rejects_invalid(raw):
    with pytest.raises(DomainValidationError):
        normalize_email(raw)


def test_password_minimum_length_is_12():
    with pytest.raises(DomainValidationError, match="12"):
        validate_password("a" * 11)
    validate_password("a" * 12)


@pytest.mark.parametrize("password", [" " * 20, "x" * 129])
def test_password_rejects_blank_and_too_long(password):
    with pytest.raises(DomainValidationError):
        validate_password(password)


def test_password_cannot_equal_email():
    with pytest.raises(DomainValidationError):
        validate_password("owner@mangaba.pt", email="Owner@Mangaba.pt")


class TestLockout:
    def test_allows_below_threshold(self):
        failures = [NOW - timedelta(minutes=i) for i in range(4)]
        assert lockout_remaining(failures, NOW) is None

    def test_locks_after_five_failures_for_fifteen_minutes(self):
        failures = [NOW - timedelta(minutes=i) for i in range(5)]
        assert lockout_remaining(failures, NOW) == LOCKOUT_DURATION

    def test_lock_expires_fifteen_minutes_after_last_failure(self):
        last = NOW - timedelta(minutes=10)
        failures = [last - timedelta(seconds=i) for i in range(5)]
        assert lockout_remaining(failures, NOW) == timedelta(minutes=5)
        assert lockout_remaining(failures, last + LOCKOUT_DURATION) is None

    def test_failures_spread_over_more_than_window_do_not_lock(self):
        failures = [NOW - timedelta(minutes=4 * i) for i in range(5)]  # 16 minutes apart overall
        assert lockout_remaining(failures, NOW) is None

    def test_custom_threshold(self):
        failures = [NOW - timedelta(seconds=i) for i in range(30)]
        assert lockout_remaining(failures, NOW, threshold=30) is not None
        assert lockout_remaining(failures[:29], NOW, threshold=30) is None
