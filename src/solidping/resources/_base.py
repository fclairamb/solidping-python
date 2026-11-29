"""Shared plumbing of the resources: one attribute of the client per API resource.

Operation ids come from the generated table (``_generated/operations.py``), which also says which
model a response is wrapped in, so a spec bump that renames an operation fails loudly (a test
checks that every id used here exists).
"""

from __future__ import annotations

from collections.abc import Iterator
from typing import TYPE_CHECKING, Any

from solidping._generated import models
from solidping._generated.operations import OPERATIONS
from solidping._model import Model
from solidping._pagination import paginate

if TYPE_CHECKING:
    from solidping._client import SolidPing


def wrap(model_name: str | None, data: Any) -> Any:
    """Wrap a decoded response in its generated model (the raw value if there is none)."""
    if model_name is None or not isinstance(data, dict):
        return data
    return getattr(models, model_name).from_dict(data)


class Resource:
    def __init__(self, client: SolidPing) -> None:
        self._client = client

    def _call(
        self,
        operation_id: str,
        id: str | None = None,
        params: dict[str, Any] | None = None,
        body: dict[str, Any] | None = None,
    ) -> Any:
        """Call one operation; ``id`` fills the path parameter that follows the org."""
        op = OPERATIONS[operation_id]
        path_args = {}
        if id is not None:
            path_args[next(p for p in op.path_params if p != "org")] = id
        data = self._client._call(operation_id, path_args, params, body)
        return wrap(op.response_model, data)

    def _iter(self, operation_id: str, **query: Any) -> Iterator[Model]:
        """Iterate a list operation, following the pagination cursor."""
        item_model = OPERATIONS[operation_id].item_model

        def fetch(q: dict[str, Any]) -> dict[str, Any]:
            return self._client._call(operation_id, None, q) or {}

        for item in paginate(fetch, query):
            yield wrap(item_model, item)
