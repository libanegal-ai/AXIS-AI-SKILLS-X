# Permissions and data handling

## Declared execution permissions
- Network access: disabled.
- External services: none.
- Permission scopes: none.
- Execution: request/response only.
- Persistence or source-record mutation: none.
- Tenant isolation: required.
- Human/issuer review: required for interpretations and entitlement decisions.

## Caller responsibilities
The caller must authenticate users, enforce tenant and record-level access, confirm lawful authority to process policy and claim data, and authenticate issuer decisions using independent processes. This Skill does not perform those checks.

## Data minimisation
Use opaque asset, policy, issuer, claim, actor, and evidence references. Avoid credentials, tokens, unnecessary personal details, and sensitive free text. Apply the caller's lawful basis, retention, access, and deletion requirements.

## Rights and third-party materials
No third-party policy wording, datasets, standards text, code, or external materials are bundled. Future additions require documented rights for intended use, including commercial use where relevant. Public availability is not permission. Preserve attribution and share-alike obligations where applicable.

## Licence status
The accompanying LICENSE is a pending-approval notice, not an open-source grant. Commercial use, redistribution, adaptation, and sublicensing are not authorised unless the rights holder provides written permission.
