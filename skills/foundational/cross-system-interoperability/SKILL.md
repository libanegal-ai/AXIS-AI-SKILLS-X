---
name: "AXIS Cross-System Interoperability"
description: "Validates caller-supplied system interface metadata and deterministically maps structured payload fields between declared contracts."
---

# FND-009 — Cross-System Interoperability

**Skill ID:** `axis.foundational.cross-system-interoperability`  
**Version:** `0.1.0`  
**Lifecycle:** draft; not approved for production or commercial distribution.

## Purpose
Provide a deterministic, offline reference Skill for checking declared source/target contract compatibility and mapping a supplied JSON-like record using explicit field mappings. It reports missing required fields, type mismatches, unsupported contract versions and mapping omissions.

## Supported behaviour
- Exact allow-list version compatibility checks.
- Explicit one-to-one top-level field mapping.
- Required source/target field checks.
- Conservative primitive type checks.
- Preservation of unmapped source fields in a separate source snapshot.
- Structured findings and source/target contract metadata.

## Safety and trust boundaries
- Mapping is not proof that two systems are semantically equivalent.
- A compatible declared version does not prove a live endpoint or protocol works.
- No network calls, credentials, endpoint discovery, authentication, writes, retries or message delivery.
- No automatic coercion of values, silent field dropping, or inferred mappings.
- Host systems must authenticate counterparties, authorise data exchange, enforce tenant isolation, validate payloads and manage transport security.

## Non-goals
This Skill is not an API gateway, protocol implementation, live connector, message broker, schema registry or production integration service.
