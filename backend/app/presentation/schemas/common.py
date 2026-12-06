"""Base schema classes and helpers shared by request/response models."""

from collections.abc import Callable
from typing import Annotated, Any

from pydantic import BaseModel, ConfigDict, StringConstraints

from app.domain.auth import PASSWORD_MAX_LENGTH, PASSWORD_MIN_LENGTH
from app.domain.exceptions import DomainValidationError

# Passwords are never stripped: whitespace is a legitimate part of a password.
Password = Annotated[
    str,
    StringConstraints(strip_whitespace=False, min_length=PASSWORD_MIN_LENGTH, max_length=PASSWORD_MAX_LENGTH),
]
LoginPassword = Annotated[
    str, StringConstraints(strip_whitespace=False, min_length=1, max_length=PASSWORD_MAX_LENGTH)
]


class RequestModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ResponseModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


def domain_check[T](func: Callable[..., T], *args: Any, **kwargs: Any) -> T:
    """Runs a domain validator inside a Pydantic validator, converting the error type."""
    try:
        return func(*args, **kwargs)
    except DomainValidationError as exc:
        raise ValueError(exc.message) from None


class ErrorDetail(BaseModel):
    field: str
    message: str


class ErrorContent(BaseModel):
    code: str
    message: str
    details: list[ErrorDetail]


class ErrorResponse(BaseModel):
    error: ErrorContent


ERROR_RESPONSES: dict[int | str, dict[str, Any]] = {
    code: {"model": ErrorResponse} for code in (401, 403, 404, 409, 422)
}
