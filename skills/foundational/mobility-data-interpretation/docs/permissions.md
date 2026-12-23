# FND-001 Permissions and Data Handling

## External permissions
This Skill requires no external tools or elevated permissions.

| Capability | Permission |
|---|---|
| Read supplied invocation payload | Caller-provided input only |
| Network access | None |
| Filesystem access | None required by function |
| Asset/system write access | None |
| Payments or external communication | None |
| Persistent storage | None |
| Cross-tenant access | Prohibited; runtime must enforce tenant isolation |

## Data classes
Manifest permits public, internal and confidential input categories subject to caller policy. Personal and safety-critical data are not declared as supported classes for this version. Do not include unnecessary personal data.

## Runtime controls
The calling runtime must authenticate the principal, enforce tenant isolation, validate entitlement and payload, apply retention policy, and prevent untrusted record content from being treated as instructions.

## Revocation
Disable invocation at the registry/runtime policy layer. This package does not implement a registry, permission enforcement point or kill switch.

## Review
Permissions must be reviewed before any new tool, network, storage, personal-data or safety-critical capability is added.
