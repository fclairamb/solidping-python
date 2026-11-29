"""``SOLIDPING_LOG=debug`` logs requests and never the token."""

from __future__ import annotations

import logging

import httpx
import pytest

from solidping import SolidPing
from solidping._generated.operations import OPERATIONS
from solidping._operation import Operation


def test_debug_logs_requests_and_not_the_token(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    monkeypatch.setenv("SOLIDPING_LOG", "debug")
    real = httpx.Client
    monkeypatch.setattr(
        "solidping._client.httpx.Client",
        lambda **kw: real(
            transport=httpx.MockTransport(lambda r: httpx.Response(200, json={})), **kw
        ),
    )
    with caplog.at_level(logging.DEBUG, logger="solidping"):
        SolidPing(url="http://sp.test", org="acme", token="s3cr3t-token").request(
            "GET", "/api/v1/orgs/acme/checks"
        )
    text = caplog.text
    assert "GET /api/v1/orgs/acme/checks -> 200" in text
    assert "s3cr3t-token" not in text


def test_no_logging_without_the_variable(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    monkeypatch.delenv("SOLIDPING_LOG", raising=False)
    logging.getLogger("solidping").setLevel(logging.NOTSET)
    real = httpx.Client
    monkeypatch.setattr(
        "solidping._client.httpx.Client",
        lambda **kw: real(
            transport=httpx.MockTransport(lambda r: httpx.Response(200, json={})), **kw
        ),
    )
    SolidPing(url="http://sp.test", org="acme", token="t").request("GET", "/x")
    assert "-> 200" not in caplog.text


def test_every_operation_used_by_the_resources_exists() -> None:
    import re
    from pathlib import Path

    src = Path(__file__).parent.parent / "src" / "solidping" / "resources"
    used = set()
    for path in src.glob("*.py"):
        used |= set(re.findall(r'_(?:call|iter)\("(\w+)"', path.read_text()))
    assert len(used) > 20
    assert used <= OPERATIONS.keys()
    assert isinstance(OPERATIONS["listChecks"], Operation)
