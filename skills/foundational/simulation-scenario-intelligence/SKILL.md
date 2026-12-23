---
name: "AXIS Simulation & Scenario Intelligence"
description: "Compares bounded what-if scenarios using explicit caller-supplied arithmetic assumptions; does not simulate physical systems."
---

# FND-007 — Simulation & Scenario Intelligence

**Skill ID:** `axis.foundational.simulation-scenario-intelligence`  
**Version:** `0.1.0`  
**Lifecycle:** draft; not approved for production or commercial distribution.

## Purpose
Provide a transparent scenario-comparison calculator for one caller-supplied baseline metric and a set of explicitly defined what-if adjustments.

## Method in version 0.1.0
For each scenario, calculate:
`scenario_value = (baseline_value * multiplier) + additive_delta`
The caller must provide the multiplier and additive delta. The Skill does not choose assumptions, estimate physical parameters or infer likely outcomes. It reports the arithmetic result, absolute difference and percentage difference where defined.

## Boundaries
- This is deterministic arithmetic scenario analysis, not a physical simulation, digital twin, Monte Carlo model, forecast or validated engineering model.
- It does not model interactions between variables, dynamics over time, constraints, stochastic behaviour, causal mechanisms or domain physics.
- Outputs are conditional on supplied assumptions and input values only.
- A zero baseline has no defined percentage change; the field is null.
- Safety-critical declared use blocks scenario calculations.

## Do not use for
Battery safety, thermal runaway, crashworthiness, flight safety, vessel safety, railway signalling, equipment protection, navigation, dispatch, maintenance release, certification or other safety-critical decisions.

## Human oversight
A qualified domain expert must establish whether the assumptions, units, model structure and scenario bounds are meaningful before applying results to real systems. Do not interpret scenario outputs as measured facts or likely outcomes.

## Privacy and rights
Use synthetic or authorised inputs. Minimise personal and precise location data. Host systems enforce access control, tenant isolation, retention and deletion. Commercial use and redistribution are not authorised pending documented rights review.
