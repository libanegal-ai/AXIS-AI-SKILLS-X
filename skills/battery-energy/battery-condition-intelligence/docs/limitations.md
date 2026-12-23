# Limitations

- Reference implementation only; no validated electrochemical or battery-specific estimation model.
- Values are supplied by callers and are not measured or independently verified by this Skill.
- Chemistry/application are mandatory context labels; no chemistry-specific model or thresholds are implemented.
- SOC and SOH percentage bounds are representation checks, not safety thresholds.
- SOP is preserved in the declared unit; dimensional validation and power capability modelling are not implemented.
- No freshness policy is imposed; only a future observation relative to an optional assessment timestamp is flagged.
- No persistence, authentication, tenant isolation, OEM/BMS connector, sensor calibration, physical plausibility check or production deployment.
- No certification, compliance, warranty, ownership, safety or fitness-for-service conclusion.
