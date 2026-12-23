# Permissions and data handling

## Declared execution permissions
- Network access: disabled.
- External services: none.
- Permission scopes: none.
- Execution: request/response only.
- Persistent storage or source-record mutation: none.
- Tenant isolation: required.
- Human review: required for ambiguity, applicability questions, or any safety-related operational interpretation.

## Caller responsibilities
The caller must authenticate users, enforce tenant and record-level access, establish lawful authority to process vehicle identifiers and any personal data, and independently consult official manufacturer/regulator channels where needed. This Skill does not authenticate users, sources, notices, or vehicles.

## Data minimisation
Prefer opaque asset, issuer, notice, source and evidence references. Treat VINs, serials, owner details and location information as potentially sensitive. Avoid credentials, tokens and unnecessary personal information. Apply the caller's lawful basis, retention, access and deletion requirements.

## Rights and third-party materials
No manufacturer notice text, recall dataset, regulator content, third-party code or external materials are bundled. Any future inclusion requires documented rights for the intended use, including commercial use where relevant. Public availability is not permission. Preserve attribution, notices and share-alike obligations where applicable.

## Licence status
The accompanying LICENSE is a pending-approval notice, not an open-source grant. Commercial use, redistribution, adaptation and sublicensing are not authorised unless the rights holder provides written permission.
