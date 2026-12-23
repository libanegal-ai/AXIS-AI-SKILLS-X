# FND-005 Limitations

- Event records, source references, timestamps and assertion statuses are caller-supplied and not independently authenticated.
- Chronological order does not establish causation, physical action order, responsibility or intent.
- A recorded-before-occurrence timestamp may reflect clock skew, timezone mistakes, delayed synchronisation or data error; this Skill cannot determine which.
- Events without occurrence timestamps cannot be placed in the chronological timeline and are returned separately.
- Related-event references are structural links only; they do not establish that events are causally connected.
- No semantic event ontology, domain-specific rules, risk scoring or incident reconstruction is implemented.
- No navigation, dispatch, maintenance release, regulatory, liability or safety decision is produced.
- Host systems remain responsible for schema validation, authentication, authorisation, tenant isolation, storage and retention.
- Source code and test definitions do not prove execution, deployment, security assurance or domain validation.
