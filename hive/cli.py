"""Command line entry point: ``python -m hive "your task"``."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from .runtime import HiveRuntime


def _format_trace(record: dict[str, Any]) -> str:
    event = record.pop("event", "?")
    record.pop("t", None)
    detail = " ".join(f"{key}={value!r}" for key, value in record.items())
    return f"  [{event}] {detail}".rstrip()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hive",
        description="Run a task through the Hive Mind agent runtime.",
    )
    parser.add_argument("task", help="the task to run, joined with 'then' or ';'")
    parser.add_argument("--trace", action="store_true", help="print the execution trace")
    parser.add_argument("--json", action="store_true", help="print the full run as JSON")
    parser.add_argument(
        "--board",
        action="store_true",
        help="print the blackboard contents after the run",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    runtime = HiveRuntime()
    result = runtime.run(args.task)

    if args.json:
        print(json.dumps(result.to_dict(), indent=2))
        return 0

    print(f"Task: {result.task}")
    print(f"Answer:\n{result.answer}")

    if args.trace:
        print("\nTrace:")
        for record in result.trace:
            print(_format_trace(dict(record)))

    if args.board:
        print("\nBlackboard:")
        for entry in result.board.all():
            tags = ",".join(entry.tags)
            print(f"  {entry.key} <- {entry.author} [{tags}]")

    failed = [finding for finding in result.findings if not finding.ok]
    if failed and not args.json:
        print(f"\n{len(failed)} step(s) did not complete.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
