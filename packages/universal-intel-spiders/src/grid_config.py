"""Universal Configuration Settings Grid loader, ParameterBounds validator, and dynamic boundary expander.

Strictly enforces zero hardcoded behavioral literals in operational modules.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class ParameterBounds:
    """Bounds and active value for one declarative grid parameter."""

    name: str
    param_type: str
    active: Any
    low: float | int | None = None
    high: float | int | None = None
    values: list[Any] = field(default_factory=list)

    def clamp(self, candidate: Any) -> Any:
        """Clamp a numeric or choice candidate inside declared bounds."""
        if self.param_type == "integer_range":
            val = int(round(float(candidate)))
            lo = int(self.low) if self.low is not None else val
            hi = int(self.high) if self.high is not None else val
            return max(lo, min(hi, val))
        if self.param_type == "float_range":
            val = float(candidate)
            lo = float(self.low) if self.low is not None else val
            hi = float(self.high) if self.high is not None else val
            return max(lo, min(hi, val))
        if self.param_type == "boolean":
            return bool(candidate)
        if self.param_type == "choice":
            if self.values and candidate in self.values:
                return candidate
            return self.active
        return candidate


class NodeGrid:
    """Multi-dimensional configuration settings grid with bounds clamping and boundary expansion."""

    def __init__(self, raw: dict[str, Any], source_path: Path | None = None) -> None:
        self.raw = raw
        self.source_path = source_path
        self.schema_id = str(raw.get("schema_id", ""))
        self.generation = int(raw.get("generation", 1))
        self.constraints = list(raw.get("constraints", []))
        self.bounds: dict[str, ParameterBounds] = {}
        for name, spec in dict(raw.get("parameters", {})).items():
            self.bounds[name] = ParameterBounds(
                name=name,
                param_type=str(spec.get("type", "choice")),
                active=spec.get("active"),
                low=spec.get("low"),
                high=spec.get("high"),
                values=list(spec.get("values", [])),
            )

    @classmethod
    def from_file(cls, path: Path) -> "NodeGrid":
        data = json.loads(path.read_text(encoding="utf-8"))
        return cls(data, source_path=path)

    def get(self, name: str) -> Any:
        if name not in self.bounds:
            raise KeyError(f"Unknown grid parameter: {name}")
        return self.bounds[name].active

    def get_int(self, name: str) -> int:
        return int(self.get(name))

    def get_float(self, name: str) -> float:
        return float(self.get(name))

    def get_bool(self, name: str) -> bool:
        return bool(self.get(name))

    def set_clamped(self, name: str, value: Any) -> Any:
        if name not in self.bounds:
            raise KeyError(f"Unknown grid parameter: {name}")
        clamped = self.bounds[name].clamp(value)
        self.bounds[name].active = clamped
        return clamped

    def expand_boundary_if_saturated(self, name: str, observed_target: float) -> bool:
        """Automatically expand a numeric parameter ceiling when empirical demand saturates high."""
        if name not in self.bounds:
            return False
        pb = self.bounds[name]
        if pb.param_type not in ("integer_range", "float_range") or pb.high is None:
            return False
        factor = self.get_float("boundary_expansion_factor")
        if observed_target >= float(pb.high):
            new_high = float(pb.high) * factor
            pb.high = int(math.ceil(new_high)) if pb.param_type == "integer_range" else float(new_high)
            pb.active = pb.clamp(observed_target)
            self.generation += 1
            return True
        return False

    def snapshot(self) -> dict[str, Any]:
        return {
            "schema_id": self.schema_id,
            "generation": self.generation,
            "active": {k: v.active for k, v in self.bounds.items()},
        }


def load_targets_grid(path: Path) -> dict[str, Any]:
    """Load declarative target profiles for all spider streams."""
    return json.loads(path.read_text(encoding="utf-8"))
