# Queen's Hive Perception and Browser Architecture

**Status:** design proposal  
**Purpose:** give the Queen grounded visual and web perception, with specialist agents that can inspect and operate approved browser sessions.

## Product requirement

The Queen must be able to:
- Interpret user-provided images and screenshots, including interface state, charts, diagrams, and visible errors.
- Inspect web pages through structured page information such as the accessibility tree and DOM, where available.
- Use screenshots when visual layout, canvas content, or rendered state cannot be understood from structured page data alone.
- Coordinate specialist agents for research, visual inspection, accessibility, testing, and browser workflows.
- Explain what evidence supports each conclusion and distinguish observed facts from inference.

This is a perception and tool-use system, not a claim of human-like consciousness or unrestricted awareness.

## Perception pipeline

1. **Acquire:** receive an explicitly supplied image, an approved browser screenshot, or structured page snapshot.
2. **Normalize:** record source, timestamp, session, viewport, URL origin, and permitted scope. Strip credentials and sensitive page fields from logs.
3. **Interpret:** extract visible text, layout regions, controls, landmarks, chart structure, and relevant visual elements.
4. **Ground:** attach every observation to a source region, DOM node, accessible name, or screenshot coordinate when possible.
5. **Assess:** mark each result as observed, inferred, uncertain, stale, or unavailable.
6. **Plan:** ask the Queen orchestrator to create bounded tasks for relevant specialist workers.
7. **Verify:** re-check page state after an action and record evidence of the outcome.

### Evidence record

Each perception result should include:
- `source_type`: user_image, browser_screenshot, accessibility_tree, or dom_snapshot;
- `captured_at`, `session_id`, and sanitized origin;
- `viewport` and screenshot reference when applicable;
- observations with evidence references and confidence;
- uncertainty and missing-data notes;
- retention classification.

Do not store raw screenshots or page contents by default. Retain only what the task needs, under an explicit retention policy.

## Browser agent boundary

The browser adapter is a separate tool service. A worker receives a short-lived session lease and an explicit allow-list:
- permitted origins and URL patterns;
- permitted actions, such as navigate, inspect, click, type, or download;
- blocked actions, such as submitting payments, changing account security, deleting data, or publishing content unless separately approved;
- maximum navigation count, time, and resource budget;
- allowed data classes and redaction rules.

The adapter must not expose cookies, passwords, session tokens, or browser profile secrets to model prompts, worker memory, screenshots, or audit logs.

## Human approval gates

Require explicit approval immediately before consequential actions, including:
- sending messages or submitting forms;
- purchases, payments, or financial transfers;
- publishing, deleting, or changing access;
- account/security changes;
- production deployments or changes to live infrastructure.

Reading a page and preparing a proposed action are distinct from submitting it. A prior approval must not be reused for a different action, origin, or scope.

## Multi-agent perception team

| Specialist | Responsibility | Output |
| --- | --- | --- |
| Scout | Discover and map allowed web sources | Source map with URLs and freshness |
| Vision | Interpret screenshots, diagrams, and rendered UI | Grounded visual observations |
| DOM Reader | Inspect semantic structure and accessibility | Page outline and control inventory |
| Navigator | Carry out approved browser steps | Action trace and resulting state |
| Verifier | Re-check outcomes and acceptance criteria | Evidence-backed pass/fail report |
| Warden | Enforce policy, scope, and approval gates | Allow/deny decision with reason |
| Queen | Decompose, prioritize, coordinate, and explain | Plan, assignments, and final synthesis |

Workers communicate through typed tasks and event records. The Queen cannot bypass Warden decisions. A worker's report is not treated as verified until the Verifier checks its evidence.

## Interface: Queen's command surface

The command surface should provide:
- a live neural graph showing agents, tasks, tools, memories, and evidence;
- a browser viewport preview only for an explicitly connected and approved session;
- a task timeline with action, observation, policy decision, and verification events;
- an evidence drawer linking claims to screenshots or page nodes;
- visible pause, cancel, revoke, and approval controls;
- a text-only accessible mode.

Never imply the Queen sees the user's device or browser unless a supported connection or supplied screenshot actually provides that view.

## Delivery stages

1. **Offline perception fixtures:** test with supplied screenshots and saved HTML fixtures; no network or credentials.
2. **Grounded visual analysis:** produce structured observations tied to screenshot regions.
3. **Read-only browser inspection:** inspect approved pages and accessibility structure.
4. **Approved navigation:** add scoped clicks and typing with action traces.
5. **Verified workflows:** add before/after checks and approval gates for consequential actions.
6. **Multi-agent coordination:** route perception, navigation, and verification tasks through the Queen orchestrator.

## Acceptance criteria

- Every observation identifies its source and capture time.
- The system labels inference and uncertainty instead of presenting guesses as visual facts.
- Browser sessions are scoped by origin, actions, duration, and data class.
- Credentials and session secrets never enter model-visible state or audit records.
- Consequential browser actions require action-specific approval.
- Every action has a trace and a post-action verification result.
- The operator can pause, cancel, and revoke a session.
- Offline tests cover malformed snapshots, stale evidence, denied actions, and redaction.
- The interface never claims access to a screen or browser that is not actually connected.

## Non-goals

- Covert monitoring or continuous screen capture.
- Unrestricted browsing or unattended account operation.
- Autonomous purchases, payments, publishing, or production changes.
- Claims of sentience, omniscience, or access to hidden device state.
