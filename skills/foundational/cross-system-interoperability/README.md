# FND-009 — Cross-System Interoperability

Offline, deterministic reference implementation for explicit contract checks and field mapping.

## Run tests
With Python 3.10+ from this directory:

```bash
python -m unittest discover -s tests -p 'test_*.py' -v
```

No third-party dependencies or network access are required.

## Mapping model
The caller supplies source and target contract IDs, versions, declared fields, an explicit field map and one record. The Skill validates version allow-lists, required fields and primitive types. It does not infer semantic equivalence or communicate with either system.

## Production boundary
Live adapters, authentication, authorisation, tenant isolation, encryption, rate limits, idempotency, retries, monitoring and contract governance must be implemented and reviewed by the host platform. Draft only; commercial use is not authorised.
