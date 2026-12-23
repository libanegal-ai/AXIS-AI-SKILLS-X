# AXIS Battery Data Ingestion & Normalisation

**Skill ID:** `axis.battery.data-ingestion-normalisation`  
**Version:** `0.1.0` · **Lifecycle:** Draft · **Execution:** Local deterministic Python reference

## Purpose
Normalises a bounded set of caller-supplied structured battery observations while preserving source value, unit, timestamp, source reference and order.

## Supported conversions
- Voltage: mV/V → V
- Current: mA/A → A
- Temperature: °F/°C/K → °C
- Energy: kWh/Wh → Wh
- Capacity: mAh/Ah → Ah
- Power: kW/W → W
- State of charge: fraction/% → %

Unsupported parameter/unit pairs are preserved with `status=unsupported`; no conversion is guessed. The implementation does not enforce generic physical or safety thresholds.

## Run tests
```bash
python -m unittest discover -s tests -v
```

No third-party Python dependencies are required.

## Call
Import `normalise_payload` from `src.ingestion`. The host must authenticate the caller, bind asset and tenant access, and enforce retention policy.

## Boundaries
No proprietary BMS/CAN/file parsing, database, registry, network, OEM integration, device control, SOC/SOH estimation, safety assessment or compliance claim. Source authenticity and measurement accuracy are not verified.

## Rights
Draft package. Commercial use is not approved. No third-party datasets, vendor specifications, protocol definitions or standards text are included.
