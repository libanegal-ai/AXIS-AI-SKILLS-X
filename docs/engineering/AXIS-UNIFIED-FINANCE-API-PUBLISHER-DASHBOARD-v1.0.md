# AXIS Unified Finance API & Publisher Operations Dashboard v1.0

**Document ID:** AXIS-UFAD-001  
**Date:** 23 December 2026  
**Status:** Framework-neutral API facade and static dashboard reference; host deployment integrations pending.

## Scope
Unifies existing publisher earnings/history and finance operations controls behind one API contract and browser dashboard. Existing finance, reporting and finance_ops services remain authoritative; this facade does not duplicate ledger logic.

## API routes
- GET /v1/finance/publishers/{publisher_id}/earnings?currency=USD
- GET /v1/finance/publishers/{publisher_id}/payouts?currency=USD
- GET /v1/finance/operations/exceptions
- POST /v1/finance/payouts/{payout_id}/approve
- POST /v1/finance/payouts/{payout_id}/authorize-release
- POST /v1/finance/settlements/{payout_id}/confirm
- POST /v1/finance/payouts/{payout_id}/confirm-paid

Trusted middleware supplies authenticated principal, tenant membership and permissions. The tenant selector is not authoritative by itself; never accept actor or tenant authority from request JSON. The facade uses the authenticated principal's tenant and actor IDs.

## Dashboard
`apps/finance-dashboard/index.html` is a dependency-free browser reference UI with earnings cards, payout history, read-only exception queue and controlled payout action controls. It keeps bearer credentials in page memory only and sends requests to a same-origin API base path.

## Host integration requirements
- Mount the facade behind the existing HTTPS/OIDC gateway and inject trusted principal.
- Wire reporting methods to durable ledger and payout adapters.
- Wire exception queue to tenant-scoped reconciliation exception store.
- Inject finance operations service and trusted provider evidence verifiers.
- Apply CSRF protections if cookie authentication is introduced; use CSP, secure headers, rate limits and strict CORS.
- Add pagination, date-range filters, export controls and operational assignment/resolution workflow before large-scale use.
- Serve dashboard assets from an approved origin; no credentials in localStorage/sessionStorage.

## Security and limitations
Publisher read permission, exception read permission and payout operation permissions are separate. UI controls are not security controls; server-side authorisation remains mandatory. The exception queue is read-only and must not adjust accounting journals. No HTTP server, real IdP/database/provider adapter or live transfer is connected. The exception queue requires a host-provided reader. This is not production readiness or financial/regulatory assurance.
