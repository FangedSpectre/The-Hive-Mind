# The Queen's Hive — Product Brief

## Identity
**Name:** The Queen's Hive  
**Parent project:** The Hive-Mind  
**Tagline:** One Queen. Many Minds. Governed Evolution.

The Queen is the central orchestration identity. The Hive is a coordinated ecosystem of specialist agents. The Neural Web is the inspectable graph of workers, tools, memories, tasks, policies, and verified relationships.

## Experience pillars
- **The Queen:** strategic coordinator with a recognizable, mischievous voice and clear operator-facing explanations.
- **The Drones:** named specialist workers with narrow jobs and explicit capability manifests.
- **The Nursery:** proposal and controlled creation flow for new worker configurations.
- **The Neural Web:** graph visualization with animated event pulses and replayable history.
- **The Evolution Chamber:** isolated experiments, test evidence, versioned proposals, and human-reviewed pull requests.

## Visual direction
- Palette: near-black, crimson, electric blue, cyan, and restrained silver.
- Motifs: crown, hive geometry, neural pathways, luminous nodes, drone silhouettes, command chamber.
- Tone: theatrical, witty, formidable, protective, and legible.
- Use broad genre inspiration without copying distinctive characters, logos, or protected artwork from existing franchises.

## Functional boundary
The first browser experience is a local simulation. It does not connect to GitHub, execute code, call models, access secrets, or create real agents. Its purpose is to make the system concept visible and testable.

Real workers must be introduced later through explicit manifests, scoped permissions, quotas, timeouts, audit events, and operator pause/revoke controls. Replication begins as a proposal workflow, not unattended recursive spawning. Self-improvement creates isolated candidate changes and draft pull requests; it cannot change its own policy gate, grant itself permissions, or deploy to production.

## Milestones
1. **Identity and prototype:** Queen's Hive visual language, vector key art, interactive neural graph simulation.
2. **Event graph:** typed events, stable IDs, graph projection from the runtime trace, JSON export, deterministic replay.
3. **Worker manifests:** role, version, parent lineage, capabilities, quotas, expiry, and lifecycle state.
4. **Policy-enforced execution:** policy gate before every tool invocation; denial tests; operator cancellation and revocation.
5. **Evolution workflow:** sandboxed proposals, baseline comparison, tests, dependency/license checks, evidence pack, human review.
6. **Controlled worker creation:** manual approval, quotas, lineage, depth limits, and runaway-loop tests.

## First-release acceptance criteria
- No worker can call a tool outside its explicit capability set.
- Worker count, concurrency, task duration, and resource budgets are enforced.
- Child workers receive no inherited secrets or broader permissions.
- Every action and policy decision is recorded with provenance.
- Proposed self-updates are isolated, tested, reviewable, and rollbackable.
- Neural visualization is derived from recorded events, not fabricated internal activations.
- Offline tests pass without paid services or external credentials.

## Prototype
Open web/index.html in a modern browser. It is dependency-free and runs locally.
