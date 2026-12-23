# AXIS Global Payment, Subscription, Settlement & Publisher Payout Infrastructure v1.0

**Document ID:** AXIS-PSP-001  
**Date:** 23 December 2026  
**Status:** Provider-neutral reference implementation and conformance tests; live provider integration, durable adapters and financial/legal release gates remain open.

## 1. Purpose
This layer extends the existing Marketplace and per-call metering service without duplicating listing or usage functions.

Target flow:

Registry → Marketplace → Checkout Adapter → Provider Payment → Verified Webhook Inbox → Entitlement → Usage Metering → Revenue Ledger → Settlement Reconciliation → Publisher Payout Request → Provider Payout Adapter.

## 2. Boundaries
Provider-neutral reference only. It does not initiate live charges, store card/bank credentials, hold customer funds, issue live subscriptions, calculate taxes, execute refunds or transfer money. A valid webhook signature proves message integrity under its configured signing scheme, not final settlement or irrevocable receipt of funds.

## 3. Reference implementation
The payments service provides HMAC-SHA256 raw-body verification with timestamp tolerance and size limits; provider/event-ID idempotency; strict success/refund/chargeback mapping; balanced journal validation; subscription state updates; and payout eligibility checks using host-supplied settled balances. Provider-specific signature formats require separate adapters.

## 4. Accounting controls
Amounts use positive integer minor units. Journal entries balance per transaction and currency. Refunds/chargebacks are append-only reversal/expense entries; originals are never mutated. Tax, fees, FX, reserves, chargeback liabilities, publisher share and platform share need finance-reviewed account mappings. This release does not provide a complete general ledger or accounting policy.

## 5. Subscription lifecycle
States: trialing, active, past_due, paused, cancelled, expired. State updates record tenant, subscription, provider event reference and billing period. Cancellation/expiry cannot be silently reactivated; a new subscription is required. Production must add proration, grace periods, dunning, retries, plan changes, cancellation-at-period-end, failed-renewal handling and provider reconciliation.

## 6. Settlement and reconciliation
Production reconciliation compares provider balance transactions and payouts with the immutable AXIS ledger by provider account, currency and settlement date. Unmatched, duplicate, delayed, reversed and FX entries enter an exception queue. Settlement status must come from provider balance/settlement reports or verified bank records, not merely a signed event.

## 7. Publisher payout controls
Payout requests require host-confirmed eligibility and sufficient settled available balance. Before transfer, verify publisher identity, tax information, sanctions/AML requirements where applicable, beneficial ownership, destination ownership, reserves/holds, minimum thresholds, currency support and maker-checker approval. Completion requires provider/bank evidence.

## 8. Security and durability
Host authenticates tenant/publisher context. Require TLS, provider-specific signature verification, key rotation, replay protection, durable inbox/outbox, atomic idempotency, provider-account mapping, secret management, rate limits, anomaly detection, tenant-aware database controls and immutable audit. Minimise personal/payment data in logs.

## 9. CI tests
Tests cover valid/invalid signatures, replay-window enforcement, duplicate signature fields, webhook idempotency, event-ID collision, balanced journal validation, unsupported provider, subscription transitions, terminal state protection, payout eligibility/balance and integer money constraints. CI validates only tested reference paths, not production settlement.

## 10. Release gates
1. Select provider(s), legal entities, jurisdictions and merchant-of-record model.
2. Obtain legal/accounting review of revenue allocation, taxes, refunds, chargebacks, reserves and publisher contracts.
3. Implement provider checkout, webhook, subscription, balance transaction and payout adapters.
4. Deploy durable inbox/outbox, transactional ledger and concurrency-safe idempotency.
5. Run provider sandbox and E2E tests, including disputes, retries, duplicates and out-of-order events.
6. Complete security review, privacy assessment, penetration testing and operational runbooks.
7. Complete KYC/AML/sanctions, tax and payout compliance checks as applicable.
8. Obtain owner approval for commercial terms; existing illustrative 80/20 marketplace allocation is not a signed commitment.

## 11. Status
Proposed engineering foundation only. No real payments, subscriptions, settlement, refunds, chargebacks, publisher payouts, legal compliance, production readiness or financial assurance are claimed. Skill rights gates remain mandatory.
