# AX-BAT-09 — Battery Compatibility & Configuration Assessment

Version 0.1.0 | Draft reference implementation

## Purpose
Compare caller-supplied battery and application configuration attributes against explicit, source-referenced compatibility requirements. Identify missing evidence and mismatches for qualified review.

## Scope
- Chemistry, nominal voltage and declared operating voltage range.
- Capacity and energy ratings with explicit units.
- Application and asset context.
- Connector/interface identifiers as declared metadata.
- Physical and electrical configuration attributes supplied by the caller.
- Requirement-by-requirement evidence and mismatch reporting.

## Guardrails
This tool does not certify compatibility, approve installation, determine safe operation, or replace OEM engineering documentation. It does not infer requirements, assume connector equivalence, validate physical fit, perform electrical calculations for installation, or authorise modifications. A match means only that supplied fields match supplied requirements. Human/OEM review is mandatory.

## Rights
Use only authorised technical specifications and datasets. Public availability is not permission. No commercial-use permission is granted by this draft package.
