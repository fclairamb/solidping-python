from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from solidping._generated.models import StatusPage
from solidping.resources._base import Resource


class StatusPages(Resource):
    def list(self, **query: Any) -> Iterator[StatusPage]:
        return self._iter("listStatusPages", **query)

    def get(self, id: str, **query: Any) -> StatusPage:
        return self._call("getStatusPage", id, query)

    def create(self, **body: Any) -> StatusPage:
        return self._call("createStatusPage", body=body)

    def update(self, id: str, **body: Any) -> StatusPage:
        return self._call("updateStatusPage", id, body=body)

    def delete(self, id: str) -> None:
        self._call("deleteStatusPage", id)
