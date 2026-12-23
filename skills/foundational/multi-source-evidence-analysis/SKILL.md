---
name: "AXIS Multi-Source Evidence Analysis"
description: "Structures evidence records from multiple supplied sources, detects explicit conflicts and preserves provenance without claiming independent verification."
---

# FND-004 — Multi-Source Evidence Analysis

**Skill ID:** `axis.foundational.multi-source-evidence-analysis`  
**Version:** `0.1.0`  
**Lifecycle:** draft; not approved for production or commercial distribution.

## Purpose
Organise caller-supplied evidence records, compare records that share an explicitly supplied subject and claim key, identify exact-value agreement or disagreement, and preserve source lineage and uncertainty.

## Use when
- Evidence records from different systems or documents need structured comparison.
- A reviewer needs to see which sources support, contradict or do not address a claim.
- Evidence completeness and provenance must be exposed to a downstream human reviewer.

## Do not use when
- Independent authentication, forensic validation, legal admissibility or certification is required.
- A safety-critical or regulatory decision must be made automatically.
- Records require semantic interpretation beyond the deterministic comparison rules in this package.

## Workflow
1. Validate the evidence request and each record.
2. Preserve each source reference, source type, subject, claim key, value and assertion status.
3. Group records only when the supplied subject and claim key match exactly.
4. Compare canonical JSON values deterministically: exact equality is agreement; unequal values are a conflict requiring review.
5. Identify single-source claims as uncorroborated by this input set.
6. Never treat agreement as independent verification or infer source authority.
7. Escalate conflicts, malformed records and declared safety-critical use to human review.

## Comparison semantics
This version performs exact structured-value comparison only. It does not apply fuzzy matching, weighting, source reputation, temporal precedence, statistical fusion, semantic equivalence or truth scoring. Missing claims are not contradictions.

## Safety and human review
Read-only. No source is authenticated and no evidence is certified. Never use the output as the sole basis for operational release, navigation, dispatch, maintenance release, incident attribution, insurance settlement, regulatory compliance or any safety-critical decision.

## Privacy and rights
Minimise personal, location and safety-sensitive data. Host systems must enforce authorisation, tenant isolation, retention and deletion. Commercial use and redistribution are not authorised pending documented rights review.
