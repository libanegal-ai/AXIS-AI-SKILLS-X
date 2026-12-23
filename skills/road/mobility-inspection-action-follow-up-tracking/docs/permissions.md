# Permissions and data handling

## Declared execution permissions
- Network access: disabled.
- External services: none.
- Permission scopes: none.
- Execution: request/response only.
- Persistence: none.
- Human approval: required for consequential status transitions.

## Caller responsibilities
The calling platform must authenticate users, enforce role and tenant boundaries, verify that a human decision-maker is authorised, and provide only references the caller is permitted to disclose. This Skill does not validate those controls.

## Data minimisation
Prefer opaque actor, owner, team, inspection, and evidence references. Do not include credentials, access tokens, unnecessary personal details, or sensitive free-text data. Apply the caller's lawful basis, retention schedule, access controls, and deletion policy.

## Rights and third-party materials
No third-party datasets, standards text, code, or external materials are bundled. Any future additions require documented rights covering the intended use, including commercial use where relevant. Public availability alone is not permission. Preserve required attribution and share-alike conditions.

## Licence status
The accompanying LICENSE is a pending-approval notice, not an open-source grant. Commercial use, redistribution, adaptation, and sublicensing are not authorised unless the rights holder provides written permission.
