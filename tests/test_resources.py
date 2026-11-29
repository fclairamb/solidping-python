"""CRUD round trip of each resource against the test-mode server."""

from __future__ import annotations

import pytest

import solidping
from solidping import SolidPing


def test_checks_crud(sp: SolidPing, name: str) -> None:
    check = sp.checks.create(name=name, config={"url": "https://acme.com"})
    try:
        assert check.name == name
        assert check.uid
        assert check.to_dict()["name"] == name
        # By uid and by slug.
        assert sp.checks.get(check.uid).uid == check.uid
        assert sp.checks.get(check.slug).uid == check.uid
        assert check.uid in {c.uid for c in sp.checks.list()}
        updated = sp.checks.update(check.uid, name=f"{name}-b")
        assert updated.name == f"{name}-b"
        sp.checks.run_now(check.uid)
    finally:
        sp.checks.delete(check.uid)
    with pytest.raises(solidping.NotFoundError):
        sp.checks.get(check.uid)


def test_checks_upsert(sp: SolidPing, name: str) -> None:
    check = sp.checks.upsert(name, name=name, config={"url": "https://acme.com"})
    try:
        assert check.slug == name
        again = sp.checks.upsert(name, name=f"{name}-b", config={"url": "https://acme.com"})
        assert again.uid == check.uid
    finally:
        sp.checks.delete(check.uid)


def test_checks_list_filters(sp: SolidPing) -> None:
    assert all(c.status == "down" for c in sp.checks.list(status="down"))


def test_channels_crud(sp: SolidPing, name: str) -> None:
    channel = sp.channels.create(
        type="webhook", name=name, settings={"url": "https://acme.com/hook"}
    )
    try:
        assert sp.channels.get(channel.uid).name == name
        assert channel.uid in {c.uid for c in sp.channels.list()}
        assert sp.channels.update(channel.uid, name=f"{name}-b").name == f"{name}-b"
    finally:
        sp.channels.delete(channel.uid)
    with pytest.raises(solidping.NotFoundError):
        sp.channels.get(channel.uid)


def test_status_pages_crud(sp: SolidPing, name: str) -> None:
    page = sp.status_pages.create(name=name, slug=name)
    try:
        assert sp.status_pages.get(page.uid).slug == name
        assert page.uid in {p.uid for p in sp.status_pages.list()}
        assert sp.status_pages.update(page.uid, description="d").description == "d"
    finally:
        sp.status_pages.delete(page.uid)
    with pytest.raises(solidping.NotFoundError):
        sp.status_pages.get(page.uid)


def test_maintenance_windows_crud(sp: SolidPing, name: str) -> None:
    window = sp.maintenance_windows.create(
        title=name, startAt="2031-01-01T00:00:00Z", endAt="2031-01-01T01:00:00Z"
    )
    try:
        assert sp.maintenance_windows.get(window.uid).title == name
        assert window.uid in {w.uid for w in sp.maintenance_windows.list()}
        assert sp.maintenance_windows.update(window.uid, title=f"{name}-b").title == f"{name}-b"
    finally:
        sp.maintenance_windows.delete(window.uid)
    with pytest.raises(solidping.NotFoundError):
        sp.maintenance_windows.get(window.uid)


def test_incidents_list_get_and_actions(sp: SolidPing) -> None:
    incidents = list(sp.incidents.list(state="active"))
    assert incidents, "test mode seeds incidents"
    uid = incidents[0].uid
    assert sp.incidents.get(uid).uid == uid
    assert sp.incidents.acknowledge(uid, note="seen").uid == uid
    assert sp.incidents.unacknowledge(uid).uid == uid
    assert sp.incidents.snooze(uid, duration="1h").uid == uid
    assert sp.incidents.unsnooze(uid).uid == uid


def test_incidents_list_crosses_pages_and_stops(sp: SolidPing) -> None:
    everything = [i.uid for i in sp.incidents.list()]
    assert len(everything) > 4, "test mode seeds several incidents"
    paged = [i.uid for i in sp.incidents.list(size=2)]
    assert paged == everything  # at least three pages, no duplicate, no missing item
    assert len(set(paged)) == len(paged)
