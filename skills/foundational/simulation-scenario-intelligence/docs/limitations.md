# FND-007 Limitations

- This release performs arithmetic what-if comparisons only.
- It is not a physical simulator, digital twin, forecast, Monte Carlo engine or validated engineering model.
- The formula is scenario_value = (baseline_value × multiplier) + additive_delta.
- The caller supplies all assumptions; the Skill does not establish their plausibility, units, source quality or domain applicability.
- It does not model interactions, time dynamics, constraints, stochastic behaviour, causal mechanisms or physical laws.
- It does not calculate confidence intervals, probability of outcomes or safety margins.
- Percentage difference is undefined for a zero baseline and is returned as null.
- Safety-critical declared use blocks scenario calculations.
- Outputs are conditional illustrations, not measured facts, predictions or likely outcomes.
- Host systems remain responsible for authentication, authorisation, tenant isolation, schema enforcement, retention and audit.
