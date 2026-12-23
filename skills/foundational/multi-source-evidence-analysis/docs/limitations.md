# FND-004 Limitations

- Evidence records are caller-supplied assertions; the Skill does not authenticate issuers, signatures, documents, sensors or systems.
- Exact equality is the only comparison rule in version 0.1.0. Different formatting or semantically equivalent values may be flagged as different.
- Matching values do not prove truth, source independence, accuracy, recency or corroboration quality.
- The Skill does not weight source credibility, resolve conflicts, calculate confidence scores or infer causation.
- Missing records are not evidence that a claim is false.
- Content digests are retained as supplied metadata; this Skill does not calculate or validate cryptographic hashes.
- No legal admissibility, certification, safety or regulatory conclusion is produced.
- Schema enforcement, identity, authorisation, tenant isolation, secure storage and retention are host responsibilities.
- Source code and test definitions do not prove test execution, deployment, security assurance or domain validation.
