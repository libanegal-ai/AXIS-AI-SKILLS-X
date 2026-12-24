# AXIS Universal Mobility Protocol — Envelope Validator v0.1

This package implements the first machine-validated part of AXIS-PROTOCOL-001: a transport-independent, tenant-bound JSON message envelope.

## Implemented
- Strict required/optional top-level field validation.
- UUID validation for message, tenant and correlation identifiers.
- Seven mobility domain enum.
- Schema/profile semantic-version validation.
- Timezone-aware ISO-8601 event and creation timestamps.
- Data classification and JSON content-type allowlists.
- Canonical finite-JSON encoding, 1 MiB payload bound and SHA-256 payload integrity check.
- Unknown-field rejection and optional causation/sequence references.

## Explicit non-claims
This is not a network protocol, message broker, vendor adapter, standards certification or proof of interoperability. It does not authenticate the producer, authorise the consumer, verify a digital signature, enforce a live purpose agreement or connect to operational technology. Those controls must be enforced by the authenticated host and a reviewed protocol profile. The JSON Schema URI is a repository placeholder, not a public schema hosting claim.

Run:
```sh
python -m unittest discover -s services/universal-mobility-protocol/tests -p 'test_*.py' -v
```


## v0.2 implemented contracts
Capability negotiation, authorised profile intersection, approval-bound invocation creation, idempotent accepted jobs, asynchronous state transitions, cancellation approval and atomic state/event persistence contracts are implemented in `src/protocol.py`. These remain host-adapter contracts and are not a live network or broker implementation.
