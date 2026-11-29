"""The README samples, extracted and run unchanged against the test-mode server."""

from __future__ import annotations

import re
from pathlib import Path

import httpx
import pytest

from tests.conftest import TEST_ORG

README = Path(__file__).parent.parent / "README.md"


def readme_python_blocks() -> list[str]:
    return re.findall(r"```python\n(.*?)```", README.read_text(encoding="utf-8"), re.DOTALL)


class RedirectToTestServer(httpx.BaseTransport):
    """Send the explicit-configuration samples (url ``solidping.acme.com``, org ``acme``, token
    ``...``) to the test server, with its seeded organization and a real token. The sample code
    itself is not modified."""

    def __init__(self, server_url: str, token: str) -> None:
        self.target = httpx.URL(server_url)
        self.token = token
        self.inner = httpx.HTTPTransport()

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        request.url = request.url.copy_with(
            scheme=self.target.scheme, host=self.target.host, port=self.target.port
        )
        request.url = request.url.copy_with(
            raw_path=request.url.raw_path.replace(b"/orgs/acme/", f"/orgs/{TEST_ORG}/".encode())
        )
        if request.headers["Authorization"] == "Bearer ...":
            request.headers["Authorization"] = f"Bearer {self.token}"
        return self.inner.handle_request(request)


def test_readme_has_the_three_samples() -> None:
    blocks = readme_python_blocks()
    assert len(blocks) == 3
    assert "SolidPing()" in blocks[0]
    assert "NotFoundError" in blocks[1]
    assert 'request("GET"' in blocks[2]


def test_readme_samples_run_unchanged(
    server_url: str, token: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("SOLIDPING_URL", server_url)
    monkeypatch.setenv("SOLIDPING_ORG", TEST_ORG)
    monkeypatch.setenv("SOLIDPING_TOKEN", token)
    real_client = httpx.Client

    def client_through_redirect(**kwargs: object) -> httpx.Client:
        return real_client(transport=RedirectToTestServer(server_url, token), **kwargs)

    namespace: dict[str, object] = {}
    first, explicit, regions = readme_python_blocks()

    # Quickstart: the configuration comes from the environment, nothing is redirected.
    exec(first, namespace)
    out = capsys.readouterr().out
    assert "http-acme-com" in out
    check = namespace["check"]
    assert check is not None

    # Explicit configuration and errors, then the escape hatch: both name the host
    # solidping.acme.com and the org acme, which the redirect maps to the test server.
    monkeypatch.setattr("solidping._client.httpx.Client", client_through_redirect)
    exec(explicit, namespace)
    assert "no such check" in capsys.readouterr().out
    exec(regions, namespace)
    assert namespace["regions"]["data"]

    sp = namespace["sp"]
    for created in sp.checks.list():
        if created.slug == "http-acme-com":
            sp.checks.delete(created.uid)
