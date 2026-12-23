# Permissions and data handling

## Declared execution permissions
- Network access: disabled.
- External services: none.
- Permission scopes: none.
- Execution: request/response only.
- Persistence or source-record mutation: none.
- Tenant isolation: required.

## Caller responsibilities
The caller must authenticate users, enforce tenant and record-level access, validate its authority to submit each record, and ensure that supplied references do not disclose records across organisational boundaries. This Skill does not authenticate any person or source.

## Data minimisation
Use opaque asset, record, organisation, service-provider, actor, and evidence references. Avoid credentials, tokens, unnecessary personal details, and sensitive free text. Apply the caller's lawful basis, retention, access, and deletion requirements.

## Rights and third-party materials
No third-party datasets, standards text, code, or external materials are bundled. Future additions require documented rights for the intended use, including commercial use where relevant. Public availability is not permission. Preserve attribution and share-alike obligations where applicable.

## Licence status
The accompanying LICENSE is a pending-approval notice, not an open-source grant. Commercial use, redistribution, adaptation, and sublicensing are not authorised unless the rights holder provides written permission.
