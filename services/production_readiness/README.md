# AXIS Production Release Gates

The release gate evaluator requires independently verifiable evidence bound to one exact 40-character Git commit. It fails closed if any of eleven release gates is missing or unverifiable: immutable image, OIDC, KMS/HSM, DB/RLS, exact-commit CI, staging acceptance, payment provider approval, backup/restore/DR, monitoring/alerting, independent security review, and domain safety/privacy review.

The verifier callback is a trust boundary that must validate evidence signatures and issuer authority; the unit tests use a fake verifier and are not evidence that any gate is passed. No release can be approved from repository presence or self-asserted booleans alone.
