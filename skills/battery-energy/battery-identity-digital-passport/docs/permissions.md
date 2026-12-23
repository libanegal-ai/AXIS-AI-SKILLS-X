# Permissions and Data Handling

## Skill permissions
- Network: none.
- Filesystem mutation: none.
- Database or registry: none.
- Device/BMS/charger control: none.
- External services: none.
- Required runtime scopes: none declared.

## Host responsibilities
The host must authenticate the caller, derive tenant identity from a trusted principal, enforce tenant-scoped access, apply retention/deletion policy and audit access where required. Never trust a tenant namespace supplied by an untrusted client without binding it to the authenticated tenant context.

## Data minimisation
Only submit the identifier and source metadata needed for the task. Avoid personal data, secrets and unrelated customer information. Do not place production records in repository fixtures.

## Rights
No external datasets, OEM specifications, standards text, third-party code or external model assets are included. Commercial use remains disabled pending written rights approval.
