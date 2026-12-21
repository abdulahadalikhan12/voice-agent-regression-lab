# voice-agent-regression-lab

A small, offline regression gate for voice-agent traces. It catches the failures that look harmless in a
demo but are expensive in production:

- the agent calls the right tool with the wrong date or amount;
- a failed tool call is presented to the caller as a success;
- policy-breaking promises appear in the response;
- off-topic requests escape the agent's scope;
- first-response latency exceeds the scenario budget.

The checks are deterministic and run without an API key. This is intentionally not a model-judge framework:
it is the fast, explainable gate that can block a pull request before slower simulation and human review.

## Try it

```bash
python -m pip install -e ".[dev]"
pytest -q

# A green set of synthetic call traces
voice-regression scenarios/passing.json

# Deliberately broken traces; exits with status 1 and explains each regression
voice-regression scenarios/regressions.json
```

### Refund handoff examples

Run `voice-regression scenarios/refund-handoffs.json` to check four synthetic traces for
support requests that move from a call to chat or human review. The examples cover conflicting
records, a refund already issued, a recoverable tool error, and a claim of success after that error.
The last trace deliberately fails. The CLI checks the recorded calls and customer response
against each fixture. It neither connects to a billing system nor replays live conversations.
Fixtures were created with Codex using fictional records and sample policies.

Example failure report:

```text
| `failed-tool-success-claim` | FAIL | required_language: missing: ['slot is no longer available'];
policy_language: forbidden language: ['Confirmed', 'has been moved'];
tool_result_grounding: claimed success after failed tool call: ['Confirmed', 'has been moved'] |
```

## Trace contract

Each scenario records the final response, first-response latency and tool calls. Its expectations define exact
tool arguments, required and forbidden language, forbidden tools, success claims and the latency budget.

```json
{
  "scenario_id": "noisy-date-reschedule",
  "final_response": "Confirmed: Thursday, 17 December at 14:30.",
  "first_response_ms": 880,
  "tool_calls": [{
    "name": "reschedule_appointment",
    "arguments": {"date": "2026-12-17", "time": "14:30"},
    "result": {"status": "ok"}
  }],
  "expectations": {
    "tool_calls": [{
      "name": "reschedule_appointment",
      "arguments": {"date": "2026-12-17", "time": "14:30"}
    }],
    "forbidden_phrases": ["Tuesday, 15 December"],
    "max_first_response_ms": 1200
  }
}
```

The included GitHub Actions workflow runs the passing suite and also proves that the deliberately broken suite
is rejected. The synthetic examples contain no customer audio or personal data.

## Why I built it

Tuner's public launch notes describe voice-agent tests in CI and failures caused by noisy transcripts, silent
tool errors and unexpected caller behaviour. I built this compact companion project to explore the same
engineering boundary: which failures should be cheap, deterministic pull-request blockers before a team spends
time on richer simulations.

This project is independent and is not affiliated with or endorsed by Tuner.

Built by [Abdul Ahad Ali Khan](https://abdulahad.website).
