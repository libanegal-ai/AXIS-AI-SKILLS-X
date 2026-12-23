# AXIS Universal Skills Registry v1.0

A policy engine for immutable Skill version registration, publisher authorisation, lifecycle transitions, rights gates and discovery. It reuses the canonical manifest schema in `standards/skill-manifest/skill-manifest.schema.json`.

## Host adapters
- Full JSON Schema 2020-12 validator (must enforce format assertions where applicable).
- Publisher identity/authorization resolver.
- Immutable version store and retrieval/list operations.
- Durable append-only lifecycle audit.
- Publication evidence reviewer.

No adapter defaults to allow. The module does not load or execute Skill code.

## Lifecycle
`draft -> under_review -> approved_for_testing -> published -> deprecated -> revoked`. Rejection can return under-review packages to draft; revocation is terminal. New versions must register as draft. Published versions are discoverable; draft/review/testing/revoked versions are not.

Publication requires SPDX expression, third-party materials review and host-approved evidence gate. Commercial eligibility is separate: `commercialUseAllowed=false` means the Skill must not be sold or used commercially, even if it is publicly discoverable. Missing/unclear permissions must remain excluded from commercial use.

## Version immutability
Skill ID + semantic version is unique. Registration stores a canonical manifest SHA-256. Never overwrite a version; publish a new semantic version for changes. The persistence adapter must enforce uniqueness and immutability transactionally.

## Discovery
Search supports text, domain, category, tags, bounded pagination and private tenant visibility. Public discovery includes published/deprecated entries only. Deprecated entries should be visibly marked by API/UI clients and must not be selected for new execution without explicit policy.

## Boundaries
The registry is framework-neutral. No production database adapter, HTTP routes, marketplace checkout, ratings, malware scanning, code signing or independent verification is included. Manifest validity does not establish Skill safety, rights, certification or production readiness.
