# AXIS Battery Skills — Cloud Architecture Decision Record

**Date:** 2026-12-25  
**Status:** Selected architecture; implementation pending AWS account access, budget approval and provider provisioning  
**Scope:** AXIS Battery & Energy Skills API, dashboard, identity, tenant data and evidence storage

## Decision

Adopt Amazon Web Services (AWS) as the primary cloud platform. Use the AWS London Region (`eu-west-2`) as the initial primary region because Axis Ledger Lab Ltd is UK-registered and a UK region provides a straightforward starting point for UK data-residency planning. Confirm customer geography, contractual requirements and applicable data-transfer obligations before onboarding customers. AWS regions are isolated; cross-region replication is not automatic.

## Selected services

| Capability | Selected service | Intended use |
|---|---|---|
| Application runtime | Amazon ECS on AWS Fargate | Run the containerised Battery API and dashboard without managing servers |
| Container registry | Amazon ECR | Store signed/versioned application images |
| HTTPS ingress | Application Load Balancer + AWS Certificate Manager | TLS termination and controlled API ingress |
| Web application firewall | AWS WAF | Managed edge filtering and rate-based protections |
| User authentication | Amazon Cognito User Pools (OIDC) | Issue and validate user identity tokens; application still checks account, tenant membership and permissions |
| Database | Amazon RDS for PostgreSQL | Durable tenant data, audit records and Skill execution metadata; production Multi-AZ |
| Signing and encryption keys | AWS KMS customer-managed keys | HMAC signing key integration where supported by the application adapter, plus encryption key management |
| Evidence files | Amazon S3 with Block Public Access and SSE-KMS | Private evidence object storage; tenant-scoped authorisation remains enforced by the API |
| Secrets | AWS Secrets Manager | Store database credentials and provider secrets; never store them in GitHub or chat |
| Logs and monitoring | Amazon CloudWatch | Structured redacted logs, metrics, alarms and operational dashboards |
| Infrastructure definition | AWS CDK or Terraform (version-controlled) | Repeatable, reviewable infrastructure deployment |

The API must continue to enforce tenant membership, operation permissions, signed tenant context, append-only audit and evidence authorisation. Cognito authentication alone is not tenant authorisation. KMS integration must be implemented and tested against the existing signer interface; do not assume a generic KMS key is automatically compatible with the current HMAC adapter.

## Environment layout

1. Separate AWS accounts for production and non-production where feasible, under an AWS Organization.
2. Separate staging and production databases, buckets, keys, secrets, ECS services and Cognito user pools.
3. Private subnets for ECS tasks and RDS; only the load balancer is internet-facing.
4. RDS production Multi-AZ, encrypted storage, automated backups and restore rehearsal.
5. S3 Block Public Access, versioning where appropriate, lifecycle/retention policies and SSE-KMS.
6. Least-privilege IAM task roles; no long-lived AWS access keys in application configuration.
7. GitHub Actions deployment through GitHub OIDC federation to AWS IAM roles; no static AWS keys in GitHub secrets.
8. Image and dependency scanning, signed build provenance, protected release approvals and rollback.

## Deployment sequence

### Phase 0 — account and cost controls
- Confirm an AWS account owned by Axis Ledger Lab Ltd and enable `eu-west-2`.
- Configure MFA for root, remove root access keys, establish billing alerts/budgets and least-privilege administrator roles.
- Confirm the monthly spend ceiling and payment method before provisioning billable resources.

### Phase 1 — non-production foundation
- Provision staging VPC, private subnets, ECS/Fargate service, ECR, Cognito, RDS PostgreSQL, KMS, S3, Secrets Manager, CloudWatch and HTTPS ingress.
- Implement the trusted host-composition module and provider adapters.
- Apply database migrations in the documented order; verify RLS using a non-owner, non-superuser, non-BYPASSRLS runtime role.
- Verify OIDC/JWKS, active tenant membership, permission checks, signed tenant context, audit writes, evidence access and all 16 Skill execution paths.
- Run integration, tenant-isolation, security, load, backup/restore and rollback tests.

### Phase 2 — production release
- Rebuild the same infrastructure from reviewed IaC into the production account.
- Use production KMS keys, production Cognito pool, durable Multi-AZ RDS, private S3 evidence bucket, alarms and incident response.
- Deploy only an immutable, reviewed image from a protected release commit.
- Obtain independent security review, battery-domain validation, rights clearance and formal release sign-off before enabling customers or commercial sales.

## Cost and approval controls

- Do not create or upgrade billable resources until the AWS account owner approves a monthly budget.
- Start with a small staging footprint and budgets/alerts; production availability settings (including Multi-AZ database and multiple tasks) will cost more and must be estimated in the AWS Pricing Calculator for the expected workload and region.
- Cognito has usage-based pricing and a documented free tier subject to its tier and usage rules. KMS customer-managed keys, Secrets Manager secrets/API calls, RDS compute/storage/backups, ECS/Fargate, load balancing, NAT/data transfer, S3 and CloudWatch can incur charges.
- No fixed monthly cost is asserted here because traffic, storage, retention, task sizing, database sizing and availability targets have not yet been agreed.

## Why not keep the current Render setup as production?

The inspected Render service still uses a placeholder WSGI start target and has no service-level environment variables. Its associated free PostgreSQL database is temporary and expires on 2027-01-23. The service's live health response is not evidence that the authenticated Skills API is deployed. Do not promote that service/database to production.

## Open prerequisites and honest release boundary

This decision selects the target architecture; it does not mean AWS resources have been created or the application has been deployed. Provisioning requires access to the organisation's AWS account, billing authority and an approved spend limit. The code still needs a real OIDC/JWKS transport, tenant/account/permission resolver, KMS-backed signer adapter, production host factory, database migration/role setup and S3 evidence adapter. Rights clearance for all 16 Skills and independent security and battery-domain reviews remain release gates.

**Current release status remains: NOT APPROVED FOR PRODUCTION OR PUBLIC COMMERCIAL RELEASE.**
