# AXIS Mobility Warranty & Service Entitlement Record Structuring Skill

**Skill ID:** `axis.mobility.warranty-service-entitlement-record-structuring`
**Version:** `0.1.0`
**Status:** Proposed specification; subject to review and validation
**Domain:** Road and electric mobility

## Purpose
Structure caller-supplied warranty and service-entitlement records while preserving source references and supplied wording. Organise coverage dates, covered items, exclusions, service conditions, geographic limitations, transferability, claim-process text, and issuer decisions explicitly supplied by the caller.

## Core behaviour
1. Validate requests against the input schema.
2. Preserve issuer, source and document references.
3. Separate supplied terms from structured extraction.
4. Report missing or conflicting dates and terms; never infer them.
5. Record issuer decisions only when supplied with a decision reference.
6. Distinguish a recorded issuer decision from an AXIS decision.
7. Preserve claim and service-history references without validating them.

## Mandatory boundaries
- Do not determine whether a warranty is valid, active, enforceable, transferable, or applicable.
- Do not decide claim eligibility, accept/reject a claim, calculate a payable amount, or interpret exclusions as legal advice.
- Do not infer missing coverage dates, extend periods, or resolve conflicting terms.
- Do not authenticate the issuer, policy, contract, document, signature, timestamp, or evidence.
- Do not assess whether maintenance complied with warranty conditions.
- Do not assess vehicle safety, roadworthiness, repair quality, or fitness for service.
- Do not contact an issuer, retrieve policies, submit claims, update records, or call external services.
- Never present an issuer's supplied decision as an AXIS decision.

## Output contract
Return structured records with source references, preserved terms, missing-field indicators, validation issues, and limitations. Set `entitlementDeterminationMade` and `authenticityAssessed` to false.

## Human governance
Any interpretation, claim decision, dispute resolution, or legal conclusion must be made by the responsible issuer, authorised professional, or qualified human decision-maker. This Skill only organises supplied information.

## Validation status
The test catalogue is proposed and has not been executed. This specification is not a warranty adjudication engine, legal opinion, issuer integration, or production approval.
