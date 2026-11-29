"""Metadata of an API operation, filled in by the generated ``_generated/operations.py``."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Operation:
    operation_id: str
    method: str
    # Path template, with ``{org}`` and the other path parameters.
    path: str
    path_params: tuple[str, ...] = ()
    query_params: tuple[str, ...] = ()
    request_model: str | None = None
    # Model of the successful response; ``None`` when there is no body (204).
    response_model: str | None = None
    # For a list operation, the model of the items of ``data``.
    item_model: str | None = None
