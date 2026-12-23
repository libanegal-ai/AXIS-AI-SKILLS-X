# FND-009 Permissions and Data Handling

| Capability | Permission |
|---|---|
| Read caller-supplied contracts and record | Input only |
| Map explicitly declared top-level fields | In-memory only |
| Discover or call external endpoints | None |
| Read credentials or secrets | None |
| Write to source or target systems | None |
| Network, filesystem or database access | None |
| Persist mapped records | None |

## Host responsibilities
The host must authenticate counterparties, authorise data exchange, enforce tenant boundaries, protect credentials, validate contract provenance, secure transport, apply data minimisation and retention, and monitor production integrations.

## Data rights
Use only contract definitions, schemas and datasets whose licences or documented permissions allow the intended use. Public availability alone is not permission. This package contains synthetic examples only.
