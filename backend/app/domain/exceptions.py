"""Domain exceptions.

Each exception carries a stable machine-readable ``code`` and a user-facing
message in Portuguese. The presentation layer maps exception types to HTTP status codes.
"""

from dataclasses import dataclass


@dataclass(slots=True)
class FieldError:
    field: str
    message: str


class DomainError(Exception):
    code: str = "domain_error"

    def __init__(self, message: str, *, code: str | None = None, errors: list[FieldError] | None = None):
        super().__init__(message)
        self.message = message
        if code:
            self.code = code
        self.errors: list[FieldError] = errors or []


class DomainValidationError(DomainError):
    """Input violates a business rule (HTTP 422)."""

    code = "validation_error"

    def __init__(self, message: str, *, field: str | None = None, code: str | None = None):
        errors = [FieldError(field, message)] if field else []
        super().__init__(message, code=code, errors=errors)
        self.field = field


class NotFoundError(DomainError):
    """Resource does not exist or belongs to another restaurant (HTTP 404)."""

    code = "not_found"


class ConflictError(DomainError):
    """Uniqueness or state conflict (HTTP 409)."""

    code = "conflict"


class BusinessRuleError(DomainError):
    """Operation not allowed in the current state (HTTP 409)."""

    code = "business_rule_violation"


class AuthenticationError(DomainError):
    """Missing, invalid, expired or revoked credentials (HTTP 401)."""

    code = "not_authenticated"


class PermissionDeniedError(DomainError):
    """Authenticated user lacks the required permission (HTTP 403)."""

    code = "permission_denied"


class TooManyAttemptsError(DomainError):
    """Login temporarily blocked (HTTP 429)."""

    code = "too_many_attempts"

    def __init__(self, message: str, *, retry_after_seconds: int):
        super().__init__(message)
        self.retry_after_seconds = retry_after_seconds


class ServiceUnavailableError(DomainError):
    """A dependency (e.g. object storage) is temporarily unavailable (HTTP 503)."""

    code = "service_unavailable"


class PayloadTooLargeError(DomainError):
    """Uploaded content exceeds the allowed size (HTTP 413)."""

    code = "payload_too_large"
