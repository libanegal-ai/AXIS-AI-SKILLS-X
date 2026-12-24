# AXIS Google Cloud Run Deployment Guide v0.1.0

## Scope and status

This deployment package hosts the **interactive AXIS browser prototype only**. It does not deploy the complete AXIS backend, Skills runtime, PostgreSQL data plane, identity provider, marketplace, or live integrations. The prototype continues to use synthetic demonstration data.

Target Google Cloud project: `durable-footing-425802-v0`.

The Cloud Build pipeline deploys Cloud Run with unauthenticated access disabled. A user must authenticate through an authorised Google identity/IAM policy before opening the service. Do not enable public access until the owner explicitly approves a public demonstration and the content has been reviewed.

## Included files

- `apps/axis-universal-mobility-prototype/Dockerfile`: non-root Nginx container.
- `apps/axis-universal-mobility-prototype/nginx.conf`: port 8080, health endpoint and browser security headers.
- `cloudbuild.yaml`: build, push to Artifact Registry and deploy to Cloud Run.
- Cloud Build defaults to `europe-west2`; confirm the required data-residency and latency region before first deployment.

## One-time Google Cloud setup

Run these commands in Google Cloud Shell or an authenticated local `gcloud` terminal as a project administrator. They make project-level changes and may create billable resources.

```bash
gcloud auth login
gcloud config set project durable-footing-425802-v0
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com
gcloud artifacts repositories create axis \
  --repository-format=docker \
  --location=europe-west2 \
  --description="AXIS container images"
```

If the repository already exists, do not create it again. Confirm that billing is enabled and that the deploying identity has the required Cloud Run, Cloud Build, Artifact Registry and service-account permissions. Grant only the minimum required roles; do not grant Owner or Editor merely to make deployment work.

## Deploy

From the repository root, with the intended project selected:

```bash
gcloud builds submit --config cloudbuild.yaml .
```

The pipeline creates or updates Cloud Run service `axis-universal-mobility-prototype` in `europe-west2`, with unauthenticated access disabled, 256 MiB memory, one vCPU, concurrency 40, a maximum of three instances and a 30-second request timeout.

## Verify

```bash
gcloud run services describe axis-universal-mobility-prototype \
  --region=europe-west2 \
  --format="value(status.url,status.conditions)"
```

Check service health using an authenticated request to `/healthz`. Review Cloud Build logs and Cloud Run revision logs. A successful image build alone does not prove the service is reachable by intended users.

## Security and production boundaries

- The prototype has no production login, tenant-backed data, database or real Skill execution.
- Cloud Run IAM protects service access; it is not a substitute for AXIS application-level OIDC, tenant membership, RBAC/ABAC and GCTI.
- No secrets are required by this static prototype. Do not add service-account JSON keys or secrets to Git.
- Cloud SQL is intentionally not attached to this static prototype. The production backend must be separately containerised and reviewed before database provisioning, migrations or connectivity are enabled.
- Public access is disabled by default. Do not use `--allow-unauthenticated` without explicit owner approval and a public-release review.
- Confirm region, budget alerts, quotas, retention, IAM, vulnerability scanning and operational ownership before production use.

## Next engineering gate

Deploy and verify this prototype first. Then build and deploy the backend as a separate Cloud Run service, integrate a real OIDC provider and managed secrets/KMS, provision Cloud SQL with private connectivity and tenant-safe migrations, and run live end-to-end/security tests. None of those backend production gates are claimed complete by this prototype deployment package.
