"""One exception hierarchy: ``SolidPingError`` is the base of everything the SDK raises."""

from __future__ import annotations

from typing import Any

from solidping._generated.models import ValidationErrorField


class SolidPingError(Exception):
    """Base class of every error raised by the SDK."""


class APIConnectionError(SolidPingError):
    """The server could not be reached (DNS, refused or dropped connection...)."""


class APITimeoutError(APIConnectionError):
    """The server did not answer within ``timeout`` seconds."""


class APIError(SolidPingError):
    """The API answered with an error status, carrying the API error shape."""

    def __init__(
        self,
        status: int,
        code: str | None = None,
        title: str | None = None,
        detail: str | None = None,
        fields: list[ValidationErrorField] | None = None,
    ) -> None:
        self.status = status
        # The code is an open string: a code this SDK does not know is still kept as is.
        self.code = code
        self.title = title
        self.detail = detail
        self.fields = fields or []
        super().__init__(" - ".join(str(p) for p in (status, code, title, detail) if p))


class AuthenticationError(APIError):
    """401: missing, invalid or expired token."""


class PermissionDeniedError(APIError):
    """403: the token is valid but not allowed to do this."""


class NotFoundError(APIError):
    """404."""


class ValidationError(APIError):
    """400 or 422: the request was rejected, see ``fields``."""


class ConflictError(APIError):
    """409."""


class RateLimitError(APIError):
    """429, after the retries."""


_BY_STATUS: dict[int, type[APIError]] = {
    400: ValidationError,
    401: AuthenticationError,
    403: PermissionDeniedError,
    404: NotFoundError,
    409: ConflictError,
    422: ValidationError,
    429: RateLimitError,
}


def error_from_response(status: int, body: Any) -> APIError:
    """Map an error response to an exception by HTTP status, whatever the ``code`` is."""
    data = body if isinstance(body, dict) else {}
    fields = [
        ValidationErrorField.from_dict(f) for f in data.get("fields") or [] if isinstance(f, dict)
    ]
    detail = data.get("detail")
    if detail is None and body is not None and not isinstance(body, dict):
        detail = str(body)[:500]
    return _BY_STATUS.get(status, APIError)(
        status, data.get("code"), data.get("title"), detail, fields
    )
