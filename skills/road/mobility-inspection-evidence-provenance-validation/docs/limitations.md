# Limitations — AXIS Mobility Inspection Evidence & Provenance Validation

## Intended use
A metadata checklist for supplied road and electric-mobility inspection evidence records. It identifies field presence, basic syntax issues, and visible contradictions within the submitted metadata.

## What is not verified
This Skill does not establish:
- that an evidence item exists or matches its reference;
- the identity, authority, competence, or honesty of a submitter or author;
- the actual capture time, location, or device;
- the accuracy or completeness of a record;
- that a file has not been changed;
- a hash match, digital signature, certificate, timestamp authority, or cryptographic proof;
- an unbroken chain of custody;
- legal admissibility, regulatory compliance, inspection validity, or asset safety.

## Hash and signature boundary
A digest string and algorithm label may be recorded and checked for basic textual completeness only. The Skill does not access file bytes, calculate a digest, compare digests, verify signatures, validate certificates, or contact trust services. Do not label a supplied digest as verified.

## Chronology and custody
Chronology checks may flag obvious textual inconsistencies only when timezone and relevant context are explicit. Missing custody events mean only that no events were supplied to this Skill; they do not prove that custody did not occur or was broken.

## Human review
Qualified reviewers must examine original evidence and source systems before relying on it. Suspected alteration, conflicting provenance claims, missing critical records, or consequential use must be escalated.

## Domain boundary
Version 0.1.0 is limited to road and electric mobility. Other domains require separate domain analysis, metadata definitions, validation and approval.

## Operational status
Draft specification only. No runtime compatibility, executed test results, cryptographic capability, security assurance, legal approval, or production readiness is claimed.
