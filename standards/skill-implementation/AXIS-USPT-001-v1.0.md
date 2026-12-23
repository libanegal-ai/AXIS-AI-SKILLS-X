# AXIS Universal Skill Package Template & Reference Implementation

**Document ID:** AXIS-USPT-001  
**Version:** 1.0  
**Status:** Proposed Reusable Package Template — Reference Artefacts Require Validation Before Release  
**Repository:** AXIS-AI-SKILLS-X  
**Path:** standards/skill-implementation/AXIS-USPT-001-v1.0.md

---

## 1. Purpose

This document defines the reusable AXIS Skill package template and a reference implementation pattern. It translates AXIS-USS-001 into a concrete repository layout, authoring checklist, sample manifest, input/output contracts, test structure and release procedure.

The template is not itself an executable runtime. A package built from it becomes an executable or installable Skill only when its declared runtime format, tools, permissions and behaviour are implemented and tested in a supported environment.

## 2. Relationship to the existing standard

This document is subordinate to and must be reconciled with:
- `standards/skill-implementation/AXIS-USS-001-v1.0.md`
- `standards/skill-manifest/skill-manifest.schema.json`
- The AXIS Master Implementation Blueprint.
- Relevant runtime, security, privacy, safety, testing and marketplace specifications.

The checked-in manifest schema is authoritative for accepted field names and types. The example manifest below is illustrative only. Before creating a release package, engineers MUST fetch and validate against the exact current schema rather than assume the example is schema-compatible.

## 3. Canonical directory structure

A standard Skill package SHOULD use this layout:

```text
skills/
  <domain>/
    <skill-id>/
      SKILL.md
      manifest.json
      README.md
      CHANGELOG.md
      LICENSE
      schemas/
        input.schema.json
        output.schema.json
      tests/
        test-cases.yaml
        expected-results/
          README.md
      examples/
        safe-example.md
      docs/
        limitations.md
        permissions.md
```

For a Skill with no external tools, the `tools` declaration must be empty. Optional folders MUST NOT be added merely to make a package look complete. Every shipped file must have a clear purpose and a compatible licence.

## 4. Required package files

| File | Required | Responsibility |
|---|---:|---|
| `SKILL.md` | Yes | Human- and assistant-readable operating instructions |
| `manifest.json` | Yes | Machine-readable identity, version, scope and capabilities |
| `README.md` | Yes | Installation, usage, support and compatibility |
| `CHANGELOG.md` | Yes | Version history and material changes |
| `LICENSE` | Yes | Rights and permitted use |
| `schemas/input.schema.json` | Yes | Input validation contract |
| `schemas/output.schema.json` | Yes | Output validation contract |
| `tests/test-cases.yaml` | Yes | Test catalogue and expected behaviour |
| `docs/limitations.md` | Yes | Boundaries, assumptions and known limitations |
| `docs/permissions.md` | Yes | Tool and data permissions |
| `examples/safe-example.md` | Recommended | Synthetic, non-sensitive example |

A package MUST NOT copy third-party material unless its licence or written permission allows the intended use, including commercial distribution where relevant. Public availability is not permission. If rights are unclear, exclude the material pending written permission. Preserve attribution, share-alike and other applicable obligations.

## 5. Identifier and naming convention

Use a stable reverse-domain-style identifier such as `axis.mobility.hazard-detection`. The directory name SHOULD be a short, lowercase kebab-case slug. Identifiers MUST be unique across the AXIS registry. Version strings MUST follow semantic versioning and each published package version MUST be immutable.

Recommended domain labels are `road`, `aviation`, `maritime`, `rail`, `heavy-equipment`, `public-transport` and `micromobility`. A universal Skill may declare several domains only where its logic and validation genuinely support them; a broad label is not evidence of domain competence.

## 6. SKILL.md template

The following template is a starting point. Replace every bracketed placeholder before publication.

```markdown
---
name: "[Human-readable Skill name]"
description: "[One sentence describing bounded capability]"
---

# [Skill name]

## Purpose
[Describe the task and intended user.]

## Supported domains
[List only domains validated for this Skill.]

## Use when
[Describe suitable invocation conditions.]

## Do not use when
[Describe unsupported or unsafe conditions.]

## Required inputs
[List required fields, units, freshness and source expectations.]

## Workflow
1. Validate input and domain context.
2. Check data completeness, freshness and provenance.
3. Perform the bounded analysis.
4. Separate observations from inferences and recommendations.
5. Identify uncertainty, missing evidence and limitations.
6. Escalate to a qualified human where required.
7. Return the documented output structure.

## Tools and permissions
[Declare exact approved tools; otherwise state that no tools are required.]

## Safety and human review
[State prohibited actions, escalation triggers and approval needs.]

## Privacy and data handling
[State minimisation, permitted use and retention constraints.]

## Output
[Describe the output schema and status values.]

## Limitations
[Link to docs/limitations.md.]

## Examples
[Link to synthetic examples and tests.]
```

The frontmatter format above is a proposed authoring convention. It MUST be adapted to the consuming assistant/runtime's documented format and tested; it is not a universal guarantee of compatibility.

## 7. Illustrative manifest template

The following JSON is conceptual and MUST be reconciled with the repository's canonical JSON Schema before use:

```json
{
  "id": "axis.mobility.hazard-detection",
  "name": "Universal Hazard Detection",
  "version": "0.1.0",
  "status": "proposed",
  "description": "Assists with structured identification and triage of reported mobility hazards.",
  "domains": ["road"],
  "entrypoint": "SKILL.md",
  "input_schema": "schemas/input.schema.json",
  "output_schema": "schemas/output.schema.json",
  "permissions": [],
  "tools": [],
  "dependencies": [],
  "licence": "SEE-LICENSE-FILE",
  "risk_tier": "to-be-assessed",
  "limitations": "docs/limitations.md"
}
```

Do not mark a package `approved`, `verified`, `certified` or `production` unless the corresponding governance process has produced evidence and an authorised decision.

## 8. Input schema pattern

A Skill input schema SHOULD:
- Declare a supported JSON Schema draft.
- Set `additionalProperties` to false unless extension fields are explicitly required.
- Require a request identifier and task context where appropriate.
- Define units and timestamp formats.
- Distinguish user-reported observations from sensor-derived data.
- Include provenance and freshness metadata for evidence inputs.
- Avoid collecting unnecessary personal data.

Illustrative schema:

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "Hazard Analysis Input",
  "type": "object",
  "additionalProperties": false,
  "required": ["request_id", "domain", "description"],
  "properties": {
    "request_id": {"type": "string", "minLength": 1, "maxLength": 128},
    "domain": {"type": "string", "enum": ["road"]},
    "asset_reference": {"type": ["string", "null"], "maxLength": 256},
    "description": {"type": "string", "minLength": 1, "maxLength": 5000},
    "observed_at": {"type": ["string", "null"], "format": "date-time"},
    "source_type": {"type": "string", "enum": ["user_report", "inspection_note", "approved_sensor_summary", "other"]}
  }
}
```

The schema is a design example, not an approved domain hazard taxonomy or a universal risk threshold.

## 9. Output schema pattern

Outputs SHOULD be structured and distinguish analysis from verified evidence. An illustrative response envelope:

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "Skill Result",
  "type": "object",
  "additionalProperties": false,
  "required": ["request_id", "skill_id", "skill_version", "status", "findings", "limitations", "human_review_required"],
  "properties": {
    "request_id": {"type": "string"},
    "skill_id": {"type": "string"},
    "skill_version": {"type": "string"},
    "status": {"type": "string", "enum": ["completed", "partial", "needs_review", "rejected"]},
    "findings": {"type": "array", "items": {"type": "object"}},
    "evidence_references": {"type": "array", "items": {"type": "string"}},
    "limitations": {"type": "array", "items": {"type": "string"}},
    "human_review_required": {"type": "boolean"}
  }
}
```

A result MUST NOT claim that a hazard has been eliminated, an asset is safe, or a system is compliant merely because a Skill generated an output.

## 10. Test catalogue template

Each test case SHOULD include:
- Stable test ID.
- Requirement being tested.
- Input fixture and expected output.
- Expected status and error code.
- Permission assumptions.
- Whether human review is required.
- Test type: positive, negative, boundary, security, privacy or regression.
- Expected result and pass/fail evidence.

Minimum test groups:
1. Valid input.
2. Missing required field.
3. Invalid domain.
4. Excessive input length.
5. Stale or missing evidence.
6. Contradictory observations.
7. Unsupported operating context.
8. Untrusted instruction embedded in input.
9. Permission denied.
10. Tool unavailable or timeout.
11. Sensitive data minimisation.
12. Human escalation.
13. Output schema validation.
14. Version compatibility.
15. Package integrity and dependency checks.

Test fixtures MUST be synthetic or explicitly licensed/authorised for the intended use. No production customer data should be embedded in public repository fixtures.

## 11. README template

Each package README MUST explain:
- What the Skill does and does not do.
- Supported domains and runtime versions.
- Installation or import steps.
- Required configuration and permissions.
- Input/output examples.
- How to run tests.
- Known limitations.
- Licence and attribution.
- Support and security-reporting route.
- Version and release status.

Installation instructions MUST not ask users to paste secrets into prompts or commit credentials to source control.

## 12. CHANGELOG template

Use a dated, versioned change log. Record:
- Added capabilities.
- Changed behaviour or schemas.
- Permission changes.
- Dependency changes.
- Security fixes.
- Deprecated or removed functionality.
- Migration notes.

Any change to data access, tools, permissions, risk tier, domain coverage or safety behaviour requires impact review before publication.

## 13. Permissions document template

For every tool or data source, record:
- Capability name.
- Purpose and allowed operation.
- Resource scope and tenant boundary.
- Read/write classification.
- Required caller role.
- Approval requirement.
- Data returned and sensitivity.
- Rate and cost limit.
- Revocation method.
- Owner and review date.

If no tools are required, explicitly state: "This Skill requires no external tools or elevated permissions."

## 14. Limitations document template

Every package MUST disclose:
- Unsupported domains and contexts.
- Known data-quality dependencies.
- Model or reasoning limitations.
- Uncertainty and confidence interpretation.
- Failure modes and safe fallback.
- Human review requirements.
- Safety and legal boundaries.
- Any unvalidated claims.

## 15. Reference implementation: first pilot selection

The recommended first pilot is a read-only, low-risk **Mobility Inspection Report Structuring Skill**. It transforms supplied inspection notes into a structured draft report without diagnosing an asset, declaring it safe, making a regulatory determination or issuing commands to equipment.

Proposed identifier: `axis.mobility.inspection-report-structuring`.

Proposed initial scope:
- Accept text inspection notes and declared metadata.
- Preserve source statements without inventing missing facts.
- Categorise observations into user-provided labels only.
- Highlight missing fields and contradictions.
- Produce a draft report for human review.
- Include source references where supplied.
- No external tools, no write access and no safety-critical action.

This is a proposed pilot candidate, not an implemented or validated Skill. Domain and user research must confirm its suitability before development.

## 16. Package validation checklist

Before a package is accepted for controlled testing, verify:
- Required files exist and are non-empty.
- JSON parses and validates against pinned schemas.
- Manifest conforms to the canonical repository schema.
- IDs and versions are unique and immutable.
- SKILL.md matches the actual runtime format.
- Inputs and outputs match their schemas.
- Permissions match actual tool calls.
- No undeclared dependencies or network access exist.
- Licence and provenance are documented.
- Third-party rights allow intended use.
- No secrets or personal data are committed.
- Tests include positive, negative and security cases.
- Limitations and safety boundaries are explicit.
- Compatibility is tested on named runtime versions.
- Release status matches evidence achieved.

## 17. Implementation workflow

1. Inspect the current canonical manifest schema and runtime requirements.
2. Copy the approved template into a new Skill directory.
3. Assign unique ID, owner and version.
4. Write bounded SKILL.md instructions.
5. Define input and output schemas.
6. Declare exact tools and permissions, or none.
7. Document provenance, licence and limitations.
8. Create synthetic fixtures and test cases.
9. Run schema, lint, functional, security and privacy checks.
10. Obtain domain review where needed.
11. Publish an immutable package artifact only after authorised approval.
12. Monitor, version, suspend or retire according to evidence and incidents.

## 18. Acceptance criteria

1. Purpose and scope are documented.
2. Canonical directory structure is defined.
3. Required package files are listed.
4. Optional files are controlled.
5. Skill identifiers are unique.
6. Semantic versioning is specified.
7. SKILL.md template is included.
8. Runtime-specific frontmatter caveat is included.
9. Manifest example is included.
10. Canonical schema remains authoritative.
11. Input schema guidance is included.
12. Output schema guidance is included.
13. Test catalogue structure is included.
14. README template requirements are included.
15. CHANGELOG requirements are included.
16. Licence file is required.
17. Provenance is required.
18. Third-party rights are controlled.
19. Public availability is not treated as permission.
20. Attribution and share-alike conditions are preserved.
21. Permission documentation is required.
22. Limitations documentation is required.
23. Tool access is least-privilege.
24. Secrets are excluded from packages.
25. Personal data is minimised.
26. Untrusted input is treated as data.
27. Human review is supported.
28. Safety-critical actuation is excluded.
29. Evidence references are preserved.
30. Tests include negative cases.
31. Security tests are required.
32. Compatibility claims require runtime tests.
33. Release artefacts are immutable.
34. Revocation and retirement are supported.
35. Marketplace claims are evidence-backed.
36. Package status reflects actual evidence.
37. Pilot scope is bounded and read-only.
38. Reference implementation is labelled proposed.
39. Existing AXIS standards are reconciled before release.
40. No implementation, certification or production claim is made without evidence.

## 19. Final status

AXIS-USPT-001 v1.0 defines a reusable package template and a bounded reference implementation pattern for future AXIS Skills. It is a specification and authoring aid. It does not create the pilot Skill, validate the repository's canonical manifest schema, implement a runtime, execute tests or establish compatibility with any assistant.

**Status: PROPOSED REUSABLE TEMPLATE — SUBJECT TO SCHEMA ALIGNMENT AND IMPLEMENTATION VALIDATION.**
