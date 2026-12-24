# AXIS Interactive Prototype Guide v0.1.0

**Project:** AXIS Universal Mobility Intelligence Infrastructure  
**Prototype:** 0.1.0  
**Status:** Interactive front-end prototype; synthetic data only  
**Entry point:** `apps/axis-universal-mobility-prototype/index.html`

## 1. Purpose

This prototype makes the AXIS product concept explorable as one coherent workspace. It brings the principal user journeys into a single interface: mobility domain discovery, asset identity, Skill catalogue, evidence metadata, governed execution simulation, trust and governance, marketplace preview, finance concepts and developer API contracts.

It is a product prototype, not a deployed AXIS service or production system.

## 2. Open the prototype

Open `apps/axis-universal-mobility-prototype/index.html` directly in a modern browser. No build step, package installation, server, API credentials or internet connection is required.

All prototype state is held in browser memory for the current page session. Reloading the page restores the sample data. No data is sent to a server or saved in browser storage.

## 3. Demonstration journeys

1. **Overview:** inspect platform capabilities, domain coverage and prototype boundaries.
2. **Mobility domains:** explore the seven domains and their high-level scope.
3. **Asset registry:** search/filter synthetic assets and add a provisional sample asset.
4. **Skills catalogue:** search/filter example Skills and inspect one in the execution studio.
5. **Evidence vault:** inspect synthetic evidence metadata and add a sample metadata record.
6. **Execution studio:** select an asset and Skill, edit a JSON input and simulate the policy/execution/evidence lifecycle.
7. **Trust & governance:** inspect identity, GCTI, execution, evidence, privacy and safety controls.
8. **Marketplace preview:** explore listing, licensing, publisher and trust concepts.
9. **Finance operations:** inspect illustrative GMV/platform share/publisher payable concepts.
10. **Developer hub:** inspect conceptual API resources and a sample execution request.

## 4. Architecture alignment

The prototype reflects the current AXIS strategic positioning:

- Seven mobility domains: Road & Automotive, Aviation, Maritime, Railway, Heavy Equipment, Public Transport and Micromobility.
- Battery & Energy is a cross-domain vertical, not an eighth mobility domain.
- Common identity, registry, standards, GCTI, execution, orchestration, evidence, integration, marketplace and developer concepts.
- Human review, purpose limitation, tenant separation and evidence provenance are shown as platform requirements.

The prototype catalogue is deliberately a representative subset. It does not claim that every planned Skill, AI Engine, Agent, Product Surface, integration or architecture layer is implemented.

## 5. Safety and security boundaries

- The sample tenant and actor are fictional.
- Assets, evidence, activity, prices and ledger values are synthetic.
- The execution studio performs deterministic browser-side simulation only; it does not call an AI model or AXIS runtime.
- No live vehicle, battery, aircraft, vessel, railway, industrial equipment, camera, BMS, SCADA, GIS, CMMS or payment provider is contacted.
- No file is uploaded; evidence entries are metadata examples only.
- No transaction, payout, licence purchase or external action is possible.
- The interface does not make safety verdicts, statutory decisions, certification claims or release-to-service approvals.
- Human review remains mandatory for safety-sensitive and regulated decisions.
- All third-party materials remain subject to licence/permission review; rights-restricted Skills must not be adapted or commercially used without documented permission.

## 6. Automated verification

The workflow `.github/workflows/axis-prototype-conformance.yml` runs:

- Navigation-to-page target consistency.
- Duplicate HTML ID detection.
- External script/frame/form submission checks.
- No-network and no-browser-persistence checks.
- Required safety-boundary text checks.
- Inline JavaScript syntax validation using Node.js.

Passing these checks verifies static prototype conformance only. It does not establish accessibility certification, penetration-test results, production security, backend integration or business readiness.

## 7. Next engineering stage after prototype

The next step is to connect the interface to the independently tested services through a deployed host:

1. Implement the production web application shell and design system.
2. Connect OIDC authentication, tenant membership and server-derived actor context.
3. Connect registry, asset, evidence and orchestration APIs through versioned contracts.
4. Integrate the actual Skills runtime and signed receipt issuer.
5. Connect durable storage and object storage with retention and access policies.
6. Implement live domain adapters only after system-owner authorisation and connector security review.
7. Integrate marketplace ledger, payments, refunds and payouts with provider reconciliation.
8. Run end-to-end, security, privacy, performance, accessibility and domain acceptance tests.
9. Obtain independent review and explicit production release approval.

No step above is implied to be complete by this prototype.

## 8. Acceptance statement

The prototype is considered demonstrable when its navigation works, sample assets and evidence can be explored, filters function, synthetic asset/evidence records can be added, and the governed execution simulation produces a visible provisional result. Automated conformance is tracked by GitHub Actions for the exact commit.
