---
name: "AXIS Universal Asset Identity"
description: "Structures asset identity claims and identifier aliases while preserving issuer provenance, conflicts and verification limits."
---

# FND-002 — Universal Asset Identity

**Skill ID:** `axis.foundational.universal-asset-identity`  
**Version:** 0.1.0  
**Lifecycle:** draft — not approved for production or commercial distribution.

## Purpose
Create a consistent identity-claim envelope for a mobility asset and associate explicitly supplied external identifiers with that asset without losing their namespace, issuer, evidence reference or assertion status.

## Domain scope
Cross-domain identity data structures for road and electric mobility, aviation, maritime, railway, heavy equipment, public transport and micromobility. This is a common identity-recording contract, not proof that every domain-specific registry or identifier scheme is supported.

## Use when
- An authorised caller needs to structure an asset's declared identifiers.
- Different identifier namespaces need to be represented without conflating their meaning.
- Duplicate or conflicting identifier claims need to be surfaced for human review.

## Do not use when
- The caller needs legal ownership, title, registration, airworthiness, seaworthiness, railworthiness or asset authenticity established.
- A VIN, serial number, registration, MMSI, IMO, tail number or other identifier needs to be independently looked up or authenticated.
- The Skill is expected to merge two asset records automatically, mint a globally unique registry ID, or modify an external registry.

## Required inputs
See `schemas/input.schema.json`. The caller supplies an opaque AXIS asset ID, domain, identity claims and provenance metadata. The AXIS asset ID is a caller/registry-issued reference; this Skill does not mint or reserve it.

## Workflow
1. Validate request envelope and basic required fields.
2. Preserve identifier namespace and original value; apply only conservative whitespace trimming for duplicate comparison.
3. Detect repeated identifiers within the request and conflicts where the same namespace/value is asserted for different AXIS asset IDs.
4. Preserve issuer, evidence reference, assertion time and declared verification state.
5. Never upgrade a claim's verification state.
6. Return identity records and findings; require human review for collisions or unverified claims.

## Identity principles
- An identifier is meaningful only with its namespace and issuing context.
- Equal strings in different namespaces are not assumed equivalent.
- Similar names or descriptive attributes are not identity proof.
- A duplicate identifier is a collision signal, not permission to merge records.
- Source references and issuer declarations are assertions until independently validated.
- No identity claim is emitted as verified by this Skill.

## Deterministic implementation
`src/identity.py` provides a pure, standard-library reference function. It does not access the network, registry databases, files, cryptographic keys or external services. Host-side JSON Schema validation, authentication, authorisation, tenant isolation and persistence are outside this package.

## Safety, privacy and human review
Read-only record structuring. Do not use this output to authorise asset operation, transfer ownership, approve financing/insurance, determine legal status or bypass domain-specific controls. Identifier values can be sensitive or linkable; minimise access and apply caller retention policies. Collisions and unverified claims require human review.

## Output
See `schemas/output.schema.json`. Verification remains `not_independently_verified`; the Skill reports only the verification state supplied in each claim, labelled as a source assertion.

## Limitations and rights
See `docs/limitations.md`, `docs/permissions.md` and `LICENSE`. Commercial use and redistribution are not authorised pending documented rights review.
