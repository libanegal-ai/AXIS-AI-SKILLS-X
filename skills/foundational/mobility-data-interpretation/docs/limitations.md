# FND-001 Limitations

## Capability boundary
FND-001 performs bounded structural and metadata interpretation. It does not provide universal semantic understanding of mobility data. It does not map proprietary codes, decode arbitrary binary formats, infer units, convert measurements or establish whether a value is physically plausible.

## Provenance
A source reference and source type are supplied assertions. The Skill preserves them but does not authenticate the source, verify signatures, establish chain of custody or independently validate the record.

## Freshness
Staleness is evaluated only when the caller supplies a valid reference time and stale-window value. The result is a metadata warning, not a determination that the underlying asset condition has changed.

## Contradictions
The reference implementation flags different values for the same field when their declared units match. It does not decide which value is correct. Values expressed in different units are not compared or converted.

## Domain competence
The seven domain labels are routing/context metadata. This package has not undergone separate aviation, maritime, railway, heavy-equipment, public-transport, road or micromobility domain validation.

## Model limitations
No LLM or model-assisted semantic interpretation is implemented. If introduced later, it requires a separately reviewed adapter, model/version disclosure, evaluation evidence, prompt-injection controls and clear labelling of generated inferences.

## Safety and compliance
No safety threshold, diagnostic conclusion, fitness-for-service decision, statutory inspection, regulatory compliance determination or certification is produced. Do not use this Skill as a substitute for manufacturer controls, certified systems, accredited testing or qualified professionals.

## Failure handling
Malformed input should be rejected by the caller's schema validator. The reference function also performs defensive checks, but is not a complete JSON Schema validator. A runtime integration must validate both input and output against the pinned schemas.

## Evidence status
Source files and test definitions do not prove runtime deployment or test execution. No independent security review, domain validation, legal review or production approval is claimed.
