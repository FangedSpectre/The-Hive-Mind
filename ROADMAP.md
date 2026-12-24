# The Hive Mind — Roadmap

Sequencing rule: a phase starts only when the previous phase's exit test passes. Designed ≠ connected ≠ running — each state is claimed only with evidence.

## Phase 1 — Contracts in force (this pack)
- [x] Runtime charter published (`STARTER.md`)
- [x] Worker contract published (`hive/AGENT_CONTRACT.md`)
- [x] Capability budgets published (`hive/CAPABILITY_BUDGETS.md`)
- Exit test: every new Hive task packet cites its scope, budget, and stop conditions.

## Phase 2 — Blackboard discipline
- [ ] Single shared state ledger format (JSON) for multi-agent work: task id, owner, budget consumed, watermark per source.
- [ ] Delta-only reads enforced: workers check a watermark (hash/mtime/last-seen ID) before re-reading any source.
- Exit test: a two-agent task completes with no full re-reads of unchanged sources, verified from the ledger.

## Phase 3 — Courier federation, verified
- [ ] Courier packet format standardised across desks (packet in, typed brief back).
- [ ] Round-trip verification drill per desk before any desk is called "connected."
- Exit test: one authenticated round trip + revocation test per desk, logged. (Status of individual desks is recorded in their own repos, not claimed here.)

## Phase 4 — Standing automation audit
- [ ] Every bot/worker job inventoried with owner, cap, kill switch, and chartered surface.
- [ ] Fail-loop guard: jobs that hit an unchanged blocker three runs in a row go quiet and escalate once, instead of looping.
- Exit test: inventory complete; no running job lacks a named owner and stop path.

## Out of scope (by charter)
- Direct desk-to-desk access of any kind.
- Any spend, credential handling outside the approved flow, or production change without Fang's named approval.

*Build sprint 2026-12-24. Draft — Fang's tap to merge.*
