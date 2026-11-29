"""Iteration over a paginated list."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from typing import Any


def paginate(
    fetch: Callable[[dict[str, Any]], dict[str, Any]],
    query: dict[str, Any],
) -> Iterator[Any]:
    """Yield the items of ``data`` page after page.

    ``fetch(query)`` returns one decoded page. The next page is requested with
    ``pagination.cursor`` verbatim. The API returns a cursor even on the last page, so the cursor
    is not a stop signal: iteration ends on an empty page, on a page shorter than the requested
    ``size``, when there is no cursor (lists that are not paginated) or when it does not move.
    """
    query = dict(query)
    size = query.get("size") or query.get("limit")
    while True:
        page = fetch(query)
        items = page.get("data") or []
        yield from items
        pagination = page.get("pagination") or {}
        cursor = pagination.get("cursor")
        if not items or not cursor or cursor == query.get("cursor"):
            return
        if isinstance(size, int) and len(items) < size:
            return
        query["cursor"] = cursor
