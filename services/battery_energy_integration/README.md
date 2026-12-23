# AXIS Battery & Energy Integration Runtime v2.0

This package contains:
- Tenant-scoped orchestration contract.
- Fixed allowlist adapters for all 16 AX-BAT reference functions.
- Shared input/result envelope, evidence authorisation and audit callbacks.
- Adapter registry tests and native Skill function execution test.

## Runtime use
`build_skill_adapters(repository_root)` loads only the reviewed source-file/function allowlist. Inject its returned mapping into `BatteryEnergyOrchestrator`. Each call must supply `input.skill_payload` using that Skill's native input contract. The host must validate the native result against that Skill's output schema before persistence.

## Host responsibilities
Supply trusted identity context, tenant-scoped evidence authorisation, append-only audit persistence, database transactions, deployment controls and schema validation.

## Boundaries
The adapters invoke existing deterministic AXIS-authored reference functions. They do not create live OEM/BMS/charger/lab connections, control hardware, verify evidence authenticity, certify compliance or replace human review. No arbitrary or externally fetched code is loaded.