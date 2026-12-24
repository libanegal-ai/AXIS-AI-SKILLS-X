# Battery & Energy database migration order

Apply migrations using a privileged DBA/migration identity, never the runtime app role:

1. services/identity/migrations/001_initial_identity_registry.sql
2. services/identity/migrations/002_rls_and_durable_audit.sql
3. services/identity/migrations/003_signed_tenant_context.sql
4. services/battery_energy_integration/migrations/001_battery_energy_shared_evidence.sql
5. services/battery_energy_repository/migrations/002_battery_energy_production.sql
6. services/battery_energy_repository/migrations/003_signed_tenant_rls.sql

The final battery migration replaces legacy app.current_tenant_id policies with the
cryptographically verified axis_current_tenant_id() context established by the
identity signed-context migration. Do not skip it.

Provision signing keys out of band through an approved KMS/secret-manager process.
Never commit signing keys or database passwords. The runtime role must be
NOSUPERUSER NOBYPASSRLS, must not own protected tables, and must receive only
the minimum table/function grants required by its deployment profile.

Migration application and the live tenant-isolation test require DBA review and
must be run against a disposable test database before any production deployment.
