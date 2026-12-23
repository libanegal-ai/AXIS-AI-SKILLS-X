# FND-002 Limitations

## Identity versus authenticity
This Skill structures identity claims. It does not prove that an identifier belongs to the asset, that an issuer is genuine, or that the supplied evidence is authentic.

## Identifier namespaces
The Skill treats the namespace as part of the identifier key. It does not implement authoritative syntax validation for VIN, registration marks, IMO, MMSI, aircraft registration, railway vehicle numbers, fleet IDs, serial numbers or other domain identifiers. Domain-specific validation must be separately specified, licensed where necessary and tested.

## Matching and merging
Exact namespace/value collisions are flagged for review. No fuzzy matching, probabilistic entity resolution, automatic record merge or asset ID minting is performed. A collision may be legitimate, erroneous, duplicated or malicious; the Skill cannot decide which.

## Verification
The caller-supplied `declared_verification` field is preserved as a source assertion. The Skill's overall status remains `not_independently_verified`, including when a source claims external verification.

## Legal and operational decisions
No ownership, title, registration, finance eligibility, insurance entitlement, safety, airworthiness, seaworthiness, railworthiness or regulatory conclusion is produced.

## Security and privacy
Identifiers can be personal, commercially sensitive or linkable. The host must enforce least privilege, tenant isolation, encryption, access logging, retention and deletion policies. This package does not implement those controls.

## Evidence status
Code and test definitions do not prove deployment or executed tests. No independent security review, legal review, registry integration or domain validation is claimed.
