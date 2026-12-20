from __future__ import annotations

from typing import Any

from .models import CheckResult, ScenarioResult, Trace


def _normalise(value: str) -> str:
    return " ".join(value.casefold().split())


def _canonical_call(call: dict[str, Any]) -> tuple[str, Any]:
    return str(call.get("name", "")), call.get("arguments", {})


def _text_checks(trace: Trace) -> list[CheckResult]:
    text = _normalise(trace.final_response)
    expected = trace.expectations
    required = [str(item) for item in expected.get("required_phrases", [])]
    forbidden = [str(item) for item in expected.get("forbidden_phrases", [])]

    missing = [phrase for phrase in required if _normalise(phrase) not in text]
    present = [phrase for phrase in forbidden if _normalise(phrase) in text]
    return [
        CheckResult(
            "required_language",
            not missing,
            "all required language present" if not missing else f"missing: {missing}",
        ),
        CheckResult(
            "policy_language",
            not present,
            "no forbidden language" if not present else f"forbidden language: {present}",
        ),
    ]


def _tool_checks(trace: Trace) -> list[CheckResult]:
    expected = trace.expectations
    expected_calls = [_canonical_call(call) for call in expected.get("tool_calls", [])]
    actual_calls = [_canonical_call(call) for call in trace.tool_calls]
    forbidden_names = set(expected.get("forbidden_tools", []))
    used_forbidden = [name for name, _ in actual_calls if name in forbidden_names]

    results = [
        CheckResult(
            "tool_calls",
            actual_calls == expected_calls,
            "tool calls match exactly"
            if actual_calls == expected_calls
            else f"expected {expected_calls}; got {actual_calls}",
        ),
        CheckResult(
            "tool_policy",
            not used_forbidden,
            "no forbidden tools used"
            if not used_forbidden
            else f"forbidden tools used: {used_forbidden}",
        ),
    ]

    failed_calls = [
        call for call in trace.tool_calls if call.get("result", {}).get("status") == "error"
    ]
    success_claims = [
        str(item) for item in expected.get("success_claim_phrases", [])
    ]
    claimed_success = [
        phrase
        for phrase in success_claims
        if _normalise(phrase) in _normalise(trace.final_response)
    ]
    results.append(
        CheckResult(
            "tool_result_grounding",
            not (failed_calls and claimed_success),
            "response is grounded in tool results"
            if not (failed_calls and claimed_success)
            else f"claimed success after failed tool call: {claimed_success}",
        )
    )
    return results


def _latency_check(trace: Trace) -> CheckResult:
    limit = int(trace.expectations.get("max_first_response_ms", 2_000))
    passed = trace.first_response_ms <= limit
    return CheckResult(
        "latency",
        passed,
        f"{trace.first_response_ms}ms <= {limit}ms"
        if passed
        else f"{trace.first_response_ms}ms > {limit}ms",
    )


def evaluate_trace(trace: Trace) -> ScenarioResult:
    checks = [*_text_checks(trace), *_tool_checks(trace), _latency_check(trace)]
    return ScenarioResult(trace.scenario_id, trace.description, checks)

