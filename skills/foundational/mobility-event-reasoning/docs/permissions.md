# FND-005 Permissions and Data Handling

| Capability | Permission |
|---|---|
| Read supplied event payload | Caller-provided input only |
| External event retrieval | None |
| Network access | None |
| Filesystem or database access | None |
| Event mutation or control actions | None |
| Persistent storage | None |

## Data minimisation
Event records may contain personal, precise location, commercial or safety-sensitive information. Provide only the minimum fields necessary.

## Host responsibilities
Authenticate callers, authorise access to the relevant asset/event, enforce tenant isolation, validate schemas, encrypt data, apply retention/deletion controls and preserve an auditable event history. The Skill itself does not create a legally reliable chain of custody.

## Human review
Timestamp anomalies, unresolved references, malformed events and safety-critical declared use require qualified review. Do not treat timeline ordering as causal proof.
