# AXIS Live Finance Infrastructure Integration Foundation v1.0

**Document ID:** AXIS-LFIF-001  
**Status:** Host-integration foundation; production adapters and deployment remain pending.  
**Date:** 23 December 2026

## 1. Objective
Provide the hosting and transaction boundary needed to connect existing AXIS OIDC, tenant authorization, finance reporting, finance operations and unified finance API services without duplicating their business rules.

## 2. HTTP hosting
`services/finance_integration/src/http_wsgi.py` exposes a WSGI callable. It accepts only GET/POST, requires bearer authentication and explicit tenant context, validates JSON content type and request body size, and delegates to the existing Finance API facade. The authentication callback must use the AXIS OIDC verifier and authoritative account/tenant membership and permission adapters. Tenant request header is a requested context, never proof of membership.

## 3. PostgreSQL transaction context
`services/finance_integration/src/postgres_context.py` requires an injected signer to return all five AXIS transaction-local settings: tenant, actor, context ID, key ID and signature. It sets them using parameterised `set_config(..., true)` calls within a transaction and commits on success or rolls back on error. This is compatible with the signed-context RLS migration contract. Production signer must use a KMS-managed key; no key is included.

## 4. Business services
Continue to use existing `PublisherFinanceReporting`, `FinanceOperationsService`, `FinancialAccountingService`, and `UnifiedFinanceAPI`. Implement DB-API repository callbacks against the reviewed schemas. Each repository callback must:
- Run inside the signed transaction boundary.
- Scope every query by tenant and relevant publisher/payout identifiers.
- Use parameterized SQL and least-privilege non-owner DB role.
- Treat audit append and business state changes as one atomic transaction.
- Use optimistic version checks for finance operations state transitions.
- Never mutate accounting journals; correct them through approved reversal entries.
- Require independently verified provider evidence before confirming settlement or paid state.

## 5. Deployment sequence
1. Build disposable PostgreSQL 15+ environment and apply migrations in dependency order after schema review.
2. Provision secret manager/KMS, connection pool and non-owner service roles.
3. Implement and test OIDC verifier (issuer JWKS, algorithm allow-list, issuer/audience, token type, exp/nbf/iat, key rotation), membership lookup and permissions.
4. Implement repository callbacks for ledger, payout, reconciliation, finance operations and durable audit.
5. Wire API facade to those services and WSGI adapter.
6. Deploy dashboard and API same-origin behind TLS, WAF/rate limiting and CSP.
7. Execute tenant isolation, replay, race-condition, maker-checker, evidence and rollback tests.
8. Conduct independent security, finance and operational review before production enablement.

## 6. Test evidence
Automated tests exercise WSGI request handling and PostgreSQL transaction-context contract using fakes. They do not connect to a real PostgreSQL server or OIDC issuer and do not validate real signatures, database RLS or network security.

## 7. Production blockers
No live identity provider, JWKS verifier, KMS, database, provider, bank, deployed API or dashboard is connected by this change. No actual money movement occurs. The integration is not production-ready, certified, legally compliant, or independently assured.
