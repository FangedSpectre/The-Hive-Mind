# Hive Mind Threat Model

## Assets
Identity records, task payloads, tool permissions, evidence, user data, and service credentials.

## Threats
- Spoofed agent identity.
- Prompt injection in retrieved content.
- Privilege escalation through task routing.
- Replay or stale task execution.
- Secret leakage through logs and artifacts.
- Malformed or oversized messages.
- Confused-deputy behavior in tool adapters.

## Controls
Authenticated identities, allowlisted capabilities, scoped short-lived grants, expiry and replay protection, schema validation, output filtering, redacted logs, human approval, and auditable denial behavior.

## Residual risk
A passing schema validator does not establish message truth, sender intent, or safety of the requested action. Review remains mandatory.
