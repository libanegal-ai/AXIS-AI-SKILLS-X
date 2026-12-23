# AXIS Marketplace, Monetisation, Usage Metering & Developer Revenue Infrastructure v1.0

**Document ID:** AXIS-MMI-001  
**Date:** 23 December 2026  
**Status:** Reference policy engine, tests and PostgreSQL persistence contract committed; production payment and persistence integrations pending.

## 1. Purpose
Create a governed commercial layer above the AXIS Skills Registry and Developer API. The marketplace sells access only to exact, published Skill versions with documented commercial permission.

## 2. Architecture
Registry and rights gate -> Marketplace listing -> Pricing model -> Tenant entitlement -> Developer API execution -> Usage metering -> immutable ledger -> external payment settlement/publisher payout.

## 3. Listing eligibility
The exact Skill version must be published, the publisher must hold marketplace listing permission, `commercialUseAllowed` must be explicitly true, an SPDX expression must be supplied and third-party material review must be complete. Missing/unclear rights block listing. This process does not itself establish legal clearance.

## 4. Pricing and money
Supported listing metadata: per-call, subscription, one-time and enterprise quote. This release meters per-call usage only. Currency uses ISO 4217 codes and integer minor units. No floating-point amounts. Tax and processor fees are supplied by trusted billing integrations.

## 5. Revenue allocation
The reference default is publisher 80%, platform 20% of distributable proceeds after tax and processor fees. It is configurable and not a signed promise or existing commercial agreement. Integer rounding remainder is allocated to platform. Actual commercial terms require owner approval and contractual definition.

## 6. Metering and ledger
Usage IDs are idempotent per tenant. Replays return the existing record; conflicting replays are rejected. Host transactions must atomically write listing plus audit, listing status plus audit, and usage plus revenue allocations plus audit. Ledger is append-only; refunds and chargebacks require reversal entries, never destructive edits.

## 7. Entitlements
A host entitlement adapter gates use. SQL schema supports subscription, one-time, enterprise and trial entitlements. Subscription lifecycle, checkout, payment provider webhooks and entitlement issuance are not implemented in this reference release.

## 8. Persistence
`services/marketplace/migrations/001_marketplace_commerce.sql` is a proposed PostgreSQL schema with tenant RLS and append-only ledger trigger. It is not applied or independently reviewed; helper function `axis_current_tenant_id()` must already exist and application roles/policies require integration review.

## 9. Operational and legal gates
Implement payment provider adapter, signed webhook verification, replay protection, reconciliation, payouts, tax/VAT, refunds, chargebacks, fraud controls, spending caps, rate limits, consumer disclosures, sanctions screening where applicable, durable audit, backups and incident response. Review jurisdiction-specific requirements before launch.

## 10. Explicit exclusions
No live payment processor, card handling, wallet custody, banking integration, tax calculation, payout, subscription billing, refund workflow, deployed marketplace UI or production database adapter is included. Passing tests is not legal clearance, financial assurance or production certification.
