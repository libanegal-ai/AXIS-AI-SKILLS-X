---
name: AXIS Battery Identity & Digital Passport
id: axis.battery.identity-digital-passport
version: 0.1.0
status: draft
---

# AXIS Battery Identity & Digital Passport

## Purpose
Create a structured, provenance-aware record for a battery asset, pack or module using identifiers and attributes supplied by an authorised caller. Link declared configuration and lifecycle references without asserting legal ownership, authenticity, title, safety or certification.

## Supported context
Initial scope: battery and energy assets associated with road/electric mobility, heavy equipment and stationary/critical-power contexts. Applicability must be selected explicitly. This first reference implementation validates a limited metadata contract only.

## Use when
- An authorised user needs a consistent internal AXIS reference for a battery asset.
- A source record needs to be attached to a declared battery identity.
- A user needs to distinguish source-reported identifiers from AXIS-generated references.

## Do not use when
- The task requires proving legal ownership, title, manufacturer authenticity, stolen-status clearance or chain of custody.
- A user asks AXIS to certify a battery, determine that it is safe, or approve installation or use.
- The source is unauthorised, rights are unclear, or tenant access cannot be established.
- An asset cannot be distinguished sufficiently for the requested consequential action.

## Required inputs
See `schemas/input.schema.json`. Required fields include request ID, application context, asset type and at least one declared identifier. Identifier source and capture timestamp are required for every identifier. Chemistry and configuration are optional and must not be guessed.

## Workflow
1. Validate the request and supported application context.
2. Preserve submitted identifier values; do not normalise by silently changing source values.
3. Validate identifier type, bounded length and source metadata.
4. Generate a deterministic AXIS reference from the tenant-scoped request's declared identifier set only when the caller supplies a stable namespace key; otherwise return a pending identity state.
5. Report duplicate candidates only when a trusted registry lookup is explicitly provided by the host. This package performs no registry lookup.
6. Separate AXIS-generated reference from manufacturer-issued identifiers and submitter assertions.
7. Mark identity as provisional and require human review before merging records or taking consequential action.
8. Return the output contract and limitations.

## Tools and permissions
No external tools, network access, database access, registry lookup, file mutation or device actuation. The reference function is deterministic and local. Tenant isolation and authentication must be enforced by the host runtime.

## Safety and human review
This Skill does not establish battery safety, condition, compatibility, ownership, title, authenticity, recall status or regulatory compliance. Human review is required before record merges, ownership-related decisions, warranty/insurance decisions or operational use.

## Privacy and data handling
Collect the minimum identifier metadata required. Do not include personal data unless separately authorised and necessary. Do not store secrets or raw customer datasets in the package. The host must enforce tenant access, retention and deletion policy.

## Output
Structured identity assessment with AXIS reference (if safely derivable), declared identifiers, provenance notes, warnings, provisional status and human-review requirement.

## Limitations
See `docs/limitations.md` and `docs/permissions.md`.

## Examples and tests
See `examples/synthetic-example.json` and `tests/test-cases.yaml`. Examples are synthetic.
