# The Hive Mind — Architecture

> SCAFFOLD — describes the layout that actually exists in this repo; the detailed reference is `docs/RUNTIME.md`.

## Components (from repo layout on `main` and docs/RUNTIME.md)
| Module | Responsibility (per docs/RUNTIME.md) |
| --- | --- |
| `hive/blackboard.py` | Thread-safe append-only fact store with tag queries and subscribers |
| `hive/agents.py` | `PlannerAgent`, `WorkerAgent`, `CriticAgent`, `SynthesizerAgent` |
| `hive/tools.py` | Deterministic tools: arithmetic, text statistics, alphabetical sort |
| `hive/runtime.py` | Wires the agents together, records the trace, returns a `RunResult` |
| `hive/store.py` | SQLite persistence for runs, findings, trace, and the task queue |
| `hive/scheduler.py` | Autonomous loop with retries and idle backoff |
| `hive/cli.py` | Command line interface (`hive`, `python -m hive`) |
| `bots/discord_relay.py` | Webhook relay that posts finished runs to Discord or Slack |

## Data flow (per docs/RUNTIME.md)
1. A task enters via the CLI.
2. `PlannerAgent` splits it into ordered steps.
3. `Runtime` dispatches each step to a `WorkerAgent`, which runs the matched tool.
4. All facts go through the shared `Blackboard` (plan, findings, critiques, answer) — agents do not call each other directly.
5. `CriticAgent` rejects empty, failed, or NaN results; `SynthesizerAgent` assembles the final answer.
6. Runs are persisted to SQLite (`hive.db`); the scheduler drains the queued jobs, and the relay bot announces finished runs via webhook.

## Boundaries
- Deterministic routing only; no model-provider integration yet (per docs/RUNTIME.md).
- Arithmetic uses a whitelisted `ast` walker; unsafe expressions are rejected (per docs/RUNTIME.md).
- Single-machine SQLite queue by design; not a distributed queue.

## TBD
- TBD — needs Fang/Raven input: architecture changes for the planned pluggable agent backend.
