# AXIS Mobility Inspection Report Structuring Skill

**Version:** 0.1.0  
**Status:** Draft reference package; not approved for operational use.

## Purpose
Structures user-supplied road and electric mobility inspection notes into a draft report for human review. It does not diagnose an asset or make safety, roadworthiness, legal or certification decisions.

## Package contents
- `SKILL.md` — bounded operating instructions.
- `manifest.json` — AXIS manifest using the repository's current manifest shape.
- `schemas/` — input and output JSON Schema contracts.
- `tests/test-cases.yaml` — initial behavioural test catalogue.
- `examples/safe-example.md` — synthetic example.
- `docs/` — permissions and limitations.

## Use
Import the package into a compatible assistant environment that supports the documented Skill instruction format. Read `SKILL.md`, validate inputs against the input schema and validate generated outputs against the output schema. Runtime compatibility has not yet been independently tested.

## Permissions
No external tools, network access, database access or write permissions are required.

## Testing
The YAML file is a test specification, not evidence that tests have been executed. A test harness and machine-verified results must be produced separately.

## Licensing
See `LICENSE` and the manifest. The package is not granted an open-source or commercial-use licence by this repository template. Obtain written approval of licensing terms before redistribution or commercial use.

## Safety
Every output is a draft requiring qualified human review. This Skill is not an inspection, diagnostic, safety assurance or certification system.
