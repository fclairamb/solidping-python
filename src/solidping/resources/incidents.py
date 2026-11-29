from __future__ import annotations

from collections.abc import Iterator
from typing import Any

from solidping._generated.models import IncidentDetail
from solidping.resources._base import Resource


class Incidents(Resource):
    def list(self, **query: Any) -> Iterator[IncidentDetail]:
        """Iterate the incidents. Query: ``state``, ``kind``, ``checkUid``, ``size``, ``order``."""
        return self._iter("listIncidents", **query)

    def get(self, id: str, **query: Any) -> IncidentDetail:
        return self._call("getIncident", id, query)

    def acknowledge(self, id: str, **body: Any) -> IncidentDetail:
        return self._call("acknowledgeIncident", id, body=body or None)

    def unacknowledge(self, id: str) -> IncidentDetail:
        return self._call("unacknowledgeIncident", id)

    def snooze(self, id: str, **body: Any) -> IncidentDetail:
        return self._call("snoozeIncident", id, body=body)

    def unsnooze(self, id: str) -> IncidentDetail:
        return self._call("unsnoozeIncident", id)

    def resolve(self, id: str, **body: Any) -> IncidentDetail:
        return self._call("resolveIncident", id, body=body or None)
