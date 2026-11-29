"""Error mapping, against the server where it can be provoked and offline for the rest."""

from __future__ import annotations

import httpx
import pytest

import solidping
from solidping import SolidPing
from solidping._errors import error_from_response


def test_bad_token_is_authentication_error(server_url: str) -> None:
    with (
        SolidPing(url=server_url, org="test", token="pat_nope") as bad,
        pytest.raises(solidping.AuthenticationError) as e,
    ):
        list(bad.checks.list())
    assert e.value.status == 401
    assert e.value.code == "INVALID_TOKEN"


def test_not_found(sp: SolidPing) -> None:
    with pytest.raises(solidping.NotFoundError) as e:
        sp.checks.get("missing")
    assert e.value.status == 404
    assert e.value.code == "CHECK_NOT_FOUND"
    assert e.value.title == "Check not found"
    assert isinstance(e.value, solidping.APIError)
    assert isinstance(e.value, solidping.SolidPingError)


def test_invalid_body_is_validation_error_with_fields(sp: SolidPing) -> None:
    with pytest.raises(solidping.ValidationError) as e:
        sp.checks.create()
    assert e.value.code == "VALIDATION_ERROR"
    assert [f.name for f in e.value.fields] == ["config"]
    assert e.value.fields[0].message


def test_unknown_error_code_still_maps_by_status() -> None:
    err = error_from_response(404, {"title": "Gone", "code": "SOMETHING_FROM_THE_FUTURE"})
    assert isinstance(err, solidping.NotFoundError)
    assert err.code == "SOMETHING_FROM_THE_FUTURE"
    assert type(error_from_response(418, {"code": "TEAPOT"})) is solidping.APIError


@pytest.mark.parametrize(
    ("status", "cls"),
    [
        (400, solidping.ValidationError),
        (401, solidping.AuthenticationError),
        (403, solidping.PermissionDeniedError),
        (404, solidping.NotFoundError),
        (409, solidping.ConflictError),
        (422, solidping.ValidationError),
        (429, solidping.RateLimitError),
        (500, solidping.APIError),
    ],
)
def test_status_mapping(status: int, cls: type[solidping.APIError]) -> None:
    err = error_from_response(status, {"title": "t"})
    assert type(err) is cls
    assert err.status == status


def test_non_json_error_body() -> None:
    err = error_from_response(502, "<html>Bad gateway</html>")
    assert err.status == 502
    assert "Bad gateway" in err.detail


def test_timeout_is_a_connection_error() -> None:
    assert issubclass(solidping.APITimeoutError, solidping.APIConnectionError)
    assert issubclass(solidping.APIConnectionError, solidping.SolidPingError)
    assert not issubclass(solidping.APIConnectionError, solidping.APIError)


def test_timeout_raises_api_timeout_error(monkeypatch: pytest.MonkeyPatch) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("slow", request=request)

    sp = _client_with(monkeypatch, handler, max_retries=0)
    with pytest.raises(solidping.APITimeoutError):
        sp.request("GET", "/x")


def _client_with(monkeypatch: pytest.MonkeyPatch, handler, **kwargs) -> SolidPing:
    real = httpx.Client
    monkeypatch.setattr(
        "solidping._client.httpx.Client",
        lambda **kw: real(transport=httpx.MockTransport(handler), **kw),
    )
    return SolidPing(url="http://sp.test", org="acme", token="secret", **kwargs)
