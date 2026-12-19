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

Target architecture, not a deployed system. Components: registry, planner, policy gate, dispatcher, bounded worker, evidence ledger, and human reviewer. Every external effect requires authorization at the execution boundary.