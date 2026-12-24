# AXIS Road Sign Intelligence Engine

Version 0.1.0. Initial implementation; CI validation required before acceptance.

## Scope
Validates an authorised road-sign asset reference, jurisdiction and road-authority context, source-backed location, and a reporter-supplied condition observation. Produces a traceable advisory review-priority record.

Condition states: good, damaged, missing, obstructed, visibility concern, unknown. Review urgency: routine, prompt review, urgent review. Damaged, missing, obstructed and visibility concerns cannot remain routine in the initial policy.

## Security and governance
- Requires an authenticated AXIS principal and road.signs.assess permission.
- Enforces tenant and actor context consistency.
- Requires source references for location, observation and reporter.
- Requires timezone-aware timestamps and bounded coordinates/confidence.
- Records an input SHA-256 digest and requires human confirmation.
- Uses no third-party datasets or imagery.

## Explicit exclusions
No automatic sign recognition, legal interpretation, statutory compliance certification, road-safety certification, traffic-control changes, penalties, enforcement or instructions to road users. Reporter claims and confidence are not independently verified. Jurisdictional rules and urgency policy require road-authority approval.

## Validation
Run python -m unittest discover -s services/road_signs/tests -v. CI uses repository-owned code and synthetic fixtures only. No live road authority, geospatial service, field device or production deployment is connected.
