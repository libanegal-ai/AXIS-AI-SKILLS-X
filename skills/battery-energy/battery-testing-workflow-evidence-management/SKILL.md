# AX-BAT-10 — Battery Testing Workflow & Evidence Management

Version 0.1.0 | Draft reference implementation

## Purpose
Structure test plans, test executions, equipment/calibration declarations, measurements and evidence references. Preserve traceability and classify workflow completeness without asserting laboratory accreditation or product safety.

## Workflow states
planned, in_progress, completed, blocked, cancelled. Result states: pass, fail, inconclusive, not_assessed. These are caller-declared test outcomes, not independent verification.

## Evidence controls
- Each test record references a plan, procedure/version and evidence source.
- Record test operator, equipment identifier and calibration evidence status.
- Preserve measurement units and supplied values; do not reinterpret thresholds.
- Require explicit acceptance criteria and source references for a caller-declared pass/fail result.
- Flag missing provenance, calibration evidence, criteria, or result support.
- Preserve repeated and conflicting records; do not silently select a winner.

## Guardrails
No laboratory execution, calibration validation, accreditation assessment, safety certification, product release decision or automatic test verdict. Human and appropriately qualified laboratory review is mandatory.

## Rights
Use only authorised procedures, standards, test data and evidence. Public availability is not permission. No commercial-use permission is granted by this draft package.
