"""Bounded Configuration Settings Grid for continuous improvement campaigns."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ParameterBounds:
    name: str
    param_type: str
    active: Any
    low: float | None = None
    high: float | None = None
    values: tuple[Any, ...] = ()

    def clamp(self, value: Any) -> Any:
        if self.param_type == "integer_range":
            num = int(round(float(value)))
            if self.low is not None:
                num = max(int(self.low), num)
            if self.high is not None:
                num = min(int(self.high), num)
            return num
        if self.param_type == "float_range":
            num_f = float(value)
            if self.low is not None:
                num_f = max(float(self.low), num_f)
            if self.high is not None:
                num_f = min(float(self.high), num_f)
            return num_f
        if self.param_type == "boolean":
            return bool(value)
        if self.param_type == "choice":
            return value if value in self.values else self.active
        return value


class NodeGrid:
    """Declarative multi-axis configuration settings grid."""

    def __init__(self, path: Path, raw: dict[str, Any]) -> None:
        self.path = path
        self.raw = raw
        self.generation = int(raw.get("generation", 1))
        self.bounds: dict[str, ParameterBounds] = {}
        for pname, spec in dict(raw.get("parameters") or {}).items():
            ptype = str(spec.get("type", "choice"))
            self.bounds[pname] = ParameterBounds(
                name=pname,
                param_type=ptype,
                active=spec.get("active"),
                low=spec.get("low"),
                high=spec.get("high"),
                values=tuple(spec.get("values") or ()),
            )

    @classmethod
    def from_file(cls, path: Path) -> "NodeGrid":
        return cls(path, json.loads(path.read_text(encoding="utf-8")))

    def get(self, name: str) -> Any:
        return self.bounds[name].active

    def get_int(self, name: str) -> int:
        return int(self.bounds[name].active)

    def get_float(self, name: str) -> float:
        return float(self.bounds[name].active)

    def get_bool(self, name: str) -> bool:
        return bool(self.bounds[name].active)
