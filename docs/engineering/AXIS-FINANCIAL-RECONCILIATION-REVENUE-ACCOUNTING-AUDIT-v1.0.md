# AXIS Financial Reconciliation, Revenue Accounting & Audit Infrastructure v1.0

**Document ID:** AXIS-FRA-001  
**Date:** 23 December 2026  
**Status:** Reference implementation and conformance tests; production adapters and finance/legal approval remain open.

## 1. Objective
Provide a reliable accounting and reconciliation layer after the existing marketplace commerce and payment-event foundations:

Payment event → commercial allocation → double-entry journal → provider settlement statement → reconciliation exceptions → reviewed close → publisher payable balance → payout authorisation.

This service does not duplicate listing, per-call metering, webhook verification or payout request orchestration.

## 2. Accounting model
All amounts are integer minor units and each journal balances per currency. Capture journal example:
- Debit provider receivable: gross customer payment.
- Credit tax payable: applicable tax amount.
- Credit processor fee payable: provider fee withheld at settlement.
- Credit publisher payable: publisher share of distributable net.
- Credit platform revenue: platform share of distributable net.

Distributable net = gross − tax − processor fees. Publisher share is calculated using configurable basis points; platform receives the rounding remainder. The existing 80/20 setting is illustrative only and requires signed owner-approved terms.

Settlement journal:
- Debit bank cash: gross less processor fee.
- Debit processor fee payable: provider fee.
- Credit provider receivable: gross amount cleared.

The chart of accounts, revenue recognition, tax treatment, reserves, FX and payout liabilities require finance/accounting approval. This reference is not a complete general ledger or accounting opinion.

## 3. Append-only journals
Journals have tenant, unique journal ID, source type/reference and canonical SHA-256 payload digest. Same ID/same content is an idempotent replay; same ID/different content is rejected. Journal entries are never edited or deleted; corrections use linked reversal journals that swap debit and credit directions.

The host must enforce database-level uniqueness and atomically persist journal header, lines and audit event in one transaction. A callback returning success must mean commit has completed.

## 4. Reconciliation
Normalised provider statement lines are compared against expected internal settlement lines by provider transaction reference, currency, transaction identity, direction and amount. Outcomes:
- matched
- amount_mismatch
- reference_mismatch
- provider_only
- ledger_only

Every exception remains visible for human review; the service does not auto-adjust journals or silently discard variances. Duplicate provider references and mixed-provider inputs are rejected. Production needs provider statement ingestion, source-file hashing, account mapping, timezone/cut-off policy, FX handling, fee and reserve matching, partial settlement support, chargeback/refund matching and reviewer sign-off.

## 5. Revenue and publisher reporting
Account-level balances should be derived from posted journal lines, not mutable counters. Publisher payable must exclude unsettled, reserved, disputed, refunded, chargeback and compliance-held amounts. Payout eligibility must consume a settled and reconciled balance from the authoritative ledger. Do not treat a payout request as a completed transfer.

## 6. Audit and controls
Every journal and reconciliation completion requires an atomic audit event with tenant, actor, request/correlation IDs, source references, payload hash, counts and timestamp. Do not include payment credentials, bank account details, raw provider secrets or unnecessary personal information in audit payloads. Use existing AXIS tenant audit infrastructure where correctly configured; this service exposes host callbacks rather than a duplicate audit store.

## 7. Security and data boundaries
The host authenticates tenant and actor context, enforces least privilege and database RLS, validates provider account ownership, protects imported statement evidence, restricts finance actions with maker-checker approvals and applies retention/privacy controls. SQL migration requires PostgreSQL/security review and integration with existing tenant context functions.

## 8. Acceptance tests
Tests cover balanced capture and settlement journals, net revenue split arithmetic, invalid fee rejection, multicurrency balancing, idempotent journal posting, conflicting journal IDs, reversal journals, matched and exception reconciliation, reconciliation idempotency, duplicate references, provider mismatch and failed atomic commit handling.

## 9. Release gates
1. Approve chart of accounts and revenue-recognition policy with qualified finance/accounting review.
2. Confirm publisher/platform contractual share, tax treatment, refunds, chargebacks and reserves.
3. Implement durable PostgreSQL adapters and run migrations in controlled non-production environment.
4. Integrate verified provider settlement/balance reports and preserve source evidence/hash.
5. Implement FX, cut-off, partial settlement, dispute, reserve and exception workflows.
6. Add maker-checker approvals, close controls and independent audit/security review.
7. Run sandbox and production-like reconciliation tests; obtain owner sign-off.

## 10. Status
Reference accounting and reconciliation logic only. No live accounting, tax compliance, financial audit, provider statement integration, bank reconciliation, settlement confirmation or payout availability is claimed. Existing Skill commercial rights gates remain mandatory.
