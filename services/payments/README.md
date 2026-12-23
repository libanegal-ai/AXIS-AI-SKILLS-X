# AXIS Global Payments & Publisher Payout Foundation v1.0

Provider-neutral reference contracts for verified webhooks, payment-event idempotency, subscription state, balanced journal entries and publisher payout eligibility.

## Implemented
- HMAC-SHA256 raw-body webhook verification, timestamp tolerance, payload size limit and constant-time digest comparison.
- Provider/event-ID idempotency; conflicting reuse of an event ID is rejected.
- Explicit mapping for payment success, refund and chargeback event classes.
- Balanced debit/credit journal validation using integer minor units and ISO currency codes.
- Subscription state updates with terminal cancellation/expiry protection.
- Payout request gate using host-confirmed eligibility and settled available balance.
- Atomic host callbacks for event+journal+audit, subscription+audit and payout+audit.

## Host responsibilities
Provider-specific signature formats and secret rotation, TLS ingress, durable inbox, database transactions, provider-account mapping, tax/fee calculation, reconciliation, entitlement issuance, publisher KYC/AML/sanctions screening where applicable, payout destination verification, actual payout execution, notifications, rate limits and audit retention.

## Exclusions
No provider integration, live checkout, card handling, payment credentials, live subscriptions, money movement, real settlement, payout transfer or production database adapter. Providers with asymmetric or non-HMAC signatures require their own adapter. A valid webhook does not prove irrevocable settlement.
