# AX-BAT-06 — Battery Diagnostic & Fault-Triage Structuring

Version: 0.1.0  
Status: Draft reference implementation; domain validation required.

## Purpose
Structure caller-supplied diagnostic observations, fault codes and supporting evidence into a traceable triage record. It does not diagnose the physical cause of a fault or determine whether an asset is safe to operate.

## Behaviour
- Preserve the supplied fault code and source context.
- Validate required fields, timestamps and provenance.
- Group repeated identical observations without deleting source records.
- Flag conflicting descriptions or severity labels for human review.
- Apply only caller-supplied mapping rules; no built-in universal code dictionary or severity threshold.
- Return an evidence checklist and a non-authoritative triage state.

## Safety
Never clear fault codes, command a BMS, charger or vehicle, suppress an OEM warning, or issue a release-to-service decision. Emergency actions must follow OEM instructions and applicable procedures, not this Skill. Qualified personnel retain decision authority.

## Rights
Use only authorised diagnostic data and mappings. Publicly accessible code lists are not automatically licensed for reuse. No commercial-use permission is granted by this draft package.
