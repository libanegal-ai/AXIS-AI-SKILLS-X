# AXIS PostgreSQL Finance Repository Integration v1.0

## Included
- Tenant-scoped DB-API repositories for append-only journals and reconciliation headers/items.
- Durable payout request and payout-control state read/write adapters.
- Parameterised SQL, explicit tenant predicates, signed-tenant transaction factory contract.
- Audit append callback executed on the same DB connection as finance writes.
- Optimistic state-version check for payout state transitions.
- PostgreSQL payout-request migration with forced RLS.
- Fake DB-API conformance tests for transaction and atomic audit contracts.

## Tests
```sh
PYTHONPATH=../finance/src:../finance_ops/src python -m unittest discover -s tests -p "test_*.py" -v
```

## Host wiring
- Build `transaction_for_tenant(tenant_id)` using `services/finance_integration/src/postgres_context.py` and a KMS-backed signed context.
- Implement `audit_append(conn, tenant_id, actor_id, event)` using the AXIS append-only audit sink on the same connection. It must not open a second connection.
- Implement `actor_for_audit` using the authenticated actor or a formally provisioned service principal; never invent actor IDs.
- Use the existing `FinancialAccountingService` callbacks: `journal_get`, `commit_journal_bundle`, `reconciliation_get`, `commit_reconciliation_bundle`.
- Use `payout_get`, `payout_state_get` and `commit_payout_state_bundle` with the existing Finance Operations service.
- Apply reviewed migrations using a non-owner role without BYPASSRLS. Confirm the required tenant UUID and actor UUID semantics against the identity schema.

## Boundaries
No PostgreSQL driver/server, connection pool, credentials, OIDC, KMS, provider/bank connection or production data is included. The tests use a fake DB-API connection; they do not prove PostgreSQL SQL execution, RLS enforcement, isolation under concurrency, or deployment. Publisher earnings aggregation is not yet wired because the current journal schema does not persist publisher ownership on each accounting posting; a reviewed attribution model is required before a correct reporting repository can be implemented.
