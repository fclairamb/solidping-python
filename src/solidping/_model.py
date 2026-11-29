"""Base class of the generated models.

A model is a plain object whose attributes are the API field names. It is built from a decoded
JSON dict, keeps the fields it does not know (forward compatibility, see ``to_dict``) and never
validates values, so an unknown enum value is accepted as is.
"""

from __future__ import annotations

import sys
from typing import Any, ClassVar, Self


class Model:
    # wire name -> attribute name, only when they differ (Python keywords, odd characters)
    _aliases: ClassVar[dict[str, str]] = {}
    # wire name -> (kind, model class name), kind is "one", "list" or "map"
    _nested: ClassVar[dict[str, tuple[str, str]]] = {}
    # wire names of the declared fields
    _fields: ClassVar[tuple[str, ...]] = ()

    def __init__(self, **data: Any) -> None:
        self._extra: dict[str, Any] = {}
        for key, value in data.items():
            self._set(key, value)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Self:
        return cls(**data)

    @classmethod
    def _resolve(cls, name: str) -> type[Model]:
        return getattr(sys.modules[cls.__module__], name)

    def _set(self, key: str, value: Any) -> None:
        if key not in self._fields:
            self._extra[key] = value
            return
        nested = self._nested.get(key)
        if nested is not None and value is not None:
            kind, name = nested
            model = self._resolve(name)
            if kind == "one" and isinstance(value, dict):
                value = model.from_dict(value)
            elif kind == "list" and isinstance(value, list):
                value = [model.from_dict(v) if isinstance(v, dict) else v for v in value]
            elif kind == "map" and isinstance(value, dict):
                value = {
                    k: model.from_dict(v) if isinstance(v, dict) else v for k, v in value.items()
                }
        setattr(self, self._aliases.get(key, key), value)

    def __getattr__(self, name: str) -> Any:
        # Only reached when normal lookup fails: serve the unknown fields of the response.
        if name.startswith("_"):
            raise AttributeError(name)
        extra = self.__dict__.get("_extra", {})
        if name in extra:
            return extra[name]
        raise AttributeError(f"{type(self).__name__!r} object has no attribute {name!r}")

    def to_dict(self) -> dict[str, Any]:
        """The model as a JSON-ready dict: the fields that are set, then the unknown ones."""
        out: dict[str, Any] = {}
        for key in self._fields:
            attr = self._aliases.get(key, key)
            if attr in self.__dict__:
                out[key] = _dump(self.__dict__[attr])
        for key, value in self._extra.items():
            out[key] = _dump(value)
        return out

    def __eq__(self, other: object) -> bool:
        return isinstance(other, type(self)) and self.to_dict() == other.to_dict()

    __hash__ = None  # type: ignore[assignment]

    def __repr__(self) -> str:
        items = ", ".join(f"{k}={v!r}" for k, v in self.to_dict().items())
        return f"{type(self).__name__}({items})"


def _dump(value: Any) -> Any:
    if isinstance(value, Model):
        return value.to_dict()
    if isinstance(value, list):
        return [_dump(v) for v in value]
    if isinstance(value, dict):
        return {k: _dump(v) for k, v in value.items()}
    return value
