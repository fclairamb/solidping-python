"""The pagination iterator, offline."""

from __future__ import annotations

from solidping._pagination import paginate


def pages(*pages: dict):
    calls: list[dict] = []

    def fetch(query: dict) -> dict:
        calls.append(dict(query))
        return pages[min(len(calls), len(pages)) - 1]

    return fetch, calls


def test_follows_cursor_until_an_empty_page() -> None:
    fetch, calls = pages(
        {"data": [1, 2], "pagination": {"cursor": "a"}},
        {"data": [3, 4], "pagination": {"cursor": "b"}},
        {"data": [], "pagination": {"cursor": "b"}},
    )
    assert list(paginate(fetch, {})) == [1, 2, 3, 4]
    assert [c.get("cursor") for c in calls] == [None, "a", "b"]


def test_stops_on_a_short_page_even_with_a_cursor() -> None:
    fetch, calls = pages(
        {"data": [1, 2], "pagination": {"cursor": "a"}},
        {"data": [3], "pagination": {"cursor": "b"}},
    )
    assert list(paginate(fetch, {"size": 2})) == [1, 2, 3]
    assert len(calls) == 2


def test_stops_without_a_cursor() -> None:
    fetch, calls = pages({"data": [1, 2], "pagination": {"total": 2}})
    assert list(paginate(fetch, {})) == [1, 2]
    assert len(calls) == 1


def test_stops_when_the_cursor_does_not_move() -> None:
    fetch, calls = pages({"data": [1], "pagination": {"cursor": "a"}})
    assert list(paginate(fetch, {"cursor": "a"})) == [1]
    assert len(calls) == 1
