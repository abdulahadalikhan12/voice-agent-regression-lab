from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Trace:
    scenario_id: str
    description: str
    final_response: str
    first_response_ms: int
    tool_calls: list[dict[str, Any]] = field(default_factory=list)
    expectations: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "Trace":
        required = {
            "scenario_id",
            "description",
            "final_response",
            "first_response_ms",
            "expectations",
        }
        missing = required - raw.keys()
        if missing:
            raise ValueError(f"trace missing fields: {', '.join(sorted(missing))}")
        return cls(
            scenario_id=str(raw["scenario_id"]),
            description=str(raw["description"]),
            final_response=str(raw["final_response"]),
            first_response_ms=int(raw["first_response_ms"]),
            tool_calls=list(raw.get("tool_calls", [])),
            expectations=dict(raw["expectations"]),
        )


@dataclass(frozen=True)
class CheckResult:
    category: str
    passed: bool
    detail: str


@dataclass(frozen=True)
class ScenarioResult:
    scenario_id: str
    description: str
    checks: list[CheckResult]

    @property
    def passed(self) -> bool:
        return all(check.passed for check in self.checks)

