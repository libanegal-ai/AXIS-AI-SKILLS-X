# AXIS Battery & Energy — 16 Skills

**Engineering status:** reference implementation / draft  
**Commercial status:** not authorised by the package licence notices  
**Production status:** not approved

This directory contains the 16 Battery & Energy Skill packages listed below. Each package has its own `SKILL.md`, manifest, input/output JSON Schemas, synthetic example, permissions/limitations documentation, implementation module and unit tests.

| # | Package | Primary purpose |
|---:|---|---|
| 1 | `battery-charging-energy-performance` | Charging session and energy-performance analysis |
| 2 | `battery-compatibility-configuration-assessment` | Battery/system compatibility and configuration checks |
| 3 | `battery-compliance-carbon-sustainability-evidence` | Compliance and sustainability evidence preparation |
| 4 | `battery-condition-intelligence` | Condition indicators from supplied evidence |
| 5 | `battery-data-ingestion-normalisation` | Input ingestion and normalisation |
| 6 | `battery-data-quality-evidence-assessment` | Data quality and provenance assessment |
| 7 | `battery-degradation-remaining-life` | Degradation indicators and remaining-life estimates |
| 8 | `battery-diagnostic-fault-triage` | Diagnostic evidence triage |
| 9 | `battery-identity-digital-passport` | Battery identity and passport records |
| 10 | `battery-incident-recall-safety-notice-triage` | Incident, recall and safety-notice workflow support |
| 11 | `battery-second-life-recycling-pathway-assessment` | Second-life and recycling pathway assessment |
| 12 | `battery-service-lifecycle-record-intelligence` | Service and lifecycle record intelligence |
| 13 | `battery-testing-workflow-evidence-management` | Test workflow and evidence management |
| 14 | `battery-thermal-context-risk-escalation` | Thermal-context risk flagging and escalation |
| 15 | `battery-valuation-residual-value-analysis` | Evidence-based valuation support |
| 16 | `battery-warranty-insurance-evidence-preparation` | Warranty and insurance evidence preparation |

## Validate the complete package set

From the repository root:

```sh
python -m pip install --requirement requirements-battery-ci.txt
python scripts/validate_battery_energy.py
```

The GitHub Actions workflow `.github/workflows/axis-battery-skills-production-matrix.yml` runs package-level tests for all 16 Skills and repository-wide manifest/schema conformance. The validator discovers packages by their `manifest.json` files, so supporting documentation directories (including `rights/`) are not misclassified as Skill packages.

## Rights and licensing register

The package-by-package rights decision is recorded in [`rights/RIGHTS-AND-LICENSING-REGISTER.md`](rights/RIGHTS-AND-LICENSING-REGISTER.md). All 16 manifests currently set `commercialUseAllowed: false`, and all 16 package notices withhold licence permission. External distribution and commercial use remain blocked until documented rights clearance is completed for each package and every bundled component.

## Release boundaries

- Manifests remain in draft lifecycle status. A green CI run establishes only that the tested code and package contracts passed on that commit.
- Package licence notices currently grant no commercial-use permission. Do not distribute or monetise a package until the relevant rights holder has supplied documented permission or the package has an approved licence.
- Synthetic examples are test fixtures, not validated battery datasets. Use only data and dependencies with documented rights for the intended use.
- Outputs are decision support. They do not certify battery condition, safety, compliance, warranty eligibility or insurance eligibility.
- Do not infer universal thresholds across chemistries or applications. Any domain model requires validated, chemistry- and application-specific evidence and qualified review.
- These Skills do not replace a BMS, protection electronics, OEM safety controls, charger safeguards, accredited laboratories or qualified engineering judgement.
- No device control, safety-critical actuation or unsupervised operational decisions are authorised by these reference packages.

## Production acceptance still required

1. Complete all 16 package conformance suites on the release-candidate commit.
2. Validate domain behaviour using authorised, representative, chemistry/application-specific datasets and calibrated measurement sources.
3. Complete the real host integrations: OIDC identity and membership, KMS/HSM key lifecycle, PostgreSQL 16+ with RLS, private evidence object storage, TLS ingress, monitoring, backup/restore and incident response.
4. Deploy to a controlled staging environment and record end-to-end acceptance evidence, including cross-tenant isolation and fail-closed dependency behaviour.
5. Complete independent security assessment, privacy/legal review, battery-domain review and documented rights/licence clearance.
6. Obtain named release-owner approval before production traffic or commercial distribution.

**Current release decision: engineering reference baseline only; staging acceptance, production release and commercial release remain blocked pending the evidence above.**
