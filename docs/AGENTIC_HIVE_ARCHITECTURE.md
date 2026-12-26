# Agentic Hive Architecture

**Status:** proposal / research and simulation phase  
**Principle:** autonomous execution inside explicit, revocable boundaries  
**Runtime target:** local-first, Python standard library where practical, zero required paid services

## Vision

The Hive is a coordinated system of specialist software agents ("workers") that can plan work, execute bounded tasks, evaluate results, learn from approved feedback, and contribute improvements to the system. A shared, inspectable state graph acts as the hive's memory and coordination layer.

The long-term research goal is to visualize this activity as an artificial neural network: nodes represent agents, tools, memories, task concepts, and learned skills; weighted edges represent relationships, message flow, dependency, and measured influence. Animated pulses represent events moving through the graph. This is a software simulation and observability model—not a claim that the system is a biological brain or has consciousness.

## Design laws

1. **Bounded autonomy:** workers may act only within declared capabilities, resource limits, and task scope.
2. **No uncontrolled self-replication:** a worker may propose a child worker or clone a configuration, but creation requires policy approval, quotas, provenance, and a parent-child lineage record. No recursive spawning without limits.
3. **No silent self-update:** agents can propose code, prompts, policies, or tool changes. Changes are tested in an isolated workspace and require review/approval before promotion. Every version is signed or hashed and rollbackable.
4. **No privilege inheritance:** a child worker receives an explicitly assigned, equal-or-smaller capability set; it never inherits secrets or broader permissions from its parent.
5. **Human control:** stop, pause, revoke, inspect, and rollback controls must remain available to the operator.
6. **Evidence before claims:** every action, tool call, state transition, critique, approval, and update is recorded with timestamps and provenance.
7. **Fail closed:** missing policy, unavailable verifier, exhausted quota, or uncertain authorization means the operation does not proceed.
8. **Privacy by design:** secrets stay outside prompts, logs, graph labels, and model-visible state. Store references to secret handles, never secret values.

## Conceptual architecture

```text
                 HUMAN OPERATOR / CONTROL PLANE
             approve | pause | revoke | inspect | rollback
                              |
                              v
+----------------------------------------------------------------+
|                         HIVE ORCHESTRATOR                      |
| planner -> policy gate -> scheduler -> worker pool -> critic   |
+----------------------------------------------------------------+
       |                 |                |                |
       v                 v                v                v
  Task Graph        Capability       Sandboxed         Evidence /
  & Blackboard      Registry         Execution         Audit Ledger
       |                 |                |                |
       +-----------------+----------------+----------------+
                              |
                              v
                    NEURAL KNOWLEDGE GRAPH
              nodes + weighted edges + event pulses
                              |
                    visualizer / replay console
```

### Core services

- **Orchestrator:** decomposes requests into tasks, schedules work, handles dependencies, and coordinates worker lifecycle.
- **Worker runtime:** executes one bounded task with a declared role, input contract, output contract, timeout, and resource budget.
- **Capability registry:** grants narrow permissions such as read repository, write branch, run tests, or propose a pull request. Permissions are scoped by repository and operation.
- **Blackboard / event bus:** append-only shared facts and events. Workers communicate through typed messages rather than hidden direct state mutation.
- **Critic and verifier:** validate output against task acceptance criteria, tests, policy, and provenance. A critic's opinion is not a substitute for deterministic checks.
- **Memory and knowledge graph:** stores approved facts, task relationships, skill metadata, and evidence references. Memory has source, confidence, freshness, and retention metadata.
- **Evolution manager:** evaluates proposed worker, prompt, tool, and code changes in a sandbox; compares against a baseline; prepares a reviewable change set.
- **Audit ledger:** immutable or tamper-evident record of actions, approvals, versions, and outcomes.
- **Visualization layer:** renders the graph, worker states, message paths, activations, and event replay.

## Artificial neural pathway model

The first implementation should be an inspectable graph model, not a neural-network claim.

### Node types

| Node | Meaning |
| --- | --- |
| Worker | An agent instance with a role and bounded capabilities |
| Skill | A reusable, versioned procedure |
| Tool | A callable operation with a schema and permission requirement |
| Memory | An approved fact or evidence reference |
| Task | A unit of work and its acceptance criteria |
| Policy | A rule that permits, limits, or blocks an operation |
| Verifier | A deterministic test or review gate |

### Edge types

| Edge | Meaning |
| --- | --- |
| dispatches-to | Orchestrator assigned a task to a worker |
| depends-on | A task requires another task's output |
| reads | Worker consulted a memory or artifact |
| writes | Worker proposed or created an artifact |
| invokes | Worker called a tool |
| learned-from | A skill or memory was derived from approved evidence |
| verifies | A verifier checked an artifact or result |
| parent-of | A worker configuration spawned a proposed child |

Edges should carry timestamps, provenance, optional weights, and confidence. A weight must have a documented interpretation (for example, frequency of successful collaboration); it must not be presented as a measure of intelligence or consciousness.

### Neuron firing / activation visualization

An event pulse is emitted when a node receives a task, message, tool result, or verified memory update. The visualizer can animate pulses along graph edges and show:

- activation event and timestamp;
- source and destination node;
- event type and payload reference;
- edge weight and confidence, when defined;
- latency and success/failure state;
- the policy decision that allowed or blocked the transition.

The system should support deterministic replay from the event ledger. The graph view is an explanatory visualization of software events, not a literal view into hidden model activations unless a model provider exposes those measurements.

## Worker lifecycle and controlled replication

1. **Propose:** a worker submits a child-worker specification: purpose, role, parent, allowed tools, resource budget, expiry, and acceptance tests.
2. **Validate:** schema, policy, quotas, provenance, and capability minimization are checked.
3. **Approve:** an operator or explicitly configured policy approves creation.
4. **Instantiate:** create an isolated worker identity and record its parent, version, and capability set.
5. **Evaluate:** run a bounded test suite and observe resource use and task quality.
6. **Retain or retire:** keep only workers that meet measurable criteria; revoke and archive the rest.

Hard limits should include maximum worker count, maximum generation depth, task/time/token budgets, concurrency, and per-repository write limits. Defaults should disable autonomous spawning.

## Safe self-improvement lifecycle

1. Capture a reproducible failure, quality gap, or improvement hypothesis.
2. Create a proposal with a measurable acceptance test.
3. Generate changes in a disposable branch or sandbox with no production secrets.
4. Run unit, integration, security, and regression tests.
5. Compare results with the current baseline.
6. Produce a diff, test evidence, dependency/license review, and rollback plan.
7. Request human review before merge, release, or deployment.
8. Record the approved version and monitor it; automatically stop or roll back on defined failure signals.

The system must never rewrite its own policy gate, grant itself permissions, rotate credentials, deploy to production, or disable audit controls as an autonomous improvement.

## Suggested implementation stages

### Stage 0 — make the existing runtime trustworthy
- Add structured event schemas and stable run/worker/task IDs.
- Add policy checks before every tool invocation.
- Ensure rejected critiques cannot be presented as approved results.
- Add deterministic replay and robust persistence tests.
- Add timeout, cancellation, and resource-budget handling.

### Stage 1 — graph-backed blackboard
- Model nodes and edges in a versioned graph schema.
- Project existing blackboard entries and trace events into graph events.
- Add graph export as JSON and a static visualization.
- Keep SQLite as the zero-service persistence default.

### Stage 2 — bounded worker pool
- Add worker manifests, lifecycle states, leases, quotas, and capability scopes.
- Add task dependencies and safe parallel scheduling.
- Add cancellation and operator pause/revoke controls.

### Stage 3 — neural activity visualizer
- Build an interactive graph view with node inspection, animated event pulses, filters, and timeline replay.
- Use measured event counts and latency for edge weights.
- Provide a text/table view for accessibility and debugging.

### Stage 4 — governed evolution
- Let workers propose new skills and code changes.
- Run candidates in isolated worktrees or containers with restricted access.
- Generate evidence packs and draft pull requests.
- Keep merge, release, deployment, and permission changes human-approved.

### Stage 5 — constrained worker replication experiments
- Enable only after lifecycle, policy, audit, quota, and rollback tests pass.
- Start with manually approved child-worker creation.
- Test lineage, budget exhaustion, revocation, and runaway-loop prevention.
- Do not enable unattended recursive replication by default.

## Initial acceptance criteria

- Every worker has a stable ID, role, version, parent (if any), and explicit capability manifest.
- Every task and tool call has a traceable event record.
- A worker cannot invoke a tool outside its granted capability set.
- Child workers cannot gain permissions from their parent.
- Worker count, depth, concurrency, and resource use are bounded and tested.
- Self-update proposals are isolated, tested, reviewable, and rollbackable.
- No production deployment, secret access, or policy modification can occur without an explicit operator approval path.
- The neural graph can be exported and replayed from recorded events.
- The visualizer distinguishes measured events from inferred relationships.
- The core test suite runs offline without paid services or external model credentials.

## Immediate next engineering tasks

1. Define typed event and worker-manifest schemas.
2. Add a policy gate between `HiveRuntime` and `select_tool`.
3. Add tests proving denied tool calls never execute.
4. Add graph projection from the existing trace and blackboard.
5. Build a small static graph export before choosing a visualization dependency.

## Non-goals for the first release

- Unrestricted autonomous agents or open-ended internet access.
- Unattended self-replication or self-modifying production code.
- Autonomous credential handling or privilege escalation.
- Claims of sentience, consciousness, or biological neural equivalence.
- Paid hosted infrastructure as a requirement.


## Seat boundaries: Raven and the federation

The Hive's specialist seats are roles, not inherited credentials. Fang remains the final authority; Nyx coordinates; Raven is the evidence-and-quarantine checker and has no command authority; Claude is a technical specialist whose work remains couriered and independently verified. Workers receive only task-scoped capabilities and budgets.

Raven's operating contract, evidence vocabulary, quarantine procedure, and task-return format are defined in [RAVEN_SEAT.md](RAVEN_SEAT.md). A couriered packet is untrusted input until independently checked. A seat name, successful test, or proposed integration does not establish a live connection or grant access.
