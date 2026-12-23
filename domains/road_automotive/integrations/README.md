# Road & Automotive Integration Contracts

**Status:** Proposed adapter boundary only. No live OEM, fleet, workshop, inspection, telematics or charging connector is claimed.

## Permitted integration pattern

Integrations must use an owner-authorised interface and documented scope. Initial reference implementation should be read-only and use synthetic fixtures or data supplied with explicit permission.

Potential source categories (not approved integrations):
- OEM/manufacturer vehicle and component records.
- Fleet/operator asset and maintenance systems.
- Workshop/service-management records.
- Inspection records from authorised providers.
- Telematics or vehicle-data platforms.
- Charging-session and energy-management records.

## Required contract metadata

Every adapter specification must document:
- system owner and accountable contact role;
- approved interface and version;
- written permission reference and intended-use scope;
- authentication method and minimum scopes;
- permitted fields, asset coverage and rate limits;
- source timestamps, units, timezone and provenance;
- data retention, deletion and residency requirements;
- error, timeout, retry and idempotency behaviour;
- monitoring, incident and revocation procedure;
- test fixtures and acceptance evidence.

## Hard rules

- No undocumented scraping, credential sharing or access-control circumvention.
- No use of public data merely because it is accessible; rights must permit the intended use.
- No write/control scopes in the initial workspace.
- Unknown permission status means the integration is blocked.
- A connector contract or mock adapter is not proof of a live integration.
