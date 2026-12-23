# The Hive Mind — Roadmap

> SCAFFOLD — phased checklist only, not a commitment or a finished plan.

## Phase 0 — Bones
- [x] Runtime package (`hive/`) and CLI entry point (`hive = hive.cli:main`)
- [x] Runtime documentation in `docs/RUNTIME.md`
- [x] Test suite under `tests/`
- [x] This scaffold: OVERVIEW / ROADMAP / ARCHITECTURE, LICENSE
- [ ] TBD — needs Fang/Raven input: confirm this roadmap's phases

## Phase 1 — Prototype hardening
- [ ] Run the full test suite and record results with denominators
- [ ] Reconcile top-level README.md (three-houses framing) with the runtime description in `pyproject.toml` / `docs/RUNTIME.md`
- [ ] TBD — needs Fang/Raven input: prototype success criteria

## Phase 2 — Planned extensions (from docs/RUNTIME.md)
- [ ] Pluggable agent backend so a model can sit behind `WorkerAgent`
- [ ] `--replay` flag to re-run a recorded trace for regression testing

## Phase 3 — Beyond prototype
- [ ] TBD — needs Fang/Raven input: any network/distributed-queue work (docs/RUNTIME.md notes the SQLite queue is single-machine by design)
- [ ] TBD — needs Fang/Raven input: production criteria, if any
