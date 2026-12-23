# AXIS PostgreSQL Live Finance Repository Integration v1.0

**Document ID:** AXIS-PGFRI-001  
**Status:** Repository implementation foundation; PostgreSQL staging validation pending.  
**Date:** 23 December 2026

## 1. Scope
Add durable repository adapters for the existing accounting and finance operations services. Preserve business logic in the existing services; repositories own parameterised persistence only.

## 2. Accounting
Journal headers and lines are inserted in one tenant transaction. Reconciliation headers and items are inserted in one tenant transaction. Duplicate identifiers are accepted only when the stored payload hash matches; mismatched reuse fails closed. Existing journal/reconciliation rows remain append-only under database triggers.

## 3. Audit atomicity
The repository requires an audit callback that uses the same DB connection and transaction as the business write. An audit failure aborts the transaction. The host must implement this callback using the AXIS append-only audit sink with request/correlation context from the authenticated principal.

## 4. Payout persistence
Payout request reads are tenant-scoped. Payout state updates use optimistic concurrency: the stored version must equal the incoming version minus one. A failed compare-and-swap aborts the transaction and audit append. No payment instruction is sent and no money is moved by this repository.

## 5. RLS and identity
The repository rejects non-UUID tenant identifiers before database access because the PostgreSQL schema uses UUID tenant keys. The transaction factory must set the five signed AXIS context settings transaction-locally. The deployed database role must be non-owner and lack BYPASSRLS. Explicit tenant predicates complement RLS; they do not replace it.

## 6. Publisher reporting limitation
The current journal tables do not store publisher ownership or a validated allocation reference on journal lines. The existing marketplace ledger has separate allocation semantics. Therefore this release intentionally does not fabricate a publisher earnings query. A future migration must define canonical publisher attribution, refund/chargeback links, settlement state, and reconciliation rules before wiring the dashboard to PostgreSQL.

## 7. Validation
CI tests use a fake DB-API connection to verify parameterised query paths, atomic audit callback invocation, rollback on audit failure, and optimistic version conditions. They do not connect to PostgreSQL. Staging must apply migrations, execute RLS adversarial tests, verify real rollback/locking behavior, and run migration/backup/restore drills.

## 8. Production blockers
No live database, credentials, OIDC provider, KMS, connection pool, provider/bank integration or deployment is connected. Not production-ready or independently security/financially assured.
