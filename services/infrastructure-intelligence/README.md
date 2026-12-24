# AXIS Infrastructure Intelligence Composition

Framework-neutral composition of authorised connector ingestion, dependency graph publication, PostgreSQL-compatible persistence interfaces and the read-only resilience API.

## Flow
1. Resolve authenticated principal from trusted host context.
2. Require `infrastructure:ingest` for source event ingestion.
3. Connector gateway validates tenant, source grant, allowed asset/event, signature and idempotency before persistence.
4. Require `infrastructure:publish` to publish a bounded dependency snapshot.
5. Resolve tenant reference to an authenticated tenant UUID using the trusted tenant registry.
6. Build deterministic dependency graph and persist through the injected graph store.
7. Read API serves tenant-scoped summaries under `infrastructure:read`.

## Boundaries
This is a composition layer, not a deployed HTTP service. It does not implement OIDC, cryptographic signature verification, database connections, live BMS/CMMS/IoT connectors, telemetry-to-asset mapping, automatic snapshot generation or operational controls. Those are injected or remain deployment gates. Source events are accepted for human review; they are not automatically treated as verified graph facts.
