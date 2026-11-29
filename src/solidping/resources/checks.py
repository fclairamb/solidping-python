from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from solidping._generated.models import Check, CheckListItem, RunNowResponse
from solidping.resources._base import Resource


class Checks(Resource):
    def list(self, **query: Any) -> Iterator[CheckListItem]:
        """Iterate the checks. Query: ``status``, ``labels``, ``with``, ``internal``, ``sort``."""
        return self._iter("listChecks", **query)

    def get(self, id: str, **query: Any) -> Check:
        """One check, by uid or slug."""
        return self._call("getCheck", id, query)

    def create(self, **body: Any) -> Check:
        return self._call("createCheck", body=body)

    def upsert(self, slug: str, **body: Any) -> Check:
        """Create the check with this slug, or replace it if it exists."""
        return self._call("upsertCheck", slug, body=body)

    def update(self, id: str, **body: Any) -> Check:
        return self._call("updateCheck", id, body=body)

    def delete(self, id: str) -> None:
        self._call("deleteCheck", id)

    def run_now(self, id: str) -> RunNowResponse:
        """Ask for an immediate run of the check."""
        return self._call("runCheckNow", id)
