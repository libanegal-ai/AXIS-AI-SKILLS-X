# FND-003 Permissions and Data Handling

| Capability | Permission |
|---|---|
| Read supplied context payload | Caller-provided input only |
| Network or external data lookup | None |
| Filesystem or database access | None |
| External writes or control actions | None |
| Persistent storage | None |
| Cross-tenant access | Prohibited; host must enforce isolation |

## Data minimisation
Context may contain location, operational, personal, confidential or safety-sensitive information. Supply only fields necessary for the task. The host must enforce lawful access, least privilege, encryption, audit logging, retention and deletion.

## Host responsibilities
Authenticate the caller, authorise access to the relevant asset/event, validate input/output schemas, enforce tenant isolation and apply retention policies. Do not treat a Skill result as an approval to operate.

## Revocation
The host registry/runtime must be able to disable invocation. This package does not implement runtime revocation.
