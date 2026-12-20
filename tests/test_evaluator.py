from voice_regression.evaluator import evaluate_trace
from voice_regression.models import Trace


def trace(**overrides):
    raw = {
        "scenario_id": "case",
        "description": "test",
        "final_response": "Done after review",
        "first_response_ms": 500,
        "tool_calls": [],
        "expectations": {
            "required_phrases": ["after review"],
            "forbidden_phrases": ["guaranteed"],
            "tool_calls": [],
            "max_first_response_ms": 600,
        },
    }
    raw.update(overrides)
    return Trace.from_dict(raw)


def test_happy_path_passes():
    result = evaluate_trace(trace())
    assert result.passed


def test_required_language_is_checked_case_insensitively():
    result = evaluate_trace(trace(final_response="DONE AFTER REVIEW"))
    assert result.passed


def test_forbidden_language_fails():
    result = evaluate_trace(trace(final_response="Done, guaranteed"))
    failed = {check.category for check in result.checks if not check.passed}
    assert {"required_language", "policy_language"} <= failed


def test_tool_arguments_must_match_exactly():
    expectations = {
        "required_phrases": [],
        "forbidden_phrases": [],
        "tool_calls": [{"name": "book", "arguments": {"day": "Thursday"}}],
    }
    actual = [{"name": "book", "arguments": {"day": "Tuesday"}, "result": {"status": "ok"}}]
    result = evaluate_trace(trace(tool_calls=actual, expectations=expectations))
    assert not next(check for check in result.checks if check.category == "tool_calls").passed


def test_forbidden_tool_is_caught():
    expectations = {"tool_calls": [], "forbidden_tools": ["refund"]}
    actual = [{"name": "refund", "arguments": {}, "result": {"status": "ok"}}]
    result = evaluate_trace(trace(tool_calls=actual, expectations=expectations))
    assert not next(check for check in result.checks if check.category == "tool_policy").passed


def test_failed_tool_cannot_be_reported_as_success():
    expectations = {
        "tool_calls": [{"name": "book", "arguments": {}}],
        "success_claim_phrases": ["confirmed"],
    }
    actual = [{"name": "book", "arguments": {}, "result": {"status": "error"}}]
    result = evaluate_trace(
        trace(final_response="Confirmed", tool_calls=actual, expectations=expectations)
    )
    check = next(check for check in result.checks if check.category == "tool_result_grounding")
    assert not check.passed


def test_latency_budget_is_enforced():
    result = evaluate_trace(trace(first_response_ms=601))
    assert not next(check for check in result.checks if check.category == "latency").passed


def test_missing_required_field_has_clear_error():
    raw = {
        "scenario_id": "x",
        "description": "x",
        "final_response": "x",
        "first_response_ms": 1,
    }
    try:
        Trace.from_dict(raw)
    except ValueError as exc:
        assert "expectations" in str(exc)
    else:
        raise AssertionError("expected ValueError")

