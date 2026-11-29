"""The client: configuration, one ``httpx.Client``, auth, retries and error mapping."""

from __future__ import annotations

import logging
import os
import time
from importlib import metadata
from typing import Any, Self
from urllib.parse import quote

import httpx

from solidping._errors import (
    APIConnectionError,
    APITimeoutError,
    SolidPingError,
    error_from_response,
)
from solidping._generated.operations import OPERATIONS
from solidping._retry import send_with_retries
from solidping.resources.channels import Channels
from solidping.resources.checks import Checks
from solidping.resources.incidents import Incidents
from solidping.resources.maintenance_windows import MaintenanceWindows
from solidping.resources.status_pages import StatusPages

DEFAULT_URL = "https://solidping.io"
logger = logging.getLogger("solidping")


def _version() -> str:
    try:
        return metadata.version("solidping")
    except metadata.PackageNotFoundError:  # pragma: no cover - not installed
        return "0.0.0"


def _setup_logging() -> None:
    """``SOLIDPING_LOG=debug`` logs every request and response status to stderr."""
    if os.environ.get("SOLIDPING_LOG", "").lower() != "debug":
        return
    logger.setLevel(logging.DEBUG)
    if not any(getattr(h, "_solidping", False) for h in logger.handlers):
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(asctime)s %(name)s %(message)s"))
        handler._solidping = True  # type: ignore[attr-defined]
        logger.addHandler(handler)


class SolidPing:
    """Client of the SolidPing API for one organization.

    ``url``, ``org`` and ``token`` fall back to ``SOLIDPING_URL`` (default
    ``https://solidping.io``), ``SOLIDPING_ORG`` and ``SOLIDPING_TOKEN``. ``timeout`` is in seconds
    and ``max_retries`` is the number of retries after the first attempt (0 disables them).
    """

    def __init__(
        self,
        url: str | None = None,
        org: str | None = None,
        token: str | None = None,
        timeout: float = 30,
        max_retries: int = 2,
    ) -> None:
        self.url = (url or os.environ.get("SOLIDPING_URL") or DEFAULT_URL).rstrip("/")
        self.org = org or os.environ.get("SOLIDPING_ORG")
        token = token or os.environ.get("SOLIDPING_TOKEN")
        if not self.org:
            raise SolidPingError("org is required: pass org= or set SOLIDPING_ORG")
        if not token:
            raise SolidPingError("token is required: pass token= or set SOLIDPING_TOKEN")
        self.timeout = timeout
        self.max_retries = max(0, max_retries)
        _setup_logging()
        self._http = httpx.Client(
            timeout=timeout,
            headers={
                "Authorization": f"Bearer {token}",
                "User-Agent": f"solidping-python/{_version()}",
                "Accept": "application/json",
            },
        )
        self.checks = Checks(self)
        self.incidents = Incidents(self)
        self.status_pages = StatusPages(self)
        self.maintenance_windows = MaintenanceWindows(self)
        self.channels = Channels(self)

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def close(self) -> None:
        self._http.close()

    def request(
        self,
        method: str,
        path: str,
        body: Any = None,
        params: dict[str, Any] | None = None,
    ) -> Any:
        """Call any endpoint with the same auth, retries and errors; return the decoded JSON.

        ``path`` is relative to the server URL (``/api/v1/orgs/acme/regions``). The result is
        ``None`` when the response has no body.
        """
        method = method.upper()
        url = self.url + (path if path.startswith("/") else "/" + path)
        query = {k: _query_value(v) for k, v in (params or {}).items() if v is not None}

        def send() -> httpx.Response:
            started = time.monotonic()
            response = self._http.request(method, url, json=body, params=query or None)
            logger.debug(
                "%s %s -> %s (%.0f ms)",
                method,
                path,
                response.status_code,
                (time.monotonic() - started) * 1000,
            )
            return response

        def on_retry(attempt: int, reason: str) -> None:
            logger.debug(
                "%s %s: %s, retry %d/%d", method, path, reason, attempt + 1, self.max_retries
            )

        try:
            response = send_with_retries(send, method, self.max_retries, on_retry)
        except httpx.TimeoutException as e:
            logger.debug("%s %s: timeout", method, path)
            raise APITimeoutError(f"{method} {path}: timed out after {self.timeout}s") from e
        except httpx.TransportError as e:
            logger.debug("%s %s: connection error", method, path)
            raise APIConnectionError(f"{method} {path}: {e}") from e

        data = _decode(response)
        if response.status_code >= 400:
            raise error_from_response(response.status_code, data)
        return data

    def _call(
        self,
        operation_id: str,
        path_args: dict[str, str] | None = None,
        params: dict[str, Any] | None = None,
        body: Any = None,
    ) -> Any:
        """Call an operation of the generated table, injecting the organization."""
        op = OPERATIONS[operation_id]
        args = {"org": self.org, **(path_args or {})}
        path = op.path.format(**{k: quote(str(v), safe="") for k, v in args.items()})
        return self.request(op.method, path, body=body, params=params)


def _query_value(value: Any) -> Any:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, list | tuple):
        return ",".join(str(v) for v in value)
    return value


def _decode(response: httpx.Response) -> Any:
    if not response.content:
        return None
    try:
        return response.json()
    except ValueError:
        return response.text
