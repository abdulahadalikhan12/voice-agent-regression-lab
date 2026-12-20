"""Deterministic regression gates for recorded voice-agent traces."""

from .evaluator import evaluate_trace
from .models import CheckResult, ScenarioResult, Trace

__all__ = ["CheckResult", "ScenarioResult", "Trace", "evaluate_trace"]

