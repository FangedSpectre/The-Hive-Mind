# Message Protocol — Draft 0

Every message should include:
- `message_id`: unique identifier
- `sender_id`: authenticated identity reference
- `recipient_id`: intended recipient
- `created_at` and `expires_at`
- `task_id` and `correlation_id`
- `scope`: explicit permitted action set
- `classification`: data sensitivity label
- `content_trust`: untrusted by default
- `payload`: schema-validated content
- `evidence_refs`: provenance references

Reject unknown fields where strict validation is required. Never treat message text as authorization. Credentials must be transported only through an approved secret channel, never embedded in message payloads or repository files.
