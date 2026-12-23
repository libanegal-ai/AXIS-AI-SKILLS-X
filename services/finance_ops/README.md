# AXIS Finance Operations & Settlement Control v1.0

Reference control plane for settlement evidence gates and maker-checker payout approvals.

## Features
- Settlement confirmation requires completed exception-free reconciliation.
- Provider evidence is verified by an injected trusted adapter and must match payout amount/currency.
- Payout approval requires eligibility and sufficient settled balance.
- Requester cannot approve; a third actor must authorise release.
- Eligibility and balance are rechecked at release authorisation.
- Release authorisation is instruction-only and explicitly does not move funds.
- Paid status requires verified provider/bank payout evidence.
- Atomic host callback for state and audit persistence.

## Host requirements
Durable transaction + audit, optimistic concurrency, idempotency, provider-specific evidence verification, tenant authorization, immutable evidence storage, and operational exception workflows.

## Exclusions
No provider/bank calls, transfer execution, deployed API/UI, KYC/AML/tax integration, or production database adapter.
