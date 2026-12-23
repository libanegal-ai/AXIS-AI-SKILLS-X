# AXIS Global Mobility Enterprise SaaS, Subscription & Customer Account Management Architecture
## Technical Engineering Specification — AXIS-SAAS-001 v1.0

**Status:** Proposed Engineering Baseline — Subject to Architecture Review, Implementation, Testing, Security and Legal Validation  
**Owner:** Axis Ledger Lab Ltd  
**Repository:** AXIS-AI-SKILLS-X  
**Path:** `docs/commercial/AXIS-SAAS-001-v1.0.md`  
**Date:** 23 December 2026

---

## 1. Purpose and scope

This specification defines the proposed customer-facing SaaS control plane for AXIS: customer organisations, tenants, workspaces, users, invitations, roles, subscription entitlements, plan changes, account lifecycle, enterprise administration and the relationship between subscription records and the financial billing infrastructure.

It complements, and does not replace, the existing API Platform, identity registry, data-governance policy, API security architecture and Revenue Infrastructure specification. Its distinctive responsibility is the customer/account commercial lifecycle and the authoritative relationship between a customer, tenant, subscription, entitlement and billing account.

The architecture is intended to support individual users, small organisations, multi-site operators, enterprise groups, OEMs, fleets, workshops, testing providers, infrastructure operators, marketplace participants and integration partners across the seven AXIS mobility domains:
- Road and electric mobility
- Aviation
- Maritime
- Railway
- Heavy equipment
- Public transport
- Micromobility

These are product scope domains, not a claim that every domain-specific workflow or integration is already implemented.

## 2. Design principles

1. Tenant isolation is a mandatory security boundary, not a plan feature.
2. A subscription grants commercial entitlements; it does not grant unrestricted data access.
3. Authentication, authorisation, billing status and operational safety status are separate decisions.
4. A customer may have multiple tenants, legal entities, sites and workspaces under governed relationships.
5. A tenant may have one or more subscriptions only where product rules explicitly allow it.
6. Account, subscription and invoice state changes are auditable and attributable.
7. Downgrade, cancellation, delinquency and suspension must not silently destroy customer data.
8. High-risk account and billing changes require step-up authentication and, where configured, dual control.
9. No subscription tier may bypass safety, evidence, privacy, security or human-approval controls.
10. AXIS must not imply that a customer, supplier, technician, lab, vehicle or battery is certified merely because it has an account or paid subscription.
11. Customer data and third-party assets may be processed only where documented rights and permissions support the intended purpose, including commercial use.
12. Pricing, tax, consumer rights, retention and contract terms require jurisdiction-specific legal review before launch.

## 3. Terminology and core entities

| Entity | Meaning | Key rule |
|---|---|---|
| Customer | Commercial relationship holder | May be a person or legal organisation |
| Customer Group | Parent or linked commercial group | Does not automatically share data |
| Legal Entity | Contracting or invoiced entity | Verified separately where required |
| Tenant | Security and data-isolation boundary | Tenant ID is mandatory in scoped operations |
| Workspace | Operational grouping inside a tenant | Not a separate security boundary unless explicitly configured |
| Site | Physical or operational location | May have scoped users and assets |
| User | Human identity | May belong to multiple tenants |
| Membership | User-to-tenant relationship | Holds tenant-specific role and status |
| Subscription | Commercial agreement for a product/plan | Has lifecycle and billing relationship |
| Entitlement | Permission to consume a commercial capability | Does not replace authorisation |
| Billing Account | Party and configuration responsible for payment | May differ from daily tenant administrator |
| Payment Instrument Reference | Tokenised reference to a payment provider | AXIS must not store raw card data |
| Invoice | Commercial receivable document | Governed by finance and tax rules |
| Usage Record | Metered consumption event | Immutable source record with deduplication |
| Contract | Accepted commercial terms | Versioned, timestamped and attributable |

## 4. Logical architecture

The SaaS control plane contains the following logical services. These are design boundaries; deployment topology is to be decided through architecture review.

1. Customer Registry Service
2. Organisation and Legal Entity Service
3. Tenant Provisioning Service
4. Workspace and Site Service
5. User Membership and Invitation Service
6. Enterprise Role and Delegation Service
7. Subscription Catalogue Service
8. Subscription Lifecycle Service
9. Entitlement Evaluation Service
10. Billing Account Association Service
11. Contract and Acceptance Evidence Service
12. Account Risk and Abuse Controls
13. Customer Administration Portal
14. Audit and Notification Service
15. Integration adapters to Identity, Revenue, API Gateway, Marketplace and Support systems

No service may bypass central identity, tenant policy, entitlement evaluation, audit or data-governance enforcement.

## 5. Customer and organisation model

### 5.1 Customer types

The product catalogue may support:
- Individual / professional
- Small business
- Multi-site business
- Enterprise group
- OEM or manufacturer
- Fleet operator
- Workshop or service network
- Testing or inspection provider
- Marketplace provider
- API / technology partner
- Public-sector or infrastructure organisation

Customer type is a commercial classification. It is not a trust score, accreditation, regulatory status or proof of competence.

### 5.2 Organisation hierarchy

A customer group may contain multiple legal entities. A legal entity may contract for one or more tenants. Tenants may contain workspaces and sites. The hierarchy must be explicit and effective-dated.

Parent-child relationships do not automatically grant cross-tenant access. Consolidated billing, group reporting and delegated administration must each be separately enabled, scoped and audited.

### 5.3 Legal entity verification

Where required by risk, contract, payment provider or jurisdiction, collect only necessary organisation details and verify through permitted sources. Store:
- Verification status and method
- Source and evidence reference
- Reviewer or automated process identity
- Verification timestamp and expiry/review date
- Limitations, unresolved discrepancies and decision rationale

Do not represent an unverified self-declaration as independently verified. Do not collect identity documents without a defined purpose, lawful basis, retention period and secure handling design.

## 6. Tenant provisioning and isolation

Tenant creation must be idempotent and orchestrated as a controlled workflow:
1. Validate customer identity and eligibility.
2. Confirm organisation/legal entity details where needed.
3. Create customer and tenant records with immutable identifiers.
4. Establish initial owner membership using verified identity.
5. Create default workspace and configuration.
6. Associate the intended subscription or trial entitlement.
7. Apply baseline security, data residency and retention configuration.
8. Emit provisioning events and audit evidence.
9. Run isolation and policy checks before marking provisioning complete.

A partial failure must enter a recoverable state. Provisioning must not create duplicate tenants on retry. Compensating actions must be defined; destructive rollback is prohibited where customer data or legally relevant evidence has already been created.

### 6.1 Tenant isolation controls

- Tenant context must be derived from a validated identity-to-membership relationship, not trusted from a client-supplied header alone.
- Every tenant-owned record must have an explicit tenant scope or a documented alternative isolation model.
- Queries, caches, search indexes, object storage paths, event messages, exports and background jobs must preserve tenant scope.
- Cross-tenant operations require explicit service identity, purpose, policy and audit record.
- Support access is time-limited, least-privilege, approved and visible to the customer where legally and operationally appropriate.
- Automated tests must include horizontal privilege escalation, identifier substitution and cache-key collision scenarios.
- Tenant isolation must not be weakened by a paid plan, administrator role or support convenience.

## 7. User, membership and invitation lifecycle

A global user identity may be associated with multiple tenants through distinct membership records. Tenant roles and permissions are not global attributes.

Membership states:
- INVITED
- ACTIVE
- SUSPENDED
- PENDING_REVIEW
- REMOVED
- EXPIRED

Invitation tokens must be single-use, short-lived, securely random, stored as hashes where feasible, bound to the intended email or identity, and invalidated on acceptance, expiry, revocation or relevant security event.

Invitation acceptance requires authentication and confirmation of the target tenant and role. An inviter cannot grant privileges beyond their delegation scope. High-privilege invitations may require a second approver.

Removing a membership revokes tenant sessions or tenant-scoped grants according to the identity architecture. It must not delete the person's global identity or other legitimate memberships.

## 8. Roles, permissions and enterprise delegation

Baseline tenant roles may include:
- Tenant Owner
- Organisation Administrator
- Security Administrator
- Billing Administrator
- Workspace Administrator
- Site Manager
- Operations Manager
- Analyst
- Technician / Operator
- Read-only Auditor
- API Application Administrator
- Support Contact

Roles are starting templates, not fixed universal permissions. Fine-grained permissions must use RBAC with contextual ABAC checks where appropriate.

Examples of separately controlled permissions:
- Manage tenant settings
- Invite and remove users
- Assign roles
- View or export data
- Configure integrations
- Manage API credentials
- View invoices
- Change payment method
- Change plan
- Cancel subscription
- Approve refunds or credits
- Access audit records
- Request data export or deletion

Billing authority must not automatically confer operational data access. Operational authority must not automatically permit payment instrument or contract changes.

## 9. Subscription catalogue and plan design

The catalogue may contain:
- Individual
- Professional
- Team
- Business
- Enterprise
- OEM / Partner
- API consumption
- Marketplace provider
- Domain-specific add-ons
- Usage-based products

Names and packaging are commercial proposals. Prices, included quantities, taxes, regional availability and service levels must be configured and approved before publication.

Each plan definition should include:
- Stable plan and version identifiers
- Product family and eligible customer types
- Billing interval and currency rules
- Included seats, workspaces, sites or assets where applicable
- Included usage allowance and metering dimensions
- Feature entitlements and limits
- Support tier and any proposed SLA
- Trial eligibility and conversion rules
- Upgrade/downgrade policy
- Cancellation and renewal rules
- Applicable contract and policy versions
- Effective dates and retirement status

Plan changes must be versioned. Existing subscriptions must retain the applicable historical terms unless a lawful, contractually valid migration is approved and communicated.

## 10. Entitlement model

Entitlements express commercial availability, not unrestricted authority. Each entitlement must define:
- Entitlement key and version
- Scope: user, workspace, tenant, legal entity or customer group
- Quantity or boolean allowance
- Start and end time
- Source subscription or approved grant
- Applicable restrictions
- Evaluation and audit requirements

Entitlement evaluation must be combined with identity, membership, role, resource ownership, purpose, consent, safety and data policy. An entitlement such as `battery.analytics.enabled` does not establish that the underlying battery data is accurate or that an AI result is safe to act upon.

Temporary grants, promotional credits, trials and partner concessions must have explicit owner, scope, reason, expiry and revocation rules.

## 11. Subscription lifecycle

Canonical states:
- DRAFT
- PENDING_ACCEPTANCE
- TRIAL
- ACTIVE
- PAST_DUE
- GRACE_PERIOD
- SUSPENDED
- CANCEL_AT_PERIOD_END
- CANCELED
- EXPIRED
- TERMINATED

State transitions must be explicit and validated. A subscription cannot become ACTIVE solely because a browser redirect indicates success; authoritative payment-provider confirmation and internal reconciliation are required where payment is due.

### 11.1 Trial

Trials require:
- Eligibility and abuse checks
- Start/end timestamps and timezone-safe calculations
- Clearly disclosed trial terms
- Defined included usage and overage behaviour
- Conversion consent and payment requirements where applicable
- Reminder and expiry notifications
- A documented post-trial data-access policy

A trial must not be used to imply a production service level that has not been established.

### 11.2 Upgrade and downgrade

Upgrade handling must specify effective time, proration, additional usage, entitlement activation and payment confirmation. Downgrades must identify features and quotas that will be reduced and provide a safe transition for stored data and active workflows.

Downgrade must not silently delete customer records. If a plan limit is exceeded, apply a disclosed restriction such as read-only access, blocked new creation or an export window, subject to legal and safety requirements.

### 11.3 Cancellation and termination

Cancellation must record actor, timestamp, reason category, effective date, notice and contract version. Cancellation at period end and immediate termination are distinct operations.

Termination for abuse, fraud, legal requirement or security incident must have a documented decision process, appeal/review route where appropriate, evidence preservation rules and controlled data handling.

## 12. Billing account relationship

A tenant may be linked to a billing account owned by an individual or legal entity. The billing account is not itself a tenant and does not provide operational access.

Support:
- One billing account paying for multiple approved subscriptions
- Separate billing accounts for different legal entities
- Consolidated invoicing where contractually and legally permitted
- Cost-centre and purchase-order references
- Tax identifiers and invoice address
- Billing contacts and notification preferences
- Payment provider customer/token references

Changing billing ownership requires authority checks, confirmation, audit and, where necessary, contract novation or new acceptance. Never transfer a subscription to another legal entity based only on an email request.

## 13. Usage limits and metering relationship

Usage metering is authoritative in the Revenue Infrastructure domain. This SaaS layer defines customer-facing quota allocation and visibility.

Potential dimensions:
- Active seats
- Workspaces and sites
- Managed assets
- API requests
- AI inference units or compute consumption
- Skill executions
- Agent runs
- Evidence storage
- Event delivery
- Data exchange volume
- Marketplace transactions

Every dimension requires a documented unit, counting event, aggregation window, rounding rule, exclusions, duplicate handling and dispute procedure. Do not bill for failed or retried operations unless the published commercial rule explicitly and fairly defines them.

Quota enforcement must be predictable, observable and fail safely. Safety-critical alerts and legally required evidence access must not be silently blocked because a commercial quota is exhausted; define an approved exception path with abuse protection and audit.

## 14. Account security and recovery

- Require MFA for privileged roles and sensitive actions.
- Apply step-up authentication for ownership transfer, payment changes, role escalation, API secret rotation, export and deletion requests.
- Provide secure session management, device/session visibility and revocation.
- Protect recovery flows against enumeration, brute force, SIM/email takeover and social engineering.
- Notify relevant account owners about material security and billing changes.
- Use secure, rate-limited and audited recovery tokens.
- Never expose passwords, raw payment credentials, private keys or full authentication tokens in logs.

### 14.1 Global password reset policy

The approved product policy is account-wide global password recovery semantics: a successful global password reset changes the global credential and invalidates sessions across all tenants associated with that identity. Tenant-specific membership and authorisation records remain separate and are not automatically deleted or modified by the reset.

Implementation requirements:
- Re-authentication or an independently verified recovery factor appropriate to risk.
- Single-use, short-lived recovery token and anti-replay controls.
- Atomic credential update and session/token revocation.
- Revocation of refresh tokens and relevant persistent sessions across tenants.
- Security notification to the account owner.
- Audit event without recording the password, recovery secret or token.
- Tests proving that prior sessions cannot continue after successful reset.
- Clear separation between password recovery and account ownership transfer.

This policy approval is not a completed implementation, penetration test, independent security review or production-release approval.

## 15. Customer administration portal

Proposed portal capabilities:
- Customer and legal entity profile
- Tenant, workspace and site administration
- User invitations and role assignment
- Subscription and entitlement overview
- Usage and quota dashboard
- Billing account and invoice links
- Contract and policy acceptance history
- Integration and API application overview
- Security settings and active sessions
- Audit log and export requests
- Support cases and service notices

The portal must clearly identify the active tenant and customer context. Destructive or high-impact actions require confirmation and display their scope and consequences.

## 16. Contract, consent and policy acceptance

Store acceptance evidence with:
- Contract/document identifier and immutable version
- Customer and legal entity reference
- Accepting user identity and authority basis
- Timestamp and relevant locale
- Acceptance method and evidence metadata
- Applicable product, plan and jurisdiction
- Superseding or withdrawal relationship where relevant

A checkbox alone may not establish legal acceptance in every jurisdiction. Legal review must determine appropriate execution, consumer disclosures, electronic signature and record-retention requirements.

Consent for optional data uses must be separate from acceptance of core service terms where required. Do not bundle unrelated marketing, model-training or data-sharing permissions into a necessary service action.

## 17. Notifications and customer communications

Notification categories:
- Invitation and membership
- Security and recovery
- Subscription start, renewal and expiry
- Payment failure and invoice availability
- Quota thresholds and usage anomalies
- Plan changes and cancellation
- Contract or policy changes
- Service incidents and maintenance
- Data export, deletion and retention events

Use verified channels, preference management, delivery logs, retry limits and suppression controls. Critical security and contractual notices may have different handling from optional marketing messages. Record delivery attempts, not an unsupported claim that a person read or understood a message.

## 18. Data model and integrity constraints

Core records should include:
- customers
- customer_groups
- legal_entities
- customer_legal_entity_links
- tenants
- tenant_relationships
- workspaces
- sites
- users
- memberships
- invitations
- role_definitions
- role_assignments
- subscription_products
- plan_versions
- subscriptions
- subscription_items
- entitlements
- entitlement_grants
- billing_account_links
- contract_acceptances
- account_events
- audit_events
- notification_preferences

Use immutable UUIDs or equivalent stable identifiers. Enforce unique constraints for external references and idempotency keys. Use effective-dated records for membership, role, plan and entitlement changes. Store timestamps in UTC and retain original timezone context when needed for customer display or legal records.

Avoid duplicating financial ledgers, payment-provider transaction truth or API usage source records in this domain. Reference their authoritative IDs and reconcile through controlled integration events.

## 19. Event model and integration contracts

Proposed domain events:
- CustomerCreated
- LegalEntityVerificationChanged
- TenantProvisioningRequested
- TenantProvisioned
- TenantSuspended
- MembershipInvited
- MembershipActivated
- MembershipRevoked
- RoleAssignmentChanged
- SubscriptionCreated
- SubscriptionActivated
- SubscriptionChanged
- SubscriptionPastDue
- SubscriptionCanceled
- EntitlementGranted
- EntitlementRevoked
- BillingAccountLinked
- ContractAccepted
- GlobalCredentialReset
- CustomerDataExportRequested

Events require schema version, event ID, timestamp, producer identity, tenant/customer scope, correlation ID and causation ID. Consumers must be idempotent. Sensitive personal information and secrets must not be placed in event payloads. Events are not themselves proof that a downstream action completed.

## 20. API boundaries

Expose customer/account operations through the governed API gateway. Enforce authentication, tenant context, object-level authorisation, rate limits, schema validation, idempotency and audit.

Suggested resource families:
- `/customers`
- `/organisations`
- `/legal-entities`
- `/tenants`
- `/workspaces`
- `/sites`
- `/memberships`
- `/invitations`
- `/subscriptions`
- `/plans`
- `/entitlements`
- `/billing-accounts`
- `/contract-acceptances`
- `/account-events`

These are proposed resource names, not deployed endpoints. Public API contracts must be versioned and published only after security and compatibility review.

## 21. Privacy, retention and data rights

Define purpose, lawful basis, data minimisation, access, correction, export, retention and deletion rules for each category. Customer account data may include personal and commercially sensitive information.

Data residency and cross-border transfer requirements must be assessed per jurisdiction and contract. Backups, audit records, invoices, fraud evidence and legal holds may have different retention rules. Deletion workflows must distinguish active data, derived indexes, backups, financial records and evidence subject to a lawful retention obligation.

Do not use customer data to train or improve models unless the applicable permissions, contracts, transparency and governance explicitly allow it. Public availability of a dataset or document is not permission for commercial reuse.

## 22. Financial controls and reconciliation

The SaaS domain must not become a shadow ledger. Revenue Infrastructure remains authoritative for invoices, payment events, credits, refunds, tax calculations and financial subledger entries.

Required controls:
- Stable references between subscription, billing account, invoice and payment records.
- Reconciliation of subscription state against authoritative payment status.
- Separation of gross billings, recognised revenue, cash received, refunds, taxes and net receipts.
- Restricted permissions for credits, refunds and billing ownership changes.
- Immutable audit trail for manual adjustments.
- Exception queue for inconsistent or delayed events.
- No claim that a payment is settled until confirmed by the authoritative provider and reconciliation process.

## 23. Abuse, fraud and commercial risk

Risk signals may include suspicious trial cycling, account farming, payment disputes, invitation abuse, compromised credentials, automated quota evasion and unusual tenant creation patterns.

Risk scoring may inform review but must not be the sole basis for severe adverse decisions where human review is required. Provide reason codes, evidence retention, false-positive handling and appeal/review processes. Avoid discriminatory or opaque inferences.

## 24. Reliability, availability and recovery

Define service objectives only after workload modelling and operational capability review. Proposed controls include:
- Backups and tested restoration
- Database migration controls
- Queue retry and dead-letter handling
- Idempotent provisioning and subscription workflows
- Dependency timeouts and circuit breakers
- Regional recovery strategy
- Monitoring for tenant provisioning and entitlement latency
- Reconciliation jobs and alerting
- Documented incident response and customer communication

Do not publish an SLA until service architecture, staffing, monitoring, support coverage and recovery objectives are validated.

## 25. Observability and audit

Capture structured metrics, logs and traces for provisioning, membership changes, subscription transitions, entitlement evaluation, account recovery, billing linkage and integration events.

Audit records must include actor/service, action, target, tenant scope, timestamp, result, reason category and correlation reference. Redact secrets and unnecessary personal data. Restrict audit access and protect records against unauthorised modification.

## 26. Testing and validation strategy

Required test layers:
1. Unit tests for lifecycle state machines and entitlement rules.
2. Integration tests across Identity, Revenue, API Gateway and notification boundaries.
3. Database constraint and migration tests.
4. Tenant isolation and object-level authorisation tests.
5. Concurrency and idempotency tests for provisioning and subscription changes.
6. Security tests for recovery, MFA, session revocation and privilege escalation.
7. Contract tests for event and API schemas.
8. Accessibility and usability tests for customer administration.
9. Backup restoration and disaster-recovery exercises.
10. Legal, privacy, finance and operational acceptance before launch.

Test data must be synthetic or explicitly authorised. Do not copy production personal or commercially sensitive data into development environments without approved controls.

## 27. Acceptance criteria

The following are proposed release-gate criteria. Passing them requires executed evidence; this document alone does not demonstrate a pass.

1. Customer and tenant identifiers are stable and unique.
2. Tenant provisioning is idempotent under retry.
3. Partial provisioning failures enter a recoverable state.
4. A tenant cannot access another tenant's records by changing an identifier.
5. Parent customer relationships do not implicitly grant data access.
6. Membership roles are tenant-scoped.
7. Invitation tokens are single-use and expire.
8. Revoked membership access is promptly invalidated.
9. Privileged roles require MFA.
10. Sensitive changes require step-up authentication.
11. Billing permissions are separate from operational permissions.
12. Plan versions preserve historical commercial terms.
13. Entitlement evaluation checks identity and resource authorisation.
14. Expired grants are rejected.
15. Trial eligibility and conversion rules are enforced.
16. Subscription transitions reject invalid state changes.
17. Payment confirmation is based on authoritative provider events.
18. Duplicate payment events do not duplicate state transitions.
19. Downgrades do not silently delete customer data.
20. Cancellation records actor, reason and effective date.
21. Quota enforcement uses documented units and windows.
22. Safety-critical and legally required access has a governed exception path.
23. Billing account transfer requires verified authority.
24. Contract acceptance records immutable document version.
25. Optional data-use consent is separately recorded where required.
26. Global password reset invalidates sessions across all associated tenants.
27. Password and recovery secrets never appear in logs or audit records.
28. Customer exports are tenant-scoped and authorised.
29. Deletion respects legal holds and retention obligations.
30. Account events include schema version and correlation identifiers.
31. Event consumers are idempotent.
32. Customer notifications record delivery attempts and failure state.
33. Audit logs are access-controlled and tamper-resistant.
34. Financial reconciliation exceptions are visible to authorised operators.
35. Synthetic test data is used unless other data is explicitly authorised.
36. Accessibility tests cover critical account and billing workflows.
37. Backup restoration is demonstrated against approved recovery objectives.
38. Security review covers cross-tenant access and account recovery.
39. Legal and privacy reviews approve launch terms for target jurisdictions.
40. Production release is separately approved by accountable engineering, security, operations, finance and legal owners.

## 28. Delivery roadmap

### Phase A — Domain and policy foundation
Confirm customer, legal entity, tenant, membership and subscription boundaries. Approve state machines, role model, data ownership and commercial rules.

### Phase B — Core account control plane
Implement customer registry, tenant provisioning, membership, invitation, workspace and audit foundations. Complete database migrations and automated isolation tests.

### Phase C — Subscription and entitlement services
Implement plan catalogue, subscription lifecycle, entitlement evaluation and integration with the authoritative Revenue Infrastructure.

### Phase D — Enterprise administration
Deliver administration portal, delegated roles, multi-site support, contract acceptance, usage visibility and security notifications.

### Phase E — Assurance and controlled launch
Complete penetration testing, privacy/legal review, finance reconciliation, disaster recovery, support readiness, accessibility and operational sign-off. Roll out to a limited pilot before wider availability.

Dates and staffing are not committed in this architecture. Estimates require dependency mapping, resourcing and technical discovery.

## 29. Dependencies and ownership

| Dependency | Required contribution |
|---|---|
| Identity Registry | Global identity, authentication and session revocation |
| Tenant/Data Architecture | Isolation, ownership, retention and query boundaries |
| API Platform | Gateway, contracts, application registration and rate limits |
| Revenue Infrastructure | Plans, metering, invoicing, payments, refunds and reconciliation |
| Marketplace | Provider/customer commercial relationship and transaction references |
| Trust Registry | Separate participant identity and evidence attributes |
| Evidence Infrastructure | Contract and account-change evidence where appropriate |
| Security | Threat modelling, review, penetration testing and release gates |
| Legal/Privacy | Contract, tax, consumer, privacy and jurisdictional review |
| Operations/Support | Monitoring, incident handling, recovery and customer support |

Each dependency must have an accountable owner before implementation. An architecture reference is not proof that the dependency is available or integrated.

## 30. Risks and mitigations

- **Cross-tenant data leakage:** enforce tenant context, object-level checks, isolation testing and restricted support access.
- **Entitlement mistaken for authorisation:** combine commercial entitlement with identity, policy and resource checks.
- **Payment/subscription mismatch:** reconcile against authoritative payment events and use exception queues.
- **Unsafe downgrade:** preserve data and define transparent restrictions and export paths.
- **Account takeover:** MFA, step-up authentication, secure recovery, session revocation and alerts.
- **Duplicate provisioning:** idempotency keys, unique constraints and workflow recovery.
- **Unclear legal responsibility:** verify contracting entity, terms, tax and jurisdiction-specific requirements.
- **Over-retention or unlawful deletion:** define retention classes, legal holds and controlled deletion.
- **Commercial abuse:** risk monitoring, fair review and documented appeal routes.
- **Unproven operational claims:** publish only validated features, availability and service commitments.

## 31. Non-goals and assurance boundaries

This document does not:
- Claim that the SaaS control plane has been implemented or deployed.
- Certify tenant isolation, identity security or payment compliance.
- Establish legal, tax or privacy compliance in any jurisdiction.
- Promise a particular uptime, SLA, revenue outcome or customer adoption.
- Grant accreditation or professional competence to customers or providers.
- Replace OEM controls, statutory inspection, accredited testing or qualified human judgement.
- Authorise reuse of third-party datasets, software, standards text or other protected material without appropriate rights.

All implementation dependencies, third-party components, SDKs, datasets, standards and content must undergo licence and permission review for the intended use, including commercial use. Where permission is unclear, exclude the material until written permission is obtained.

## 32. Change control

Changes to tenant isolation, identity recovery semantics, subscription state transitions, entitlement evaluation, billing ownership or data retention are security- and commercially-significant changes. They require an Architecture Decision Record, impact analysis, migration plan, tests, security/privacy review and approval by designated owners.

The global password reset policy in Section 14.1 records the approved product semantics. Any change to that behaviour requires explicit policy approval and security review; this document does not authorise production release.

---

**End of specification.**
