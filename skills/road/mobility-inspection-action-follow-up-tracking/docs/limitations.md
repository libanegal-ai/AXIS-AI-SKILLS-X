# Limitations

- Administrative workflow structuring only; not a maintenance/work-order execution platform.
- Initial scope is road and electric mobility. Other mobility domains require separately defined and validated schemas.
- Does not authenticate actor identity, role, employment, delegated authority, or tenant membership.
- Does not decide whether a proposed action is technically correct, necessary, safe, proportionate, or legally required.
- Does not assess vehicle/equipment condition, hazard, severity, risk, roadworthiness, fitness for service, or return-to-service status.
- Does not authorise repairs, parts replacement, isolation, testing, dispatch, or operation.
- Does not authenticate, inspect, hash, verify, or judge evidence. Evidence references are opaque caller-supplied identifiers.
- Does not create or update external tickets, calendars, work orders, messages, or notifications.
- Does not persist data; caller is responsible for secure storage, access control, retention, audit, and deletion.
- A workflow state is not a safety state. Completion is recorded only as a human-confirmed workflow assertion, not independent proof that work was completed correctly.
- Test cases are proposed and have not been executed. No runtime, security, privacy, legal, regulatory, or production assurance is implied.
