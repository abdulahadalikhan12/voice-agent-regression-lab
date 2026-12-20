import json

import pytest

from voice_regression.runner import as_json, as_markdown, load_traces, run


def test_passing_fixture_is_green():
    results = run(__import__("pathlib").Path("scenarios/passing.json"))
    assert len(results) == 3
    assert all(result.passed for result in results)


def test_regression_fixture_is_red():
    results = run(__import__("pathlib").Path("scenarios/regressions.json"))
    assert len(results) == 2
    assert not any(result.passed for result in results)
    assert "Gate:** FAIL" in as_markdown(results)
    assert json.loads(as_json(results))["passed"] is False


def test_duplicate_ids_are_rejected(tmp_path):
    item = {
        "scenario_id": "duplicate",
        "description": "x",
        "final_response": "x",
        "first_response_ms": 1,
        "expectations": {},
    }
    path = tmp_path / "dupes.json"
    path.write_text(json.dumps([item, item]), encoding="utf-8")
    with pytest.raises(ValueError, match="duplicate"):
        load_traces(path)

