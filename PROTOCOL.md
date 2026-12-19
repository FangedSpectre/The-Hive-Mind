# Message Protocol — Draft 0

Every message should include message_id, authenticated sender_id, recipient_id, created_at, expires_at, task_id, correlation_id, explicit scope, classification, trust label, schema-validated payload, and evidence references.

Reject unknown fields where strict validation is required. Never treat message text as authorization. Credentials must be transported only through an approved secret channel, never embedded in payloads or repository files.