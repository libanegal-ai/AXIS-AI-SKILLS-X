# AXIS Execution Recovery — Production Deployment Gate v1.0

**Status:** Deployment specification; not a deployment record  
**Release decision:** BLOCKED until all mandatory gates below are evidenced

## 1. Reference composition

The deployment host supplies the infrastructure adapters. The repository intentionally does not contain database passwords, runtime credentials, cloud KMS clients, tenant enumeration credentials or a production scheduler.

Illustrative composition (names represent deployment-owned adapters):

```python
from jwks_verifier import RS256JWKSVerifier
from postgres_governance import PostgresSkillsGovernanceStore
from execution_recovery import ExecutionRecoveryCoordinator
from runtime_receipts import SignedRuntimeReceiptInspector
from recovery_worker_service import RecoveryWorkerService

receipt_jwks = RS256JWKSVerifier(
    jwks_uri=runtime_receipt_jwks_uri,
    fetch_json=bounded_https_jwks_fetch,
    cache_ttl_seconds=300,
)

runtime_inspector = SignedRuntimeReceiptInspector(
    lookup_existing_operation=runtime_get_existing_operation,
    verify_jwt=receipt_jwks,
    issuer=runtime_receipt_issuer,
    audience="axis-skills-recovery",
)

governance_store = PostgresSkillsGovernanceStore(
    transaction_for_identity=app_signed_context_transaction,
    recovery_transaction_for_identity=worker_signed_context_transaction,
)

coordinator = ExecutionRecoveryCoordinator(
    store=governance_store,
    runtime_inspector=runtime_inspector,
    worker_id=worker_instance_uuid,
    lease_seconds=120,
)

worker = RecoveryWorkerService(
    coordinator=coordinator,
    identity_source=trusted_due_tenant_actor_source,
    metrics=metrics_sink,
    max_identities_per_run=50,
    cases_per_identity=25,
)
```

The example is a wiring contract, not a runnable deployment: the transport, database transaction factories, trusted identity source, metrics sink and scheduler must be implemented and reviewed by the deploying team.

## 2. Required infrastructure

### Database
- PostgreSQL 16 or a separately validated supported version.
- Apply reviewed migrations 004, 005 and 006 in order.
- Provision separate NOLOGIN, NOSUPERUSER, NOBYPASSRLS roles for owner, application, GCTI writer and recovery worker.
- Production transaction factories must install signed tenant+actor context in every transaction using the approved KMS-backed context verifier.
- Use TLS, certificate verification, private networking, managed backups, point-in-time recovery, connection pool caps and tested restore procedures.
- Do not give the recovery worker superuser, BYPASSRLS, table mutation or quota-budget administration privileges.
- Verify function ownership and EXECUTE grants against the migration and deployment's role model.

### Runtime receipt issuer
- Implement the issuer contract in AXIS-RUNTIME-SIGNED-RECEIPT-CONTRACT-v1.0.md.
- Private signing key must be KMS/HSM protected.
- Publish HTTPS JWKS and exercise rotation and revocation.
- Provide an authenticated GET-only lookup for the original operation.
- Demonstrate no mutation or dispatch path is reachable through the recovery credential.

### Worker host
- Run as a dedicated workload identity and least-privilege service account.
- Use a process supervisor or managed scheduler; begin with a 60-second poll, no more than 50 identity pairs and 25 cases per pair per run.
- Apply bounded database and HTTP pools, request deadlines, graceful shutdown and health/readiness probes.
- Run one bounded worker process initially; scale only after lease, pool and duplicate-processing tests.
- Obtain tenant/actor work items from a trusted control plane. Never enumerate every tenant through a BYPASSRLS database role.
- Emit metrics and structured logs without tokens, receipt payloads, raw Skill inputs or personal data.

## 3. Security controls

- OIDC/workload identity for the worker host.
- KMS/HSM key management for PostgreSQL signed context and runtime receipt issuer.
- HTTPS-only JWKS and runtime transport with host allow-lists, TLS validation, bounded response sizes, strict timeouts and controlled redirects.
- Secrets manager injection; no credentials in repository, image, logs or CI artifacts.
- Separate production and test environments, databases, signing keys and runtime issuers.
- Network policy denies all unnecessary outbound/inbound paths.
- Image/dependency scanning, SBOM, signed build provenance and reviewed immutable deployment artifacts.
- Branch protection, required CI checks, code-owner approval and audited release approvals.
- Tested backup/restore, incident response and key revocation.

## 4. Mandatory release evidence

| Gate | Required evidence | Status |
|---|---|---|
| Unit tests | Recovery, receipt and worker service tests pass | Awaiting CI |
| Real signature verification | RS256/JWKS integration tests pass | Awaiting CI |
| PostgreSQL integration | Migrations, rollback, RLS, lease and settlement tests pass | Awaiting CI |
| Runtime issuer | Signed receipt endpoint deployed and contract-tested | Not supplied |
| Production transport | Authenticated GET-only HTTPS lookup with bounded timeouts | Not supplied |
| KMS/HSM | Key IDs, rotation, revocation and audit evidence | Not supplied |
| Signed tenant context | Production transaction factories and tamper tests | Not supplied |
| Worker deployment | Scheduler, identity source, probes and graceful shutdown | Not deployed |
| Observability | Alerts, dashboards, on-call owner and runbooks | Not deployed |
| Load/failure tests | Expected peak throughput, DB pool exhaustion, failover, crash/lease expiry | Not run |
| Independent review | Security review and remediation evidence | Not completed |
| Release approval | Product, security, SRE and finance sign-off | Not approved |

## 5. Release smoke tests

Before enabling any production tenant:

1. Confirm the deployed worker cannot call any runtime execute/dispatch endpoint.
2. Create a controlled test operation with a known idempotency key and reserve quota.
3. Simulate caller timeout after runtime acceptance; verify the worker discovers the original operation and does not execute it again.
4. Verify signed success and failure receipts settle once, with exact tenant/actor/idempotency binding.
5. Verify invalid signature, revoked key, wrong audience, expired token and cost-over-estimate all move to manual review.
6. Kill a worker during lookup; confirm lease expiry and safe continuation by a second worker.
7. Confirm stale worker cannot finalize after lease ownership changes.
8. Confirm duplicate scheduler runs do not double settle or dispatch.
9. Confirm RLS blocks cross-tenant and same-tenant cross-actor reads.
10. Restore the database from backup and reconcile outstanding cases without duplicate execution.

## 6. Release policy

Until every mandatory gate has evidence and approval, run only in isolated test/staging environments. Do not enable customer execution or collect production funds on the strength of unit tests, CI fixtures, sample SQL, or this deployment specification.

The current repository provides recovery coordinator code, a signed receipt verifier adapter, bounded worker loop, PostgreSQL migration and tests. It does not itself deploy the runtime receipt issuer, cloud KMS/HSM, authenticated production transport, production tenant identity source, scheduler or monitoring stack. Those are external dependencies and must be implemented before a production release.
