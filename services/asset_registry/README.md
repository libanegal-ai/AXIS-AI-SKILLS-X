# AXIS Universal Asset Registry

Cross-domain tenant-scoped identity metadata for the seven mobility domains. Migration `001_universal_assets.sql` depends on identity migrations 001-003 and the signed transaction context.

- Asset identities are immutable; corrections are new asset refs or separately governed events.
- Every read/write receives tenant identity from the authenticated server principal, never from request JSON.
- The PostgreSQL adapter requires a host-provided signed tenant transaction factory and actor UUID.
- RLS is forced; application roles must not own tables or have BYPASSRLS.
- No telemetry ingestion, OEM identity validation, safety certification, ownership proof or live connector is implied.
- Live PostgreSQL test: `tests/integration/live_asset_registry_rls.sql` provisions isolated test identities and verifies signed tenant separation and append-only enforcement.
- Registering an asset is not evidence of legal ownership or technical condition.
