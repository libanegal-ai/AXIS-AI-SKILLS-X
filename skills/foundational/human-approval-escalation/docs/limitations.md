# FND-008 Limitations

- The Skill processes decision assertions supplied in the input; it does not authenticate the person or verify their role.
- Exact role-string comparison is a simple reference rule, not a policy engine, identity provider or permission service.
- The requester/approver separation rule is enforced within the supplied record only.
- Returned events are in-memory output. Durable append-only, tamper-evident audit storage is not implemented.
- Notifications, delegation, multi-party quorum, expiry, revocation, reminders and workflow orchestration are not implemented.
- No cryptographic signature, non-repudiation, legal authority or regulatory compliance is established.
- Host systems must independently authenticate actors, authorise actions, enforce tenant isolation and protect audit storage.
- A status of approved means only that the supplied decision passed this Skill's deterministic checks; it is not independent proof that the approval is valid.
