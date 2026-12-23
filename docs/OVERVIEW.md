# The Hive Mind — Overview

> SCAFFOLD — bones only, not a finished product. Draft PR, Fang's tap to merge.

## What it is
Per `pyproject.toml`: "A small, deterministic multi-agent runtime built around a shared blackboard" (version 0.1.0, Python >=3.10, zero runtime dependencies). Per `docs/RUNTIME.md`, agents share one append-only blackboard instead of calling peers directly, so a run can be replayed and inspected.

Note: the current top-level README.md describes the three houses (Spectre Labs, Household Logistics, Project Beyond Limits) rather than the runtime itself; the runtime documentation lives in `docs/RUNTIME.md`.

## Honest state
- Working prototype runtime, not a language model (per docs/RUNTIME.md): step routing is deterministic keyword/pattern matching; unmatched steps fail loudly with `no tool matched this step`.
- docs/RUNTIME.md states: no model-provider integration yet; the SQLite queue coordinates one machine only, not a distributed queue.
- Planned next (per docs/RUNTIME.md): a pluggable agent backend behind `WorkerAgent`, and a `--replay` flag. Status of those: TBD — needs Fang/Raven input.

## What exists in this repo (on `main` at scaffold time)
- `hive/` — `blackboard.py`, `agents.py`, `tools.py`, `runtime.py`, `store.py`, `scheduler.py`, `cli.py`, `__main__.py`, `__init__.py`
- `bots/discord_relay.py` — webhook relay to Discord/Slack (webhook URL, no bot token, per docs/RUNTIME.md)
- `tests/` — test_blackboard, test_runtime, test_scheduler, test_store, test_tools, test_relay (docs/RUNTIME.md reports 66 tests)
- `pyproject.toml` — console script `hive = hive.cli:main`
- `docs/RUNTIME.md`, `.gitignore`, `.github/`
