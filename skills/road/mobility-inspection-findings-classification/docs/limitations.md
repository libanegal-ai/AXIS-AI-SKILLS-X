# Limitations — AXIS Mobility Inspection Findings Classification

## Intended use
A narrow text-organisation aid for supplied road and electric-mobility inspection findings. It structures statements for human review; it does not validate the source or the physical asset.

## Explicit exclusions
- Fault diagnosis, root-cause analysis, predictive failure, or technical interpretation.
- Severity, priority, probability, hazard, or risk scoring.
- Roadworthiness, fitness-for-use, safety, or operational release decisions.
- Repair, maintenance, isolation, charging, or handling instructions.
- Legal interpretation, regulatory compliance decisions, inspection approval, or certification.
- Control or actuation of vehicles, batteries, chargers, workshops, or infrastructure.

## Classification limits
Labels are descriptive and non-hierarchical. They are not equivalent to defect taxonomies, regulatory classifications, manufacturer limits, or engineering risk categories. A reported measurement is not verified by being copied into an output. The Skill must not compare measurements against thresholds.

## Human review
A suitably qualified person must inspect original records and relevant physical evidence before any consequential decision. If a finding is ambiguous, conflicting, incomplete, or potentially safety-related, route it to human review without resolving it.

## Data quality and provenance
The Skill can only organise the text and metadata supplied to it. It cannot establish who authored a statement, whether an inspection occurred, whether an instrument was calibrated, or whether a measurement is accurate. Preserve source references and timestamps as supplied; do not invent provenance.

## Domain boundary
Version 0.1.0 is limited to road and electric mobility. Other domains require separate domain analysis, vocabulary, validation and approval; do not assume transferability to aviation, maritime, railway, heavy equipment, public transport, or micromobility.

## Operational status
Draft specification only. No runtime compatibility, executed test results, security assurance, regulatory approval, production readiness, or independent validation is claimed.
