# Hive Mind Architecture

```mermaid
flowchart LR
  U[Human request] --> P[Planner]
  P --> A[Approval gate]
  A --> D[Dispatcher]
  D --> W1[Worker A]
  D --> W2[Worker B]
  W1 --> L[Evidence ledger]
  W2 --> L
  L --> H[Human review]
```

## Components
- Registry: declared identities and capability metadata.
- Planner: creates bounded task proposals.
- Policy gate: checks scope, identity, permissions, and expiry.
- Dispatcher: invokes only approved tools.
- Worker: performs one bounded task.
- Evidence ledger: records inputs, outputs, and verification.
- Human reviewer: accepts, rejects, or requests revision.

This is a target architecture, not a deployed system.
