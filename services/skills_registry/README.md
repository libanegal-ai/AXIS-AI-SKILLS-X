# AXIS Skills Registry Foundation v0.1.0

This service provides tenant-scoped Skill version metadata registration and offline package integrity inspection.

## Components

- `src/manifest_validator.py`: standard-library validator implementing the documented subset of the checked-in manifest schema plus AXIS-specific release gates. It is **not** a complete JSON Schema Draft 2020-12 implementation.
- `src/postgres_registry.py`: append-only tenant-scoped metadata registration using the host's authenticated principal, authorisation service, tenant transaction adapter and same-transaction audit writer.
- `src/package_verifier.py`: offline ZIP structure and digest inspection. It does not extract files to disk, install dependencies, import modules, execute code, or establish publisher identity or safety.
- `migrations/004_skill_registry.sql`: PostgreSQL metadata table, forced RLS and immutable-row trigger.
- `tests/`: unit tests using local/fake adapters and in-memory ZIP archives.

## Package contract

A Skill package is a ZIP archive with a UTF-8 JSON file named `manifest.json` at the archive root. The registry's package digest is SHA-256 over the exact ZIP bytes. The manifest digest is SHA-256 over canonical JSON encoded as UTF-8 with sorted keys, compact separators, Unicode preserved and non-finite numbers rejected.

The verifier enforces configurable archive size, uncompressed size, file-count and compression-ratio limits; rejects unsafe paths, duplicate entries, encrypted entries and symbolic links; and compares both package and embedded-manifest digests to trusted expected values supplied by the caller.

## Important boundaries

- Integrity verification means only that inspected bytes match supplied digests and the archive passed the implemented structural checks.
- The caller must obtain expected digests from a trusted registry read; this module does not authenticate that source.
- No signature verification, publisher identity verification, malware scanning, dependency resolution, licence clearance, sandboxing, runtime isolation, security review or safety certification is performed.
- No package is executed or extracted. The returned manifest is not automatically trusted for execution.
- Tests use in-memory data. No live PostgreSQL, deployment, external service or production security test is claimed.
- Third-party materials must be excluded unless documented permission or a licence clearly permits the intended use, including commercial use.

## Live PostgreSQL governance ledger

Migration `migrations/005_gcti_quota_evidence.sql` adds tenant-scoped GCTI decisions, quota budgets/reservations and append-only execution evidence. Quota reserve and settlement are security-definer transactions with a fixed search path; FORCE RLS remains enabled on all governed tables. The CI test seeds a test budget as the database administrator, then runs assertions using a non-owner role without BYPASSRLS. Production still requires signed tenant context, KMS-managed keys, reviewed role grants and live host-adapter wiring.

The quota SECURITY DEFINER functions are owned by a separately provisioned `axis_skills_owner` role that must be `NOSUPERUSER NOBYPASSRLS`; the migration transfers function ownership to this role and grants only the table operations required by those functions. Do not assign these functions to `postgres`, a superuser or a role with `BYPASSRLS`. The live CI harness provisions this role explicitly.

- `src/postgres_governance.py`: host-injected DB-API adapters for durable GCTI decision records, atomic quota reservation/settlement and idempotent append-only evidence. It requires trusted tenant+actor transaction factories; it does not open connections or load secrets.
- `tests/test_postgres_governance.py`: adapter contract and policy-binding unit tests.

## Concurrent PostgreSQL quota stress test

`tests/integration/run_live_quota_stress.sh` provisions an isolated PostgreSQL 16
CI database using migrations 004 and 005, then launches 32 concurrent independent
psql sessions across two tenant/actor pairs (16 per tenant). Tenant A receives 16 simultaneous unique 100-minor-unit reservations against a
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
unavailable; that unsettled case is safely fenced for reconciliation, not
automatically repaired by this change. These are CI regression tests using a
GUC tenant/actor shim or injected fake adapters, not production signed-context/
KMS certification, a high-volume load benchmark, real pool saturation, or a
guarantee of performance under production traffic. Production signed-context
isolation is tested separately.
