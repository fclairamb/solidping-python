from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from solidping._generated.models import Channel
from solidping.resources._base import Resource


class Channels(Resource):
    def list(self, **query: Any) -> Iterator[Channel]:
        return self._iter("listChannels", **query)

    def get(self, id: str, **query: Any) -> Channel:
        return self._call("getChannel", id, query)

    def create(self, **body: Any) -> Channel:
        return self._call("createChannel", body=body)

    def update(self, id: str, **body: Any) -> Channel:
        return self._call("updateChannel", id, body=body)

    def delete(self, id: str) -> None:
        self._call("deleteChannel", id)
