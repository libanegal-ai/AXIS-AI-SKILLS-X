# FND-006 Permissions and Data Handling

| Capability | Permission |
|---|---|
| Read caller-supplied numeric observations | Input only |
| External data or model retrieval | None |
| Network access | None |
| Filesystem or database access | None |
| Actuator, control or workflow actions | None |
| Persistent storage | None |

## Data minimisation
Supply only the observations and identifiers required for the requested metric. Avoid unnecessary personal, precise location, confidential or safety-sensitive data.

## Host responsibilities
Authenticate callers and source identities where needed, authorise data access, enforce tenant isolation, validate schemas, encrypt data, apply retention/deletion controls and record audit events.

## Human review
A qualified domain reviewer must assess data provenance, comparability, sampling intervals, missingness, backtesting, drift and decision consequences. A projection must never be treated as a safety determination or guaranteed outcome.
