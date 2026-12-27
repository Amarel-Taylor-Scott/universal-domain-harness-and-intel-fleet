"""Universal Configuration Settings Grid, ParameterBounds, and declarative ProfileRegistry."""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class ParameterBounds:
    """Typed parameter definition with low/high or discrete choice clamping."""

    name: str
    param_type: str
    active: Any
    low: float | int | None = None
    high: float | int | None = None
    values: list[Any] = field(default_factory=list)

    def clamp(self, candidate: Any) -> Any:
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
    """Declarative multi-axis grid with clamped overrides and dynamic boundary expansion."""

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
        return cls(json.loads(path.read_text(encoding="utf-8")), source_path=path)

    def clone_with_overrides(self, overrides: dict[str, Any] | None = None) -> "NodeGrid":
        copy_grid = NodeGrid(json.loads(json.dumps(self.raw)), source_path=self.source_path)
        if overrides:
            for key, val in overrides.items():
                if key in copy_grid.bounds:
                    copy_grid.set_clamped(key, val)
        return copy_grid

    def get(self, name: str) -> Any:
        if name not in self.bounds:
            raise KeyError(f"Unknown kernel grid parameter: {name}")
        return self.bounds[name].active

    def get_int(self, name: str) -> int:
        return int(self.get(name))

    def get_float(self, name: str) -> float:
        return float(self.get(name))

    def set_clamped(self, name: str, value: Any) -> Any:
        if name not in self.bounds:
            raise KeyError(f"Unknown kernel grid parameter: {name}")
        clamped = self.bounds[name].clamp(value)
        self.bounds[name].active = clamped
        return clamped

    def expand_boundary_if_saturated(self, name: str, target_value: float) -> bool:
        if name not in self.bounds:
            return False
        pb = self.bounds[name]
        if pb.param_type not in ("integer_range", "float_range") or pb.high is None:
            return False
        factor = self.get_float("boundary_expansion_factor")
        if target_value >= float(pb.high):
            new_high = float(pb.high) * factor
            pb.high = int(math.ceil(new_high)) if pb.param_type == "integer_range" else float(new_high)
            pb.active = pb.clamp(target_value)
            self.generation += 1
            return True
        return False


class ProfileRegistry:
    """Loads and resolves declarative harness profiles by profile_id or CLI alias."""

    def __init__(self, raw: dict[str, Any]) -> None:
        self.schema_id = str(raw.get("schema_id", ""))
        self.profiles: dict[str, dict[str, Any]] = dict(raw.get("profiles") or {})
        self.alias_map: dict[str, str] = {}
        for pid, cfg in self.profiles.items():
            alias = str(cfg.get("alias") or "").strip().lower()
            if alias:
                self.alias_map[alias] = pid

    @classmethod
    def from_file(cls, path: Path) -> "ProfileRegistry":
        return cls(json.loads(path.read_text(encoding="utf-8")))

    def resolve(self, name_or_alias: str) -> tuple[str, dict[str, Any]]:
        key = name_or_alias.strip()
        if key in self.profiles:
            return key, dict(self.profiles[key])
        low = key.lower()
        if low in self.alias_map:
            pid = self.alias_map[low]
            return pid, dict(self.profiles[pid])
        raise KeyError(f"Unknown harness profile or alias: {name_or_alias}")

    def list_summaries(self) -> list[dict[str, Any]]:
        out = []
        for pid, cfg in self.profiles.items():
            out.append({
                "profile_id": pid,
                "alias": cfg.get("alias", ""),
                "display_name": cfg.get("display_name", pid),
                "summary": cfg.get("summary", ""),
                "verifiers": list(cfg.get("verifiers") or []),
            })
        return out
