# AXIS Finance Operations & Automated Settlement Control Engine v1.0

**Document ID:** AXIS-FOC-001  
**Date:** 23 December 2026  
**Status:** Reference control-plane implementation; production adapters, policy approval and independent reviews remain open.

## 1. Purpose
Coordinate incoming provider settlement evidence, reconciliation gates, publisher payout eligibility, maker-checker approvals and final provider-confirmed payout status. This is a control plane, not a payment processor and not a funds-transfer service.

## 2. Controlled lifecycle
1. Import and preserve provider settlement evidence through an authorised provider adapter.
2. Complete reconciliation; settlement confirmation is blocked if any exception remains.
3. Verify provider/account, evidence digest, amount and currency through a trusted host verifier.
4. Check publisher eligibility and authoritative settled balance.
5. Payout requester (maker) cannot approve their own request.
6. Independent checker approves the payout.
7. A third actor authorises release; requester and checker cannot authorise release.
8. Balance and eligibility are rechecked immediately before release authorisation.
9. The engine records an instruction-only authorisation. It does not send money.
10. A provider/bank confirmation adapter may mark paid only after independently verifying payout reference, amount, currency and evidence digest.

## 3. Control states
- Settlement: unconfirmed → confirmed (only with completed, exception-free reconciliation and verified matching evidence).
- Payout: requested → approved → release_authorized → provider-confirmed paid.
- Failure, cancellation, dispute, return, partial payment and recall workflows require separate controlled transitions and are not inferred by this baseline.

## 4. Separation of duties
The request creator, payout approver and release authoriser must be three distinct actors. Each operation requires explicit permission, tenant scope, current payout state and atomic state+audit commit. Production implementation must use database optimistic concurrency/version checks and idempotency keys to prevent concurrent approvals or duplicate release authorisations.

## 5. Evidence and audit
Store evidence hash, provider, provider account/reference, amount, currency, verification timestamp, reconciliation ID, actor and state version. Never store provider secrets, raw bank credentials or unnecessary personal data in audit. Host verifier must authenticate the evidence source; a user-supplied hash alone is not proof.

## 6. APIs (proposed)
- POST /v1/finance/settlements/{payout_id}/confirm
- POST /v1/finance/payouts/{payout_id}/approve
- POST /v1/finance/payouts/{payout_id}/authorize-release
- POST /v1/finance/payouts/{payout_id}/confirm-paid

These are interface proposals only. All calls require authenticated tenant context, scoped permissions, idempotency, durable audit and maker-checker enforcement.

## 7. Acceptance tests
Tests cover reconciliation exceptions, evidence verification, amount/currency mismatch, requester self-approval, insufficient balance, ineligible publisher, distinct checker and release authoriser, balance recheck, instruction-only release, provider confirmation, failed atomic audit and tenant scope.

## 8. Release gates
1. Approve finance policy, chart-of-accounts mapping and payout governance.
2. Implement provider-specific signed settlement and payout confirmation adapters.
3. Implement durable transactions, optimistic locking, idempotency and evidence storage.
4. Integrate trusted publisher eligibility/KYC/sanctions/tax controls where legally applicable.
5. Perform independent finance, legal, privacy and security review.
6. Test provider sandbox, reconciliation exceptions, concurrent requests, duplicate callbacks and operational recovery.
7. Obtain owner sign-off before controlled deployment.

## 9. Limitations
No live provider/bank integration, money movement, deployed API, user interface, durable database adapter, actual KYC/AML/sanctions/tax checks or legal/financial assurance is implemented. SQL is a proposed schema only. A successful test suite does not establish production readiness.
