# AXIS Battery Identity & Digital Passport

**Skill ID:** `axis.battery.identity-digital-passport`  
**Version:** `0.1.0`  
**Lifecycle:** Draft  
**Risk:** Moderate; human review required  
**Execution:** Local deterministic Python reference; read-only; no network

## Purpose
Structures declared battery, pack, module or system identifiers and provenance metadata into a provisional AXIS identity assessment.

## Package
- `SKILL.md` — operating and safety instructions.
- `manifest.json` — AXIS Universal Skill Manifest v1.0.
- `schemas/` — JSON input/output contracts.
- `src/identity.py` — deterministic reference logic.
- `tests/test_identity.py` — standard-library unit tests.
- `tests/test-cases.yaml` — test catalogue.
- `examples/synthetic-example.json` — synthetic fixture only.
- `docs/` — limitations and permissions.

## Run tests
From this directory:

```bash
python -m unittest discover -s tests -v
```

No third-party Python dependencies are required by the reference implementation.

## Use
Call `assess_identity(payload)` from `src.identity`. Validate and authorise tenant context in the host before invoking the function. The package itself does not authenticate callers or isolate tenants.

## Important boundaries
- The AXIS reference is provisional and namespace-scoped.
- No manufacturer, OEM or external registry lookup is performed.
- Identifier syntax and source metadata are not proof of authenticity.
- No legal ownership, title, condition, safety, compatibility or compliance decision is made.
- Human review is always required for consequential use.

## Rights
This package is a draft. Commercial use is not approved. No third-party datasets, standards text, code or external content are included. See `LICENSE` and `docs/permissions.md`.
