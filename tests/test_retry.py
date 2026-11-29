"""Retry policy, with an ``httpx.MockTransport``: a real server cannot be made to fail on demand."""

from __future__ import annotations

import httpx
import pytest

import solidping
from solidping import SolidPing, _retry


@pytest.fixture
def sleeps(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    recorded: list[float] = []
    monkeypatch.setattr(_retry, "sleep", recorded.append)
    return recorded


def make_client(monkeypatch: pytest.MonkeyPatch, handler, **kwargs) -> SolidPing:
    real = httpx.Client
    monkeypatch.setattr(
        "solidping._client.httpx.Client",
        lambda **kw: real(transport=httpx.MockTransport(handler), **kw),
    )
    return SolidPing(url="http://sp.test", org="acme", token="secret", **kwargs)


class Sequence:
    """A handler answering with the given responses in turn, counting the calls."""

    def __init__(self, *responses: httpx.Response | Exception) -> None:
        self.responses = list(responses)
        self.calls = 0

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.calls += 1
        item = self.responses[min(self.calls, len(self.responses)) - 1]
        if isinstance(item, Exception):
            raise item
        return item


def test_503_then_200_is_retried(monkeypatch: pytest.MonkeyPatch, sleeps: list[float]) -> None:
    handler = Sequence(httpx.Response(503), httpx.Response(200, json={"ok": True}))
    sp = make_client(monkeypatch, handler)
    assert sp.request("GET", "/x") == {"ok": True}
    assert handler.calls == 2
    assert len(sleeps) == 1


def test_default_is_two_retries(monkeypatch: pytest.MonkeyPatch, sleeps: list[float]) -> None:
    handler = Sequence(httpx.Response(500, json={"title": "boom"}))
    sp = make_client(monkeypatch, handler)
    with pytest.raises(solidping.APIError) as e:
        sp.request("GET", "/x")
    assert e.value.status == 500
    assert handler.calls == 3
    assert sleeps[0] < sleeps[1] * 2  # backoff grows, with jitter


def test_post_on_503_is_not_retried(monkeypatch: pytest.MonkeyPatch, sleeps: list[float]) -> None:
    handler = Sequence(httpx.Response(503), httpx.Response(200, json={}))
    sp = make_client(monkeypatch, handler)
    with pytest.raises(solidping.APIError):
        sp.request("POST", "/x", body={})
    assert handler.calls == 1
    assert sleeps == []


def test_post_on_429_is_retried(monkeypatch: pytest.MonkeyPatch, sleeps: list[float]) -> None:
    handler = Sequence(
        httpx.Response(429, headers={"Retry-After": "3"}), httpx.Response(201, json={"uid": "u"})
    )
    sp = make_client(monkeypatch, handler)
    assert sp.request("POST", "/x", body={}) == {"uid": "u"}
    assert handler.calls == 2


def test_429_waits_for_retry_after(monkeypatch: pytest.MonkeyPatch, sleeps: list[float]) -> None:
    handler = Sequence(
        httpx.Response(429, headers={"Retry-After": "7"}), httpx.Response(200, json={})
    )
    sp = make_client(monkeypatch, handler)
    sp.request("GET", "/x")
    assert sleeps == [7.0]


def test_429_after_the_retries_is_rate_limit_error(
    monkeypatch: pytest.MonkeyPatch, sleeps: list[float]
) -> None:
    handler = Sequence(httpx.Response(429, json={"title": "slow down"}))
    sp = make_client(monkeypatch, handler)
    with pytest.raises(solidping.RateLimitError):
        sp.request("GET", "/x")
    assert handler.calls == 3


def test_max_retries_zero_makes_one_call(
    monkeypatch: pytest.MonkeyPatch, sleeps: list[float]
) -> None:
    handler = Sequence(httpx.Response(503))
    sp = make_client(monkeypatch, handler, max_retries=0)
    with pytest.raises(solidping.APIError):
        sp.request("GET", "/x")
    assert handler.calls == 1
    assert sleeps == []


def test_connection_error_after_the_retries(
    monkeypatch: pytest.MonkeyPatch, sleeps: list[float]
) -> None:
    handler = Sequence(httpx.ConnectError("refused"))
    sp = make_client(monkeypatch, handler)
    with pytest.raises(solidping.APIConnectionError):
        sp.request("GET", "/x")
    assert handler.calls == 3


def test_client_errors_are_not_retried(
    monkeypatch: pytest.MonkeyPatch, sleeps: list[float]
) -> None:
    handler = Sequence(httpx.Response(404, json={"code": "NOT_FOUND"}))
    sp = make_client(monkeypatch, handler)
    with pytest.raises(solidping.NotFoundError):
        sp.request("GET", "/x")
    assert handler.calls == 1


def test_headers_and_user_agent(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json={})

    sp = make_client(monkeypatch, handler)
    sp.request("GET", "/api/v1/x", params={"a": True, "b": ["c", "d"], "e": None})
    request = seen[0]
    assert request.headers["Authorization"] == "Bearer secret"
    assert request.headers["User-Agent"].startswith("solidping-python/")
    assert request.url.params["a"] == "true"
    assert request.url.params["b"] == "c,d"
    assert "e" not in request.url.params
