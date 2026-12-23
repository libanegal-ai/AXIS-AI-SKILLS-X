# AXIS Skills Registry Foundation v0.1.0

**Status:** Implemented in repository; unit-tested if the linked CI run succeeds. Not production-approved.

## Purpose
Provides the first shared foundation for registering immutable AXIS Skill version metadata. It validates manifests against the checked-in `standards/skill-manifest/skill-manifest.schema.json`, binds registration to an authenticated tenant, records a package SHA-256 and source Git commit, and appends a same-transaction audit event.

## Components
- `src/manifest_validator.py`: standard-library validation for the JSON Schema keywords used by the canonical manifest schema, plus AXIS-specific network declaration and publication gates.
- `src/postgres_registry.py`: tenant-aware registry adapter using the existing authenticated principal, `skills.registry.write` permission, trusted tenant transaction adapter and audit writer.
- `migrations/004_skill_registry.sql`: tenant-scoped PostgreSQL metadata table with forced RLS and immutable version rows.
- `tests/test_registry.py`: contract, policy, idempotency and registry unit tests.

## Registration contract
A caller supplies a manifest, lowercase SHA-256 package digest and 40-character source commit SHA. Accepted lifecycle states are `draft`, `under_review` and `approved_for_testing`. Published, deprecated and revoked states cannot be registered through this foundation. A repeated identical registration is idempotent; reusing a tenant/Skill/version key with different digest, commit or lifecycle state is rejected.

## Security and rights boundaries
- Tenant identity is derived from the authenticated principal; no tenant identifier is accepted from the manifest as authority.
- The host must provide a trusted transaction adapter that sets tenant context correctly and an audit writer that uses the same database transaction.
- PostgreSQL RLS depends on the existing AXIS tenant context function and deployment grants. The application database role must not own the table or have BYPASSRLS.
- A valid manifest is not proof of safe code, valid rights, independent security review, compatibility, domain competence or release approval.
- Package bytes are not uploaded or executed by this service. The package digest and source commit are caller-supplied metadata and must be verified by a trusted build/ingestion pipeline before reliance.
- Third-party materials must have documented permission/licences for the intended use, including commercial use. Public availability alone is not permission.
- No Skill execution runtime, marketplace publication, billing, signature verification, package scanning or live PostgreSQL migration is included.

## Local tests
```bash
PYTHONPATH=services/secure-runtime/src:services/identity/src:services/skills_registry/src python -m unittest discover -s services/skills_registry/tests -v
```
