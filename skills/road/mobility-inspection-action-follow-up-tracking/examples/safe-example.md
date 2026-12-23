# Safe example (illustrative only)

## Input concept
- Request: `REQ-100`
- Inspection reference: `INSP-2026-0042`
- Proposed action: “Arrange a qualified human review of the recorded inspection observation.”
- Source finding reference: `FIND-07`
- Initial workflow status: `awaiting_human_approval`
- No owner or due date is supplied.

## Expected handling
The Skill returns a draft administrative task with the supplied finding reference and exact action wording. It does not select a technician, prescribe a repair, set a deadline, decide urgency, or make a safety determination.

## Completion example
A caller may later supply an explicit human completion confirmation containing an actor reference, timestamp, decision value `completion_confirmed`, and optional evidence references. The Skill may record the workflow status as `completed_human_confirmed`, while clearly stating that it has not authenticated the actor or evaluated the evidence and that this is not a technical or safety clearance.

All identifiers above are fictional. This example is not an instruction to perform vehicle work.
