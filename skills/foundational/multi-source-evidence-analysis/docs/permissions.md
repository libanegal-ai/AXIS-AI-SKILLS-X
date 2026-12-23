# FND-004 Permissions and Data Handling

| Capability | Permission |
|---|---|
| Read supplied evidence records | Caller-provided input only |
| External source retrieval | None |
| Network access | None |
| Filesystem or database access | None |
| Evidence modification or deletion | None |
| Signing, notarisation or certification | None |
| Persistent storage | None |

## Data minimisation
Evidence may contain personal, confidential, location, commercial or safety-sensitive information. Supply only the minimum records needed for the comparison.

## Host responsibilities
Authenticate callers and source identities where required, authorise each evidence access, enforce tenant isolation, validate schemas, encrypt data, apply retention/deletion controls and maintain an auditable chain of custody. The Skill itself does not establish chain of custody.

## Human review
Conflicts, malformed records and safety-critical declared use require qualified human review. A downstream system must not interpret `exact_agreement` as approval or proof.
