# AXIS Permissions, Policy & Human Approval Engine v0.1.0

A deny-by-default decision component for AXIS Skill execution. It evaluates tenant boundaries, authenticated permissions, data classifications, MFA and authentication age, per-call cost, aggregate spending budget, call quotas, and optional human approval before a caller dispatches work to the Skills Runtime.

## Decision contract

SkillPolicyEngine.evaluate returns an auditable allow decision only after every applicable check passes. Any failed check raises SkillPolicyError; callers must treat that as a hard denial and must not execute the Skill. A successful policy decision is not a certification or guarantee that downstream actions are safe.

## Trusted adapter contracts

- policy_get(tenant_id, skill_id, skill_version): authoritative tenant policy with active status, Skill/version selector, allowed scopes/data classes, max_cost_per_call_minor, max_spend_minor, max_calls, currency, period_key, MFA and authentication-age requirements, and optional human_approval_required.
- usage_get(tenant_id, period_key): authoritative tenant-scoped calls and spend_minor counters. The host must update these atomically. This read-only check is not a concurrency-safe quota reservation.
- approval_get(tenant_id, approval_reference): authenticated approval record. Mandatory approval is checked for tenant, status, exact Skill/version, exact canonical input digest, expiry, a distinct approver and MFA. The host must authenticate approval creation independently.
- audit_append(event): must durably append the allow decision. If audit append fails, the engine fails closed. Denials must be captured by host security telemetry; this version does not persist denial events itself.

## Currency and quota semantics

Costs are integer minor units (for example, GBP pence); floating-point money is rejected. Policy currency must match request currency. A host must reserve usage atomically before execution and settle actual usage afterwards. This engine's quota read alone cannot prevent concurrent requests exceeding a budget.

## Security boundaries and limitations

- Tenant and actor UUIDs are taken from the authenticated AXIS principal; caller-supplied tenant IDs are not accepted.
- No policy database, approval UI, identity provider, billing ledger, quota reservation, or live connector is included.
- Adapter correctness, transaction isolation, policy administration, approval capture, clock synchronisation and durable audit are host responsibilities.
- Unit tests use fake adapters. No live database, concurrency test, penetration test, production deployment or independent security review is claimed.
- This component does not replace legal, regulatory, safety or human review.
