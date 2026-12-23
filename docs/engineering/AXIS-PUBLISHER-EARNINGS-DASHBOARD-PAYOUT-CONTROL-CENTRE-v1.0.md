# AXIS Publisher Earnings Dashboard, Financial Reporting & Payout Control Centre v1.0

**Document ID:** AXIS-PFPC-001  
**Date:** 23 December 2026  
**Status:** Read-model reference service and API contract; no deployed user interface or live financial adapters.

## 1. Purpose
Give each authorised publisher a scoped view of earnings, refunds, chargebacks, fees, unsettled amounts, holds, payouts and available balance. Provide a finance-operations control model without exposing another publisher's data or turning a payout request into a claim that money has transferred.

## 2. Dashboard views
- Overview: gross earned, refunds, chargebacks, tax withheld, processor fees, net publisher revenue.
- Balance: settled/available, unsettled, reserved/disputed/compliance hold.
- Payouts: requested, approved, processing, submitted, paid/settled, failed, rejected, cancelled.
- History: date, currency, payout reference, amount, status, settlement reference.
- Statements: downloadable period report and reconciliation exceptions, only after an authorised adapter is connected.
- Finance operations: exception queue, maker-checker review, payout eligibility, provider reconciliation state and audit trail.

## 3. Balance definitions
Available balance is not a mutable counter. It must be derived from authoritative posted journal entries and payout records:
publisher payable credits − refunds − chargebacks − paid payouts − pending payouts − unsettled amounts − reserved/disputed/compliance holds, floored at zero.
The reference read model is conservative and uses only explicit status/account mappings. Unknown statuses or out-of-scope rows fail closed.

The current service is a reference aggregation contract. A production finance team must confirm exact chart-of-accounts semantics and ensure that the same monetary amount is not double-counted across gross, payable, refund, chargeback, settlement and payout accounts.

## 4. Access control and privacy
Every request is tenant- and publisher-scoped. Host authorization must validate actor membership, finance role, publisher relationship and tenant context. Do not accept publisher IDs from the browser as proof of access. Database adapters must enforce RLS and parameterized queries. Every dashboard/history read requires an audit event. Never expose bank account numbers, provider secrets, payment credentials or full KYC data in dashboard responses.

## 5. Payout control states
A payout lifecycle is displayed as:
requested → approved → processing → submitted → paid/settled.
Alternative terminal states: rejected, failed, cancelled.
Only a verified provider settlement or bank confirmation adapter may mark a payout paid/settled. A request, approval, webhook receipt or provider API acceptance alone is not proof of final funds receipt.

The dashboard is read-only in this release. Payout create/approve/release controls must be separate privileged commands with maker-checker separation, eligibility re-check, sanctions/KYC gates where applicable, destination verification, idempotency, durable audit and provider confirmation.

## 6. Reports
Required report dimensions: publisher, tenant, currency, period, Skill/listing, transaction, refund/chargeback, tax/fee, settlement, payout and reconciliation status. Export format and accounting cut-off require finance policy. FX conversions must preserve source currency, rate source, rate timestamp and rounding.

## 7. API contract (proposed)
- GET /v1/publishers/{publisher_id}/finance/earnings?currency=USD
- GET /v1/publishers/{publisher_id}/finance/payouts?currency=USD&status=
- GET /v1/publishers/{publisher_id}/finance/statements?period=
- GET /v1/finance/reconciliation/exceptions?provider=&status=
- POST /v1/finance/payouts/{payout_id}/approve (maker-checker; privileged)
- POST /v1/finance/payouts/{payout_id}/release (dual approval; idempotent)

These are design contracts, not deployed endpoints. All commands require authenticated actor, tenant context, permission checks, CSRF protections where applicable, rate limits, idempotency and audit.

## 8. Release gates
1. Confirm chart of accounts, revenue allocation, publisher balance formula and reporting cut-offs with finance/accounting review.
2. Implement durable, tenant-aware ledger and payout read adapters; verify SQL queries against RLS.
3. Integrate provider settlement and bank confirmation evidence.
4. Implement maker-checker approvals, payout destination verification and compliance holds.
5. Build and test web UI, exports, accessibility, pagination and localization.
6. Test cross-tenant and cross-publisher access, reconciliation edge cases, concurrent payout requests and replay protection.
7. Independent security review, finance sign-off and controlled deployment.

## 9. Status and exclusions
The Python service and automated tests provide a reference read model only. No frontend dashboard, live API, statement export, provider/bank integration, payout approval/release execution, live balance, financial audit, tax advice or production readiness is claimed. Skill commercial licensing and third-party rights gates remain mandatory.
