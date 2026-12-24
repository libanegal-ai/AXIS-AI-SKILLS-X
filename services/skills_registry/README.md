# AXIS Skills Registry Foundation v0.1.0

This service provides tenant-scoped Skill version metadata registration and offline package integrity inspection.

## Components

- `src/manifest_validator.py`: standard-library validator implementing the documented subset of the checked-in manifest schema plus AXIS-specific release gates. It is **not** a complete JSON Schema Draft 2020-12 implementation.
- `src/postgres_registry.py`: append-only tenant-scoped metadata registration using the host's authenticated principal, authorisation service, tenant transaction adapter and same-transaction audit writer.
- `src/package_verifier.py`: offline ZIP structure and digest inspection. It does not extract files to disk, install dependencies, import modules, execute code, or establish publisher identity or safety.
- `migrations/004_skill_registry.sql`: PostgreSQL metadata table, forced RLS and immutable-row trigger.
- `migrations/005_gcti_quota_evidence.sql`: tenant-scoped GCTI decisions, quota reservations/settlement and append-only execution evidence.
- `migrations/006_execution_recovery.sql`: lease-fenced recovery cases and append-only recovery events.
- `migrations/007_skill_catalogue_index.sql`: tenant/lifecycle discovery index for bounded catalogue reads.
- `src/catalog_reader.py`: tenant-scoped read-only catalogue reader using the host signed-context transaction factory.
- `tests/`: unit tests using local/fake adapters and in-memory ZIP archives.

## Package contract

A Skill package is a ZIP archive with a UTF-8 JSON file named `manifest.json` at the archive root. The registry's package digest is SHA-256 over the exact ZIP bytes. The manifest digest is SHA-256 over canonical JSON encoded as UTF-8 with sorted keys, compact separators, Unicode preserved and non-finite numbers rejected.

The verifier enforces configurable archive size, uncompressed size, file-count and compression-ratio limits; rejects unsafe paths, duplicate entries, encrypted entries and symbolic links; and compares both package and embedded-manifest digests to trusted expected values supplied by the caller.

## Important boundaries

- Integrity verification means only that inspected bytes match supplied digests and the archive passed the implemented structural checks.
- The caller must obtain expected digests from a trusted registry read; this module does not authenticate that source.
- No signature verification, publisher identity verification, malware scanning, dependency resolution, licence clearance, sandboxing, runtime isolation, security review or safety certification is performed.
- No package is executed or extracted. The returned manifest is not automatically trusted for execution.
- Package-verifier unit tests use in-memory data. Separate CI jobs exercise live PostgreSQL governance and tenant-RLS migrations; no production database, deployment, external runtime service or production security assurance is claimed.
- Third-party materials must be excluded unless documented permission or a licence clearly permits the intended use, including commercial use.

## Live PostgreSQL governance ledger

Migration `migrations/005_gcti_quota_evidence.sql` adds tenant-scoped GCTI decisions, quota budgets/reservations and append-only execution evidence. Migration `migrations/006_execution_recovery.sql` adds durable recovery cases, expiring worker leases, tenant-scoped recovery discovery and append-only recovery events. Quota reserve and settlement are security-definer transactions with a fixed search path; FORCE RLS remains enabled on all governed tables. The CI test seeds a test budget as the database administrator, then runs assertions using a non-owner role without BYPASSRLS. Production still requires signed tenant context, KMS-managed keys, reviewed role grants and live host-adapter wiring. Provision axis_skills_owner and axis_skills_recovery_worker as separate NOLOGIN, NOSUPERUSER, NOBYPASSRLS roles before applying migration 006.

The quota SECURITY DEFINER functions are owned by a separately provisioned `axis_skills_owner` role that must be `NOSUPERUSER NOBYPASSRLS`; the migration transfers function ownership to this role and grants only the table operations required by those functions. Do not assign these functions to `postgres`, a superuser or a role with `BYPASSRLS`. The live CI harness provisions this role explicitly.

- `src/postgres_governance.py`: host-injected DB-API adapters for durable GCTI decision records, atomic quota reservation/settlement, recovery registration/claim/finalization and append-only evidence. It requires trusted tenant+actor transaction factories; it does not open connections or load secrets.
- `src/runtime_receipts.py`: read-only runtime-operation inspector that accepts only a compact signed receipt JWT, validates issuer/audience/time/type and tenant+actor+idempotency binding, and returns an allow-listed verified claim set. Inject `RS256JWKSVerifier` from the identity package for RS256/JWKS key rotation; inject a bounded HTTPS GET-only transport.
- Receipt issuer integration contract: `docs/engineering/AXIS-RUNTIME-SIGNED-RECEIPT-CONTRACT-v1.0.md`.
- `src/recovery_worker_service.py`: bounded polling loop driven by a trusted control-plane tenant/actor work source; no cross-tenant database scan and no execution/dispatch capability.
- `src/execution_recovery.py`: recovery worker that discovers pending cases, claims expiring leases, inspects the original runtime operation by idempotency key and reconciles only verified receipts. It has no execute/dispatch method; unknown or unverified outcomes go to manual review.
- `recovery_review_queue(...)`: read-only tenant/actor-scoped listing for cases awaiting human review. Automatic lease recovery is capped at eight attempts.
- Operational procedure: `docs/operations/AXIS-EXECUTION-RECOVERY-RUNBOOK-v1.0.md`.
- Production composition and release gates: `docs/operations/AXIS-EXECUTION-RECOVERY-PRODUCTION-DEPLOYMENT-v1.0.md`.
- `tests/test_postgres_governance.py` and `tests/test_execution_recovery.py`: adapter, tenant binding, recovery receipt, no-redispatch and fail-closed unit tests.

## Concurrent PostgreSQL quota stress test

`tests/integration/run_live_quota_stress.sh` provisions an isolated PostgreSQL 16
CI database using migrations 004 and 005, first launches eight concurrent calls
with one idempotency key, then launches 32 concurrent independent unique
reservation sessions across two tenant/actor pairs (16 per tenant). Tenant A receives 16 simultaneous unique 100-minor-unit reservations against a
700-minor-unit budget (six reservations and ten quota denials); tenant B receives
the same burst against a 500-minor-unit budget (five reservations and eleven
quota denials). Eight simultaneous calls with one identical idempotency key must
produce one new reservation and seven replays. Final tenant-scoped ledger checks
require exactly 700 reserved, zero spent and seven reservation rows for tenant A
(six unique reservations plus the shared idempotent request), and 500/zero/five
for tenant B.

The test also injects a controlled reservation-insert failure and asserts that
both the quota budget update and reservation row roll back atomically, then
removes the fault and retries the same idempotency key to verify recovery. A
separate adapter contract test simulates database connection-pool exhaustion:
connection acquisition fails closed without issuing SQL, and a later acquisition
can succeed. Orchestrator tests verify that duplicate idempotency replays never
dispatch twice, including after a runtime success whose quota settlement is
unavailable; the durable recovery worker can reconcile that existing operation
from a verified receipt without dispatching it again. These are CI regression tests using a
GUC tenant/actor shim or injected fake adapters, not production signed-context/
KMS certification, a high-volume load benchmark, real pool saturation, or a
guarantee of performance under production traffic. Production signed-context
isolation is tested separately.

## Execution recovery and reconciliation

The PostgreSQL quota adapter creates the recovery case in the same database
transaction as the quota reservation, so both commit or neither does. Every quota
adapter wired to the orchestrator must provide the same atomic contract and return
a durable recovery_case_id. If that reference is missing, the orchestrator cancels
the reservation and blocks dispatch; there is no non-atomic fallback path. The recovery worker uses the original tenant,
actor and idempotency key to inspect an existing runtime operation; it never
re-executes a Skill.

- Verified succeeded or failed receipts are bound to tenant, actor and
  idempotency key, then finalized transactionally against the quota reservation.
- Unknown, unavailable, malformed or unverified runtime receipts are moved to
  needs_review; the reservation remains reserved and is not silently charged or
  re-dispatched.
- Expiring leases prevent two workers from reconciling the same case concurrently.
  A stale worker cannot finalize after losing its lease.
- If the normal execution path has already settled or cancelled the reservation,
  a later recovery claim closes the recovery case without calling the runtime.
- ExecutionRecoveryCoordinator.recover_pending(...) is the batch entry point.
  The host should compose it with `SignedRuntimeReceiptInspector`, an `RS256JWKSVerifier` from `services/identity/src/jwks_verifier.py`, and `RecoveryWorkerService`. The injected operation transport must be HTTPS GET-only with strict timeouts, response-size limits, redirects disabled or allow-listed, and egress restrictions. The trusted control-plane identity source supplies bounded tenant/actor pairs; no worker-wide RLS bypass is permitted. The worker's recovery_transaction_for_identity adapter
  must use the dedicated axis_skills_recovery_worker database role; ordinary
  application credentials must not be granted recovery claim/finalization.

The SQL integration checks cover successful reconciliation, lease contention,
unknown-outcome fencing, append-only recovery evidence, tenant/actor RLS and bounded retry-to-review transitions. These are
CI tests with a test-only tenant-context shim, not a deployed worker, live runtime connector, production OIDC/KMS configuration, external signed-receipt issuer integration or production recovery SLA.