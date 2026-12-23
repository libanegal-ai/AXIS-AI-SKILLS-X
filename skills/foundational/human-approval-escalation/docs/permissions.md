# FND-008 Permissions and Data Handling

| Capability | Permission |
|---|---|
| Read caller-supplied request and decision assertions | Input only |
| Authenticate users or verify roles | None |
| Read external identity or policy systems | None |
| Send notifications or messages | None |
| Execute or release the requested action | None |
| Network, filesystem or database access | None |
| Persistent audit storage | None |

## Host responsibilities
The host must authenticate actors, resolve authoritative roles, apply policy and tenant boundaries, enforce approval state transitions, store tamper-evident audit events, manage retention and revocation, and prevent replay or duplicate execution.

## Data minimisation
Use synthetic identities and references in development. Avoid unnecessary personal, confidential or safety-sensitive information. Approval records may contain personal data and must be protected accordingly.

## Human authority
The human approver must be appropriately qualified and authorised under the governing organisational policy. This Skill does not confer authority.
