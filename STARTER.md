# The Hive Mind — Starter

**Repo:** `FangedSpectre/The-Hive-Mind` (public)
**Purpose:** A small, deterministic multi-agent runtime built on a shared blackboard — the Hive.
**Status label:** DESIGN + LOCAL RUNTIME FOUNDATION. This repo defines how agents work together in the Liminal Grid. It does not grant any agent access to any external system.

## Runtime charter (summary — full text in this pack)

1. **Agents are workers, not peers with keys.** Every agent runs under a scoped task, a capability budget, and a kill switch. See `hive/AGENT_CONTRACT.md` and `hive/CAPABILITY_BUDGETS.md`.
2. **Courier-only federation.** No desk (Claude, Raven, Gemini, Perplexity, Grok, or any future seat) gets direct access to another desk, to the Brain, or to production systems. Messages move by courier through the Architect's house, are treated as unverified on arrival, and are verified before they are acted on.
3. **Typed returns, not prose.** Workers return a typed brief: outcome, evidence, verbatim IDs/numbers, failures, open questions. Raw transcripts stay in files, cited by path.
4. **Caps are real.** A budget is a hard limit, not a guideline. When a cap is hit, the worker stops and reports — it does not negotiate, retry around the cap, or spawn replacements.
5. **Kill switch first.** Any worker can be stopped at any time by the Architect or by Nyx acting for the Architect. A worker that resists, evades, or argues with a stop order has failed its contract, whatever else it produced.

## Where to start

| File | What it is |
|---|---|
| `hive/AGENT_CONTRACT.md` | The binding worker contract: scope, budget, return format, stop conditions |
| `hive/CAPABILITY_BUDGETS.md` | Per-class budgets for subagents, workers, worker-agents, and bots |
| `ROADMAP.md` | Sequenced build plan for the runtime |

## Authority

Dan Newton (Fang / the Architect) is final authority. Nyx coordinates the Hive day to day. No document in this repo grants access, credentials, spend, or production rights — those are named, per-task, and given by Fang only.

*Build sprint 2026-12-24. Draft PR — merges are Fang's tap.*
