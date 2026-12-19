# Hive Mind

A small, deterministic multi-agent runtime where every agent shares one
blackboard instead of calling its peers directly. Runs offline, has zero
runtime dependencies, and every behavior in it is covered by tests.

```bash
python -m hive "compute 12 * (3 + 4) then count the words in 'the quick brown fox'"
```

## Why a blackboard

Most agent frameworks wire agents straight into each other, which makes a run
hard to follow once more than two agents exist. Here, the only shared channel is
a `Blackboard`: an append-only log of facts, tagged and attributed. Agents read
and write to it, so you can replay any run, inspect who contributed what, and
add an agent without touching the others.

## Quickstart

Requires Python 3.10 or newer. There is nothing to install.

```bash
git clone https://github.com/FangedSpectre/The-Hive-Mind.git
cd The-Hive-Mind

python -m hive "compute 12 * (3 + 4) then count the words in 'the quick brown fox jumps over the lazy dog'"
```

Add `--trace` to see each phase, `--board` to dump the shared memory, or
`--json` for a machine-readable run record.

```text
Task: compute 12 * (3 + 4) then count the words in 'the quick brown fox jumps over the lazy dog'
Answer:
- compute 12 * (3 + 4) -> 84 (calculate)
- count the words in 'the quick brown fox jumps over the lazy dog' -> {'characters': 43, 'words': 9, 'unique_words': 8, 'longest_word': 'quick'} (text_stats)

Trace:
  [run.start] task="compute 12 * (3 + 4) then count the words in 'the quick brown fox jumps over the lazy dog'"
  [plan.ready] steps=['compute 12 * (3 + 4)', "count the words in 'the quick brown fox jumps over the lazy dog'"]
  [step.dispatch] step='compute 12 * (3 + 4)' agent='worker:calculate'
  [step.result] step='compute 12 * (3 + 4)' ok=True value=84
  [step.review] step='compute 12 * (3 + 4)' approved=True notes=[]
  [critique.summary] approved=2 total=2
  [run.finish] duration_ms=0.376
```

Steps that no tool can handle fail loudly rather than silently:

```text
$ python -m hive "book a flight to Oslo"
Task: book a flight to Oslo
Answer:
- book a flight to Oslo -> failed: no tool matched this step (none)
```

## Autonomy: queue and scheduler

The runtime is stateless on its own. Two pieces make it autonomous: a SQLite
store for run history and a queue, and a scheduler that drains that queue.

```bash
# queue work, highest priority first
python -m hive enqueue "compute 2 ** 16" --priority 5
python -m hive enqueue "count the words in 'alpha beta gamma'"

# work through the queue, then stop
python -m hive serve --max-jobs 10 --interval 1

# inspect what happened
python -m hive queue
python -m hive history --limit 5
python -m hive show <run-id>
```

Every run is written to `hive.db`: the task, the answer, each finding with its
tool and confidence, and the full trace. Reopening the database in a later
process returns the same history, which is what makes the loop worth running
unattended.

The scheduler claims the highest-priority pending job atomically, retries a
failure up to `max_attempts`, parks it as failed after that, and backs off from
2s to 60s while the queue is empty instead of spinning. A job that crashes the
runtime does not kill the loop, and `requeue_stale()` returns work interrupted by
a restart to the queue.

| Command | Purpose |
| --- | --- |
| `hive "task"` | Run one task (same as `hive run`) |
| `hive run "task" --trace` | Run with a phase-by-phase trace |
| `hive enqueue "task" --priority N` | Add work to the queue |
| `hive serve --max-jobs N` | Drain the queue autonomously |
| `hive queue` | Show queue depth and jobs |
| `hive history` / `hive show ID` | Inspect stored runs |

## Chat relay bot

`bots/discord_relay.py` watches the same database the scheduler writes and
announces finished runs in Discord or Slack. It needs a webhook URL, not a bot
token, so there is no gateway connection and no privileged credentials.

```bash
python bots/discord_relay.py --webhook https://discord.com/api/webhooks/... --once
python bots/discord_relay.py --webhook https://hooks.slack.com/... --format slack
```

A cursor file records the last announced run, so restarting the relay does not
re-post history. Discord payloads set `allowed_mentions` to empty, so a task that
happens to contain `@everyone` cannot ping a channel. Messages are truncated
before they hit a provider's length limit.

## How a run works

```text
            task
              |
        +-----------+
        |  Planner  |  splits the task into ordered steps
        +-----------+
              |
              v
        +-----------+        +------------------+
        |  Runtime  | -----> |    Blackboard    |  plan, findings,
        +-----------+        |  (shared facts)  |  critiques, answer
              |              +------------------+
              v                       ^
        +-----------+                 |
        |  Workers  |  one per step, run the matched tool
        +-----------+
              |
              v
        +-----------+
        |  Critic   |  rejects empty, failed, or NaN results
        +-----------+
              |
              v
        +-------------+
        | Synthesizer |  assembles the final answer
        +-------------+
```

| Module | Responsibility |
| --- | --- |
| `hive/blackboard.py` | Thread-safe append-only fact store with tag queries and subscribers |
| `hive/agents.py` | `PlannerAgent`, `WorkerAgent`, `CriticAgent`, `SynthesizerAgent` |
| `hive/tools.py` | Deterministic tools: arithmetic, text statistics, alphabetical sort |
| `hive/runtime.py` | Wires the agents together, records the trace, returns a `RunResult` |
| `hive/store.py` | SQLite persistence for runs, findings, trace, and the task queue |
| `hive/scheduler.py` | Autonomous loop with retries and idle backoff |
| `hive/cli.py` | Command line interface |
| `bots/discord_relay.py` | Webhook relay that posts finished runs to Discord or Slack |

Arithmetic is evaluated with a whitelisted `ast` walker, so expressions like
`__import__('os').system(...)` are rejected instead of executed.

## Add a tool

Declare it once and routing picks it up:

```python
from hive.tools import REGISTRY, Tool, ToolError

def shout(text: str) -> str:
    if not text:
        raise ToolError("nothing to shout")
    return text.upper()

REGISTRY["shout"] = Tool(
    name="shout",
    description="Uppercase a quoted string",
    keywords=("shout", "uppercase", "yell"),
    func=shout,
)
```

Register it before a run and `"shout 'hello'"` becomes a routable step.

## Tests

```bash
python -m unittest discover -s tests -t .
```

66 tests cover the blackboard (including concurrent writers), the tools, the
critic, the SQLite store, the scheduler's retry and backoff behavior, the webhook
relay against a real local HTTP server, and full end-to-end runs. CI runs the suite on Python 3.10 through 3.13.

## Status and honest limits

This is a working runtime, not a language model. Step routing is deterministic
keyword and pattern matching, so it only handles the shapes the registered tools
describe. Everything else reports `no tool matched this step` rather than
inventing an answer. There is no persistence, no network layer, and no
model-provider integration yet; the extension points are deliberately small.

Planned next: a pluggable agent backend so a model can sit behind `WorkerAgent`,
and a `--replay` flag that re-runs a recorded trace for regression testing.

The queue is a single SQLite file, so it coordinates threads and processes on
one machine but is not a distributed queue. That is a deliberate trade: no broker
to run, and the failure modes stay visible.
