# Limitations and safe-use constraints

## No risk assessment
The word “risk” in the Skill title refers only to the caller's supplied context. The Skill does not calculate, infer, rank, or score risk, hazard, severity, urgency, priority, or safety.

## Routing depends on supplied governance
The Skill can only match explicit concern labels against an explicitly supplied routing directory. It cannot verify that the directory is current, authorised, complete, or operationally suitable. A routing directory must be approved and maintained by the deploying organisation.

## No real-world dispatch
The Skill does not send messages, create tickets, notify recipients, assign work, contact emergency services, or trigger any external workflow. Its output is a suggestion for a human to review.

## No operational direction
The Skill does not determine whether an asset should operate, be isolated, stopped, repaired, inspected, or returned to service. It does not replace emergency plans, qualified personnel, manufacturer instructions, protective systems, accredited testing, or applicable law.

## Ambiguity and missing context
If a concern label is missing, unclear, or unsupported by the supplied directory, the Skill must return an unresolved human-review outcome. It must not infer recipients, deadlines, response times, escalation chains, or service levels.

## Privacy and confidentiality
Inputs should contain only the minimum information needed. Do not include personal contact details, health information, credentials, or confidential records unless the deploying organisation has an approved lawful basis and suitable controls.

## Human oversight
Every route suggestion requires human confirmation. The organisation remains responsible for route ownership, emergency procedures, contact accuracy, access control, audit trails, and escalation policy.

## Scope and validation
Version 0.1.0 is limited to road and electric-mobility inspection workflows. This specification and its proposed tests do not establish runtime correctness, operational reliability, safety, legal compliance, or production readiness.
