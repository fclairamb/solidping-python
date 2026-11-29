"""Fixtures: a SolidPing server in test mode (``make test-server``) and a token for it.

The server seeds the organization ``test`` and the user ``test@test.com`` (password ``test``);
the tests log in once and create a personal access token, which is what the SDK authenticates
with. ``SOLIDPING_TEST_URL`` (default ``http://localhost:4000``) is where the server listens.
Without a server, the tests that need one are skipped, unless ``SOLIDPING_TEST_REQUIRED`` is set
(CI does) in which case they fail.
"""

from __future__ import annotations

import os
import uuid
from collections.abc import Iterator

import httpx
import pytest

from solidping import SolidPing

TEST_ORG = "test"


@pytest.fixture(scope="session")
def server_url() -> str:
    url = os.environ.get("SOLIDPING_TEST_URL", "http://localhost:4000").rstrip("/")
    try:
        httpx.get(f"{url}/api/mgmt/health", timeout=5).raise_for_status()
    except httpx.HTTPError as e:
        message = f"no SolidPing test server at {url} (run `make test-server`): {e}"
        if os.environ.get("SOLIDPING_TEST_REQUIRED"):
            pytest.fail(message)
        pytest.skip(message)
    return url


@pytest.fixture(scope="session")
def token(server_url: str) -> str:
    login = httpx.post(
        f"{server_url}/api/v1/auth/login",
        json={"org": TEST_ORG, "email": "test@test.com", "password": "test"},
    )
    login.raise_for_status()
    created = httpx.post(
        f"{server_url}/api/v1/orgs/{TEST_ORG}/tokens",
        json={"name": f"sdk-tests-{uuid.uuid4().hex[:8]}"},
        headers={"Authorization": f"Bearer {login.json()['accessToken']}"},
    )
    created.raise_for_status()
    return created.json()["token"]


@pytest.fixture
def sp(server_url: str, token: str) -> Iterator[SolidPing]:
    with SolidPing(url=server_url, org=TEST_ORG, token=token) as client:
        yield client


@pytest.fixture
def name() -> str:
    """A unique name, so tests do not collide on a shared server."""
    return f"sdk-test-{uuid.uuid4().hex[:10]}"
