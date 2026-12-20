from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from .evaluator import evaluate_trace
from .models import ScenarioResult, Trace


def load_traces(path: Path) -> list[Trace]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError("scenario file must contain a JSON array")
    traces = [Trace.from_dict(item) for item in raw]
    ids = [trace.scenario_id for trace in traces]
    duplicates = [item for item, count in Counter(ids).items() if count > 1]
    if duplicates:
        raise ValueError(f"duplicate scenario ids: {duplicates}")
    return traces


def run(path: Path) -> list[ScenarioResult]:
    return [evaluate_trace(trace) for trace in load_traces(path)]


def as_json(results: list[ScenarioResult]) -> str:
    payload = {
        "passed": all(result.passed for result in results),
        "scenarios": [
            {
                "id": result.scenario_id,
                "description": result.description,
                "passed": result.passed,
                "checks": [check.__dict__ for check in result.checks],
            }
            for result in results
        ],
    }
    return json.dumps(payload, indent=2)


def as_markdown(results: list[ScenarioResult]) -> str:
    total = len(results)
    passed = sum(result.passed for result in results)
    lines = [
        "# Voice-agent regression report",
        "",
        f"**Gate:** {'PASS' if passed == total else 'FAIL'} — {passed}/{total} scenarios passed.",
        "",
        "| Scenario | Result | Failed checks |",
        "|---|---:|---|",
    ]
    for result in results:
        failures = "; ".join(
            f"{check.category}: {check.detail}"
            for check in result.checks
            if not check.passed
        )
        lines.append(
            f"| `{result.scenario_id}` | {'PASS' if result.passed else 'FAIL'} | {failures or '—'} |"
        )
    lines.extend(["", "Generated from deterministic checks; no model judge or API key required."])
    return "\n".join(lines) + "\n"

