# Hive Capability Budgets

Budgets are hard caps set per task by the coordinator (Nyx, under Fang's authority). Defaults below apply when a task does not name its own. Hitting any cap ends the task with a typed brief — caps are never exceeded "just to finish."

## Per-class defaults

| Class | What it is | Max tool calls | Max wall-clock | Spend | Spawning | External sends |
|---|---|---|---|---|---|---|
| Subagent | Scoped child of a parent agent, single objective | 40 | 30 min | $0 | None — subagents do not spawn | None unless the parent task names the send |
| Worker | Deterministic script / scheduled job (no model in the loop) | n/a (script-defined) | Script-defined, must self-terminate | $0 | None | Only the exact send the job was created for |
| Worker-agent | Model-driven agent on a multi-step task | 120 | 2 h | $0 | Subagents only, each with its own budget, total counted against the parent | Only sends named in the task |
| Bot | Standing automation (watchers, digests, posters) | Per-run cap set at creation | Per-run timeout set at creation | $0 | None | Only its chartered surface and format |

## Universal rules

1. **Zero spend is the default for every class.** Any spend requires Fang's explicit approval for that spend, in advance.
2. **Budgets nest.** A child agent's usage counts against its parent's budget. Spawning is never a way to multiply a cap.
3. **Rate limits are caps too.** A provider 429 or a rate-limit/block response is a hard stop for that provider in that task — no retrying through another endpoint, tool, or agent at a lower rate.
4. **Batch over interrupt.** Non-urgent output is batched into digests. Only what the Architect must act on now interrupts.
5. **Route down by default.** Mechanical work (classification, extraction, formatting, first-pass screening) goes to the cheapest capable lane; frontier judgment is reserved for verification, reconciliation, and final decisions.
6. **Every standing bot has a kill switch and an owner.** No orphan automations: if nobody can name who can stop it, it does not run.
7. **Budget changes are coordinator decisions**, recorded in the task ledger — a worker never raises its own budget.

## Escalation

When a task genuinely needs more than its budget: stop, return the brief with the exact additional budget requested and what it would buy. The coordinator decides. Silence is not approval.

*Build sprint 2026-12-24.*
