# AXIS Roadside Assistance & Breakdown Coordination v0.1.0

Clean-room first-party Skill for structuring roadside assistance requests.

## Capabilities
- Validates request type, reported status, jurisdiction/source references and timestamp.
- Preserves urgency only as caller-reported metadata; does not assess severity.
- Produces deterministic SHA-256 record digest.
- Requires human operator review.

## Safety and privacy boundaries
No dispatch, provider assignment, emergency escalation, calls/messages, payment, live location sharing, vehicle/person identification or location tracking. Personal identifiers and precise location are excluded from this Skill's payload and must not be placed in opaque reference fields.

This is not an emergency service. Emergency situations must use the locally authorised emergency channel. A separate host application must establish lawful basis, explicit consent where required, secure contact/location processing, access control, tenant isolation, audit and retention.

Caller/source data is not authenticated. Synthetic fixtures only. Draft/test status; not production or emergency-service approval.

## Tests
```sh
python -m unittest discover -s tests -v
```
