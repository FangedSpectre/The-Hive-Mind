# Hive Mind Threat Model

Assets: identity records, task payloads, tool permissions, evidence, user data, and service credentials.

Threats: spoofed identity, prompt injection in retrieved content, privilege escalation through routing, replay or stale execution, secret leakage, malformed messages, and confused-deputy behavior.

Controls: authenticated identities, allowlisted capabilities, scoped short-lived grants, expiry and replay protection, schema validation, output filtering, redacted logs, human approval, and auditable denial behavior.

A passing schema validator does not establish message truth, sender intent, or safety. Review remains mandatory.