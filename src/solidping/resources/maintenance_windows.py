from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from solidping._generated.models import MaintenanceWindow
from solidping.resources._base import Resource


class MaintenanceWindows(Resource):
    def list(self, **query: Any) -> Iterator[MaintenanceWindow]:
        return self._iter("listMaintenanceWindows", **query)

    def get(self, id: str, **query: Any) -> MaintenanceWindow:
        return self._call("getMaintenanceWindow", id, query)

    def create(self, **body: Any) -> MaintenanceWindow:
        return self._call("createMaintenanceWindow", body=body)

    def update(self, id: str, **body: Any) -> MaintenanceWindow:
        return self._call("updateMaintenanceWindow", id, body=body)

    def delete(self, id: str) -> None:
        self._call("deleteMaintenanceWindow", id)
