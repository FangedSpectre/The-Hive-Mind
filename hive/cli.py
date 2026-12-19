"""Command line interface for the hive runtime, store, and scheduler.

``python -m hive "task"`` still works, and there are subcommands for the
persistent pieces:

    python -m hive run "compute 2 + 2" --trace
    python -m hive enqueue "compute 6 * 7" --priority 5
    python -m hive serve --max-jobs 10
    python -m hive history
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from .runtime import HiveRuntime
from .scheduler import Scheduler, SchedulerConfig
from .store import RunStore

SUBCOMMANDS = ("run", "enqueue", "queue", "history", "show", "serve")


def _format_trace(record: dict[str, Any]) -> str:
    event = record.get("event", "?")
    detail = " ".join(
        f"{key}={value!r}" for key, value in record.items() if key not in ("event", "t")
    )
    return f"  [{event}] {detail}".rstrip()


def _print_run(result, args: argparse.Namespace, store: RunStore | None) -> int:
    run_id = store.save_run(result) if store is not None else None

    if args.json:
        payload = result.to_dict()
        if run_id:
            payload["run_id"] = run_id
        print(json.dumps(payload, indent=2))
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
            print(f"  {entry.key} <- {entry.author} [{','.join(entry.tags)}]")

    if run_id:
        print(f"\nSaved as run {run_id}")

    failed = [finding for finding in result.findings if not finding.ok]
    if failed:
        print(f"\n{len(failed)} step(s) did not complete.", file=sys.stderr)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hive",
        description="Run tasks through the Hive Mind agent runtime.",
        epilog='Examples: hive "compute 2 + 2"  |  hive serve --max-jobs 5',
    )
    sub = parser.add_subparsers(dest="command")

    run_p = sub.add_parser("run", help="run a task once")
    run_p.add_argument("task")
    run_p.add_argument("--trace", action="store_true", help="print the execution trace")
    run_p.add_argument("--json", action="store_true", help="print the run as JSON")
    run_p.add_argument("--board", action="store_true", help="print blackboard contents")
    run_p.add_argument("--db", help="persist the run to this SQLite database")

    enqueue_p = sub.add_parser("enqueue", help="add a task to the queue")
    enqueue_p.add_argument("task")
    enqueue_p.add_argument("--priority", type=int, default=0)
    enqueue_p.add_argument("--db", default="hive.db")

    queue_p = sub.add_parser("queue", help="inspect the task queue")
    queue_p.add_argument("--status", choices=("pending", "running", "done", "failed"))
    queue_p.add_argument("--limit", type=int, default=20)
    queue_p.add_argument("--db", default="hive.db")

    history_p = sub.add_parser("history", help="list recent runs")
    history_p.add_argument("--limit", type=int, default=10)
    history_p.add_argument("--db", default="hive.db")

    show_p = sub.add_parser("show", help="show one stored run")
    show_p.add_argument("run_id")
    show_p.add_argument("--db", default="hive.db")

    serve_p = sub.add_parser("serve", help="drain the queue autonomously")
    serve_p.add_argument("--db", default="hive.db")
    serve_p.add_argument("--interval", type=float, default=1.0)
    serve_p.add_argument("--idle-backoff", type=float, default=2.0)
    serve_p.add_argument("--max-jobs", type=int)
    serve_p.add_argument("--once", action="store_true", help="process a single job and exit")
    return parser


def _default_run_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="hive", add_help=False)
    parser.add_argument("task")
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--board", action="store_true")
    parser.add_argument("--db")
    return parser


def main(argv: list[str] | None = None) -> int:
    args_in = list(sys.argv[1:] if argv is None else argv)

    bare = bool(args_in) and args_in[0] not in SUBCOMMANDS and not args_in[0].startswith("-")
    if bare:
        parser = _default_run_parser()
        args = parser.parse_args(args_in)
        args.command = "run"
    else:
        args = build_parser().parse_args(args_in)

    if args.command in (None, "run"):
        if not getattr(args, "task", None):
            build_parser().print_help()
            return 2
        store = RunStore(args.db) if getattr(args, "db", None) else None
        try:
            return _print_run(HiveRuntime().run(args.task), args, store)
        finally:
            if store is not None:
                store.close()

    if args.command == "enqueue":
        with RunStore(args.db) as store:
            job_id = store.enqueue(args.task, priority=args.priority)
        print(f"queued job {job_id}: {args.task}")
        return 0

    if args.command == "queue":
        with RunStore(args.db) as store:
            jobs = store.list_jobs(status=args.status, limit=args.limit)
            stats = store.queue_stats()
        print(f"pending={stats['pending']} running={stats['running']} "
              f"done={stats['done']} failed={stats['failed']}")
        for job in jobs:
            print(f"  #{job['id']} [{job['status']}] p{job['priority']} {job['task']}")
        return 0

    if args.command == "history":
        with RunStore(args.db) as store:
            runs = store.list_runs(limit=args.limit)
        if not runs:
            print("no runs recorded yet")
            return 0
        for run in runs:
            snippet = run["task"] if len(run["task"]) <= 60 else run["task"][:57] + "..."
            print(f"  {run['id'][:12]}  {run['duration_ms']:7.2f}ms  {snippet}")
        return 0

    if args.command == "show":
        with RunStore(args.db) as store:
            run = store.get_run(args.run_id)
        if run is None:
            print(f"no such run: {args.run_id}", file=sys.stderr)
            return 1
        print(json.dumps(run, indent=2))
        return 0

    if args.command == "serve":
        config = SchedulerConfig(interval=args.interval, idle_backoff=args.idle_backoff)
        with RunStore(args.db) as store:
            scheduler = Scheduler(store, config=config, log=print)
            if args.once:
                outcome = scheduler.run_once()
                print(json.dumps(outcome, indent=2) if outcome else "queue empty")
                return 0
            scheduler.run_forever(max_jobs=args.max_jobs)
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
