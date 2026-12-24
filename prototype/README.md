# AXIS Battery & Energy — 16-Skill Prototype

A local-only demonstration interface that invokes the existing 16 deterministic, read-only Battery & Energy Skill reference implementations.

## Run

From the repository root:

```bash
python -m pip install -r requirements-battery-ci.txt
python prototype/axis_battery_prototype.py
```

Open **http://127.0.0.1:8765** on the same machine. The prototype binds only to loopback; it is not exposed to a LAN or public internet.

## Included capabilities

All 16 Skills are registered from their existing package source entrypoints. The prototype validates each request against that Skill's JSON Schema Draft 2020-12 input schema before invoking the package implementation.

API:
- `GET /api/health`
- `GET /api/skills`
- `POST /api/run/{skill-slug}` with a JSON object body

The browser page lists all 16 Skills, automatically loads each package's synthetic example, accepts edited JSON input and displays structured JSON output. Each example can be executed directly as a smoke test. For accurate request shapes, consult each package's `schemas/input.schema.json` and `examples/synthetic-example.json`.

## Security and product boundaries

- Local loopback binding only; no authentication is implemented. Do not expose this prototype to a network.
- No database, persistence, telemetry, outbound network, external registry, cloud service, live BMS/OEM/charger interface, or device control.
- The Skills remain read-only and must not replace BMS, protection electronics, OEM safety controls, charger safeguards, or accredited laboratories.
- No generic battery safety thresholds are introduced. Chemistry/application-specific assessment and qualified human review remain necessary.
- Outputs are not certification, legal compliance determinations, ownership verification, warranty decisions, safety clearance, installation approval, or permission to release a battery.
- Use synthetic or otherwise authorised data only. Do not submit secrets or personal data.
- All packages remain draft and `commercialUseAllowed=false`; this prototype does not grant rights to redistribute or commercially deploy the packages.

This is a developer demonstration prototype, not a production service.
