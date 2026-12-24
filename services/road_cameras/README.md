# AXIS Roadside Camera Operations

Version 0.1.0. Initial metadata-only implementation; CI validation required before acceptance.

## Scope
Camera asset identity, operator/jurisdiction references, declared lawful-authority and privacy-review references, purpose limitation, bounded retention configuration, equipment health and feed availability metadata, and maintenance/connectivity review flags.

## Privacy and security boundaries
- Requires authenticated AXIS principal and road.cameras.asset.assess permission.
- Enforces tenant and actor context consistency.
- Accepts only a fixed purpose catalogue.
- Requires caller-supplied authority and privacy-review references; does not independently verify legal authority.
- Retention configuration is bounded to 1–90 days; host platform must enforce actual retention and deletion.
- No raw video or image content is ingested.
- Biometric processing, facial recognition, persistent person tracking, profiling and automated enforcement are explicitly excluded.
- Human review remains required.

## Not implemented
No camera network connector, live video stream, object/person detection, geolocation tracking, evidence clip storage, access-control administration, deletion scheduler, or production deployment. Feed and health states are caller-supplied metadata, not independently probed.

## Validation
Run `PYTHONPATH=services/secure-runtime/src:services/identity/src:services/road_cameras/src python -m unittest discover -s services/road_cameras/tests -v`. CI uses synthetic fixtures and repository-owned code only.
