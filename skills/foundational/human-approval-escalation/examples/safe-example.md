# FND-008 Safe Example

Synthetic example only. No real person, organisation or operational request is represented.

```json
{
  "request_id": "demo-request-008",
  "approval_requests": [
    {
      "approval_id": "demo-approval-1",
      "action": "publish_synthetic_report",
      "risk_level": "moderate",
      "requester_id": "synthetic-requester",
      "required_role": "technical_reviewer",
      "decision": "approve",
      "approver_id": "synthetic-reviewer",
      "approver_role": "technical_reviewer",
      "reason": "Synthetic example reviewed",
      "evidence_references": ["synthetic://evidence/report-1"]
    }
  ]
}
```

Expected outcome: the decision is returned as `approved` because the supplied approver differs from the requester and the supplied role exactly matches the required role. This is not authentication or proof of real authority; the host must independently verify both.
