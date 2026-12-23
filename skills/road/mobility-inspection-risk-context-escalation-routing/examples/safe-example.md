# Safe illustrative example

This synthetic example demonstrates matching an explicitly supplied concern label to a caller-provided route. It is not a risk assessment, safety decision, or real escalation.

## Input assumptions
The organisation has independently approved a routing directory for this illustration.

Concern:
- ID: `C-17`
- Supplied category: `documentation_gap`
- Statement: “The inspection attachment is not present in the supplied case file.”
- Source reference: `CASE-2026-017`

Approved route entry supplied by caller:
- Route ID: `ROUTE-DOC-01`
- Accepted category: `documentation_gap`
- Destination role: `Records Review Team`
- Owner reference: `ORG-ROLE-RECORDS-REVIEW`
- Human confirmation required: `true`

## Illustrative output

```json
{
  "request_id": "EXAMPLE-01",
  "routing_results": [
    {
      "concern_id": "C-17",
      "outcome": "route_suggestion_available",
      "source_reference": "CASE-2026-017",
      "matched_route_ids": ["ROUTE-DOC-01"],
      "destination_role_suggestion": "Records Review Team",
      "reason": "The caller-supplied documentation_gap label matches one supplied route entry. The route directory and its approval have not been independently authenticated.",
      "human_confirmation_required": true
    }
  ],
  "human_review_required": true,
  "notifications_sent": false,
  "dispatch_performed": false,
  "limitations": [
    "This is a routing suggestion only, not an assessment of risk or urgency.",
    "A human must confirm the route and determine any next step."
  ]
}
```

## Interpretation boundary
The result does not mean the missing attachment is safety-critical, that a particular action is required, or that any individual has been notified.
