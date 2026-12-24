# Permissions and data handling

## Required host scope
- `road.signs.assess`

The AXIS runtime must validate the authenticated principal, tenant, purpose, scope and applicable policy before invoking this Skill. The Skill package does not grant permissions or authenticate the caller.

## Data
- Classification: internal.
- Expected fields: sign and authority references, sign type, coarse location coordinates, timestamp, source/reporter references, condition and optional notes.
- Do not submit personal information, identifiable images, surveillance footage or credentials.
- Store and retain any resulting records only under an approved host retention policy.

## External access
No network calls, external services or third-party dependencies.
