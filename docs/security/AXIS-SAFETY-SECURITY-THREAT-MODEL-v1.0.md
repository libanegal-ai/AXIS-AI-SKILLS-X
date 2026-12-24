# AXIS Safety & Security Intelligence — Threat Model

**Document ID:** AXIS-SAFE-THREAT-001  
**Version:** 1.0  
**Status:** Proposed threat-model baseline — workshop validation required.

## 1. Scope

This threat model covers the AXIS cross-domain Safety & Security Intelligence vertical and its integration with tenant identity, evidence ingestion, Skills Registry, GCTI policy, orchestration, runtime, APIs and customer systems.

It is a defensive engineering model. It does not describe offensive procedures or provide instructions for bypassing real-world security systems.

## 2. Assets requiring protection

- Human safety records, incident narratives and emergency preparedness evidence.
- Physical assets, facilities, site layouts and critical utility dependency records.
- Access-control events and security incident evidence.
- Worker check-in and crowd occupancy observations.
- Tenant identity, approval records, credentials, API keys and signing keys.
- Skill packages, manifests, schemas, model artefacts and policy versions.
- Evidence digests, audit trails, retention settings and legal holds.
- Availability and integrity of the Registry, GCTI, runtime, API and evidence services.

## 3. Trust boundaries

1. Customer source systems and edge devices → AXIS connectors.
2. External users and customer administrators → identity/API gateway.
3. Tenant boundary → Registry, policy, quota and evidence storage.
4. Uploaded evidence/files → parser, malware scanner and quarantine.
5. AI model or agent context → deterministic policy and Skill execution.
6. Skill package → isolated runtime/sandbox.
7. AXIS platform → emergency, access-control, building-management and other operational systems.

The final boundary is read-only by default. Any future write-capable integration requires a separate hazard analysis, explicit customer authorisation, legal review, dual control, rollback design and independent assurance. It is not enabled by the initial Skills.

## 4. Threat scenarios and baseline mitigations

| Threat scenario | Potential impact | Required controls |
|---|---|---|
| Cross-tenant access or confused-deputy behaviour | Exposure or modification of another tenant's records | Signed tenant/actor context, forced RLS, tenant-bound queries, negative isolation tests |
| Forged or replayed sensor/inspection events | False confidence or missed hazard | Source authentication, event signatures, timestamps, sequence/replay checks, provenance labels |
| Malicious or malformed uploaded evidence | Parser compromise or data corruption | Quarantine, file type/size limits, malware scanning, sandboxed parsers, content hashing |
| Prompt injection inside incident notes or documents | Unsafe recommendations or data exfiltration | Treat content as untrusted data, no tool authority from evidence text, strict output schemas, policy outside model |
| Model hallucination or overconfident classification | Incorrect safety priority | Deterministic rules, source citations, uncertainty labels, human review, no unsupported predictive claims |
| Insider misuse or privilege abuse | Unauthorised access or suppressed evidence | Least privilege, separation of duties, just-in-time elevation, immutable audit, dual approval |
| Credential or signing-key compromise | Impersonation or package tampering | KMS/HSM, rotation, revocation, scoped tokens, no secrets in prompts/logs, signed packages |
| Supply-chain compromise | Malicious Skill execution | SBOM, dependency allowlist, provenance attestations, signature verification, reproducible builds |
| Runtime escape or network egress | Data theft or lateral movement | Independent sandbox, deny-by-default egress, process isolation, resource caps, ephemeral filesystem, cleanup tests |
| Evidence deletion or alteration | Loss of accountability | Append-only storage, integrity chains, retention lock, independent backup and audit |
| Denial of service during an incident | Loss of availability | Rate limits, queue isolation, graceful degradation, tested recovery, offline emergency procedures |
| Privacy overcollection or worker surveillance | Harm to individuals and unlawful processing | Data minimisation, pseudonymisation, no biometrics, no covert tracking, retention limits, privacy review |
| Unsafe downstream actuation | Physical injury or property damage | No control scopes, read-only adapters, no actuator fields, separate safety case for any future write path |
| False evacuation or access-control decision | Injury, exclusion or security failure | No autonomous orders or access grants/denials; competent human decision and site-specific approved procedures |

## 5. Safety hazard analysis

At minimum, each customer deployment must perform a site-specific hazard analysis addressing:
- false negative: a real hazard is not surfaced;
- false positive: a safe condition is incorrectly escalated;
- stale evidence: old observations are treated as current;
- missing evidence: an empty record is mistaken for proof of safety;
- conflicting evidence: sources disagree or clocks are unsynchronised;
- inaccessible evacuation route or communication channel;
- sensor failure, calibration drift or network outage;
- unstaffed escalation queue or unavailable reviewer;
- unsafe reliance on an AI-generated priority band;
- incorrect mapping between a facility asset and its physical location.

Mitigation includes visible data freshness, source-quality flags, explicit unknown states, escalation fallback, human review, tested manual procedures and site acceptance.

## 6. Security verification requirements

- Unit tests for forbidden fields, tenant mismatch, timestamp validation, malformed records and deterministic outputs.
- Schema and manifest conformance across every Skill.
- Fuzzing and property-based tests for JSON, Unicode, size limits and parser boundaries.
- Cross-tenant and role-escalation negative tests against real PostgreSQL with production-equivalent roles.
- Concurrency and idempotency tests for approvals, incident creation, evidence writes and quota reservation.
- Connector signature, replay, clock-skew and source-revocation tests.
- Sandbox egress, filesystem, process, resource-limit and secret-isolation tests.
- Backup restore, disaster recovery and evidence integrity verification.
- Tabletop exercises for fire, evacuation, crowd incident, structural concern, utility outage, cyber incident and continuity failure.
- Independent penetration testing, privacy review and competent safety/security professional sign-off.

## 7. Operational controls

Every deployment must name:
- accountable service owner;
- competent safety lead;
- security incident lead;
- privacy/data protection owner;
- site/facility owner;
- on-call reviewer and backup;
- emergency response authority outside AXIS;
- evidence retention and legal hold owner.

Runbooks must define alert acknowledgement, escalation, false-alarm handling, evidence preservation, incident communications, manual fallback, service recovery and post-incident review.

## 8. Residual risks and exclusions

The initial 12 Skills are draft, read-only, synthetic-test reference implementations. They do not authenticate sensor truth, provide certified structural/fire engineering, operate physical security systems, contact emergency services, issue evacuation instructions, diagnose human health, or guarantee prevention of harm.

No threat model is complete without customer-specific architecture, site walk-throughs, applicable law, operational procedures, independent testing and explicit risk acceptance. This document is not a security certification or safety case.


## 9. Defensive cyber-resilience extension

The six cyber-resilience Skills operate only on customer-authorised, pre-collected evidence. They must not initiate scans, exploit findings, collect or validate credentials, execute malware, establish persistence, move laterally, exfiltrate data, open remote shells, change accounts, modify firewalls, isolate networks or shut down services. Findings are advisory and require a qualified security analyst or system owner. Source freshness, source authority, asset criticality, customer-approved baselines and evidence provenance must be explicit. A vulnerability severity label alone is not an exposure assessment. Any future active security testing requires a separately approved scope, written authorisation, controlled test environment, rules of engagement and independent review.
