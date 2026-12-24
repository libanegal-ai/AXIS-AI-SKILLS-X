# AXIS Marketplace & Monetisation Foundation v1.0

Policy-first reference service for paid Skill listings, publisher permissions, per-call usage metering and deterministic revenue allocation.

## Commercial eligibility
A listing is allowed only when the exact registry version is published, its publisher is authorised, its manifest explicitly permits commercial use, its SPDX expression is present and third-party materials have been reviewed. This is a gate, not legal clearance. The registry remains authoritative and execution must re-check rights and lifecycle.

## Pricing models
- `per_call`: metered by `record_usage`.
- `subscription`, `one_time`, `enterprise_quote`: listing metadata only in this release. Billing and entitlement lifecycle require an external provider/host integration; they are not implemented here.

Prices are integer minor units (e.g. cents) with ISO 4217 currency code. No floating-point money.

## Revenue allocation
Default reference policy: 80% publisher / 20% platform of distributable net proceeds. Distributable = gross - tax - processor fee. This is a configurable AXIS policy placeholder, not a signed commercial commitment. Tax and processor fees are obtained only from the required server-side `assess_charge(tenant_id, actor_id, listing, gross_minor)` adapter. They are not accepted as caller-supplied request values. The adapter must use authoritative jurisdiction, tax registration, fee schedule and provider configuration; missing, malformed or failed assessment blocks metering. Integer rounding remainder goes to platform so allocations exactly balance.

## Usage metering
Tenant-scoped event idempotency. The host's `commit_usage_bundle` must atomically persist the usage event, revenue ledger allocations and audit record in one transaction. Duplicate events return the existing charge; changed parameters with the same event ID are rejected.

## Host adapters
Registry lookup, publisher authorization, atomic listing+audit commit, listing status+audit commit, entitlement check, usage lookup and atomic usage+ledger+audit commit are mandatory injected callbacks. No payment processor, wallet, bank, tax engine, refund processor or credentials are included.

## Security and limitations
Do not trust caller-supplied tenant/actor identity; host authentication supplies these values. Enforce rate limits, spending caps, fraud checks, tax/VAT rules, refunds/chargebacks, sanctions and consumer disclosures in the host. Re-check Skill status/licence at execution. No live payment, settlement, payout or production marketplace is claimed.
