from __future__ import annotations

import argparse
from pathlib import Path

from .runner import as_json, as_markdown, run


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run deterministic regression checks against recorded voice-agent traces."
    )
    parser.add_argument("scenario_file", type=Path, help="JSON array of recorded traces")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    parser.add_argument("--output", type=Path, help="also write the report to this path")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    results = run(args.scenario_file)
    report = as_markdown(results) if args.format == "markdown" else as_json(results)
    print(report, end="" if report.endswith("\n") else "\n")
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(report, encoding="utf-8")
    return 0 if all(result.passed for result in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())

