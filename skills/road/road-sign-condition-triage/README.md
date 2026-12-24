# Road Sign Condition & Maintenance Triage Skill

**Version:** 0.1.0  
**Status:** Draft reference package; not published or approved for production.

## Capability
Validates authorised, caller-supplied road-sign observations and produces a deterministic, source-attributed record for human review.

## Quick test
```bash
python -m unittest discover -s tests -v
```

Python standard library only. No network access or external dependencies.

## Integration contract
The AXIS host must authenticate the actor, enforce tenant isolation and the `road.signs.assess` permission, apply purpose limitation, and write the required audit record. This package does not implement those host controls.

## Non-goals
No camera/image recognition, map lookup, legal interpretation, statutory compliance decision, safety certification, traffic control, penalty, enforcement, work-order dispatch or maintenance approval.

## Rights
The included LICENSE is a rights-status notice, not a licence grant. External distribution or commercial use requires documented permission.
