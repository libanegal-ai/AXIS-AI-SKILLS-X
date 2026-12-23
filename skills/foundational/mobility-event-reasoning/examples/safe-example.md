# Synthetic Example

All events below are invented and are not a real incident record.

## Input concept
```json
{
  "request_id": "demo-fnd005-01",
  "declared_use": "informational",
  "events": [
    {
      "event_id": "evt-002",
      "entity_id": "synthetic-asset-01",
      "event_type": "status_reported",
      "occurred_at": "2026-12-20T10:15:00+00:00",
      "source_reference": "synthetic://system/event-2",
      "assertion_status": "system_reported"
    },
    {
      "event_id": "evt-001",
      "entity_id": "synthetic-asset-01",
      "event_type": "operator_note",
      "occurred_at": "2026-12-20T10:00:00Z",
      "source_reference": "synthetic://operator/note-1",
      "assertion_status": "user_reported",
      "related_event_ids": ["evt-002"]
    }
  ]
}
```

## Expected interpretation
- The timeline orders evt-001 before evt-002 by supplied occurrence time.
- The related-event identifier is retained as a reference, not a causal assertion.
- No claim is made that evt-001 caused evt-002.
- Source assertions remain unverified.
