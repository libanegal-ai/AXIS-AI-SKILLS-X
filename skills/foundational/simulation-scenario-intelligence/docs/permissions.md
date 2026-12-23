# FND-007 Permissions and Data Handling

| Capability | Permission |
|---|---|
| Read caller-supplied baseline and scenario assumptions | Input only |
| External data or model retrieval | None |
| Network access | None |
| Filesystem or database access | None |
| Actuator, control or workflow actions | None |
| Persistent storage | None |

## Data minimisation
Use synthetic values for development. Supply only necessary metric names, units and assumptions. Avoid personal, precise location, confidential or safety-sensitive information.

## Host responsibilities
Authenticate callers, authorise access, enforce tenant isolation, validate schemas, encrypt data, apply retention/deletion controls and preserve audit records.

## Human review
A qualified domain expert must verify units, baseline suitability, assumptions, model structure and decision consequences. Do not use this calculator as a substitute for engineering simulation, certification or safety assessment.
