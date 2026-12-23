# AXIS Battery & Energy PostgreSQL Repository v1.0

Tenant-scoped DB-API repository for passport metadata, evidence metadata, Skill run records and regulatory obligations. Requires a host transaction factory installing trusted tenant context and a same-transaction append-only audit adapter. Evidence bytes stay in controlled object storage; only opaque object keys and SHA-256 digests are stored here. Migration 002 must be reviewed and executed by a DBA after migration 001. CI tests use fake DB-API connections only; no live database integration is implied.
