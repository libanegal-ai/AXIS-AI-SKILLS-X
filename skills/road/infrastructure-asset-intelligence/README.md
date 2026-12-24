# AXIS Road Infrastructure Asset Intelligence v0.1.0

A first-party, clean-room Skill for deterministic structuring of caller-supplied road infrastructure asset metadata.

## Scope
- Road signs, barriers, street lights, drainage assets and road-surface segment references.
- Captures caller-supplied jurisdiction, authority, source and observation references.
- Flags damaged, missing, obstructed or unknown conditions for human follow-up.
- Preserves a SHA-256 digest of the submitted source record.

## Explicit boundaries
This Skill does not discover assets, ingest images/video, perform computer vision, authenticate the reporter or authority, validate legal powers, determine statutory compliance, certify road safety, issue public instructions, enforce traffic rules or dispatch maintenance. It does not control infrastructure. The tenant reference is required input; tenant isolation must be enforced by the host runtime.

## Run tests
```sh
python -m unittest discover -s tests -v
```

Synthetic fixtures only. No third-party datasets, standards text, authority records or proprietary source material are bundled.

## Lifecycle and rights
Draft / test-only. The package rights notice is not an open-source licence. External distribution or commercial use requires written approval from the rights holder.
