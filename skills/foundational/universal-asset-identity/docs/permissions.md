# FND-002 Permissions and Data Handling

| Capability | Permission |
|---|---|
| Read supplied invocation payload | Caller-provided input only |
| Network or registry lookup | None |
| Filesystem access | None required |
| Database writes or asset merge | None |
| External system writes | None |
| Payments or communications | None |
| Persistent storage | None |
| Tenant crossing | Prohibited; host must enforce isolation |

## Data classes
The manifest permits public, internal, confidential and personal data categories, subject to caller policy and lawful basis. Avoid personal identifiers unless essential and authorised. Do not submit secrets, credentials or unrelated personal data.

## Host responsibilities
The calling platform must authenticate the principal, authorise access to the asset, enforce tenant boundaries, validate schemas, apply retention/deletion policies, protect identifiers at rest and in transit, and audit access.

## Revocation
Invocation must be disabled by the host registry/runtime policy. This package does not implement revocation or a kill switch.
