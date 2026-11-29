"""Generated models: forward compatibility."""

from __future__ import annotations

import pytest

import solidping
from solidping import SolidPing
from solidping._generated.models import Check, IncidentDetail


def test_unknown_response_field_is_kept() -> None:
    check = Check.from_dict({"uid": "u", "name": "n", "fieldFromTheFuture": {"a": 1}})
    assert check.fieldFromTheFuture == {"a": 1}
    assert check.to_dict() == {"uid": "u", "name": "n", "fieldFromTheFuture": {"a": 1}}


def test_unknown_enum_value_is_accepted() -> None:
    check = Check.from_dict({"uid": "u", "type": "x-gopher", "status": "levitating"})
    assert check.type == "x-gopher"
    assert check.status == "levitating"
    assert check.to_dict()["type"] == "x-gopher"


def test_unset_declared_field_is_none_and_not_dumped() -> None:
    check = Check.from_dict({"uid": "u"})
    assert check.name is None
    assert "name" not in check.to_dict()
    with pytest.raises(AttributeError):
        check.nonsense  # noqa: B018


def test_nested_models_round_trip() -> None:
    data = {"uid": "i", "check": {"uid": "c", "name": "n"}}
    incident = IncidentDetail.from_dict(data)
    assert incident.to_dict() == data


def test_attributes_can_be_changed() -> None:
    check = Check.from_dict({"uid": "u"})
    check.name = "renamed"
    assert check.to_dict() == {"uid": "u", "name": "renamed"}


def test_unknown_check_type_from_the_server(sp: SolidPing, name: str) -> None:
    # The server rejects a type it does not know; what matters is that the SDK sends it as is.
    with pytest.raises(solidping.APIError):
        sp.checks.create(name=name, type="x-gopher", config={})
