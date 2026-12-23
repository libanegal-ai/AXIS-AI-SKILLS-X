# AXIS Universal Skills Registry, Discovery, Versioning & Licensing v1.0

**Document ID:** AXIS-USR-001  
**Version:** 1.0  
**Date:** 23 December 2026  
**Status:** Policy engine, tests and PostgreSQL persistence contract created; production adapters and migration deployment pending.

## 1. Canonical manifest
The registry consumes the canonical Universal Skill Manifest v1.0.0. It validates the full JSON Schema using a host-injected validator; it does not weaken or replace the canonical schema. A valid manifest is descriptive metadata, not execution approval.

## 2. Registration and ownership
Publisher identity is resolved by trusted host authorization. Registration requires `skills.register`. New versions must enter as draft. The registry computes SHA-256 over canonical JSON and records immutable Skill ID/version/publisher/content. A duplicate version is rejected; changes require a new semantic version.

## 3. Lifecycle governance
Allowed transitions:
- draft -> under_review or revoked
- under_review -> draft, approved_for_testing or revoked
- approved_for_testing -> under_review, published or revoked
- published -> deprecated or revoked
- deprecated -> revoked
- revoked is terminal

Each transition requires `skills.lifecycle.manage`, a reason and durable audit persistence. Publication requires an SPDX expression, explicit third-party materials review and host-accepted evidence. Commercial permission is independent: a non-commercial Skill cannot be sold or used commercially.

## 4. Discovery
Search filters by text, mobility domain, category and tags, with bounded pagination. Only published/deprecated entries are discoverable. Private entries require matching authenticated tenant context. Public entries are shared metadata; do not put personal data or secrets in manifests.

## 5. Versioning and compatibility
Use Semantic Versioning. Never mutate a published version's manifest or code. Patch/minor/major semantics must be documented by publishers; registry stores exact immutable versions. Deprecation should include migration guidance and replacement references. Runtime must pin exact version and re-check lifecycle/licence at execution time.

## 6. Licensing and IP
The registry does not grant rights. Commercial use is allowed only where the manifest and underlying licences/documented permissions clearly permit it. Review attribution, share-alike, notices, dependencies, model/data rights and sublicensing. Public availability is not permission. If unclear, exclude commercial use pending written permission.

## 7. Persistence
`services/registry/migrations/001_skills_registry.sql` defines immutable version records, append-only lifecycle audit and tenant visibility RLS. It is a migration contract and must be reviewed and applied in a controlled test database before production.

## 8. Release gates
Connect full JSON Schema 2020-12 validation, publisher identity, transactional PostgreSQL adapter, durable audit, signed provenance/artifact digest, dependency and licence scanning, publication evidence review, private tenant tests and concurrent duplicate-version tests. Add registry HTTP API routes and developer UI only after these gates.

## 9. Evidence limitations
No production database adapter, HTTP deployment, marketplace, code-signing verification, malware scanning, commercial rights clearance or independent safety/security certification is claimed. Existing Skill packages marked draft and commercialUseAllowed=false remain so until individually reviewed.
