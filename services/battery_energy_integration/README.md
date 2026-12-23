# AXIS Battery & Energy Unified Integration

Reference integration contract for all 16 AX-BAT Skills.

Run tests: python -m unittest discover -s tests -v

The host must provide trusted tenant/actor context, explicit Skill adapters, tenant-scoped evidence authorisation, append-only audit, persistence and identity services. This package never imports arbitrary Skill code.

No live BMS/OEM/charger/lab integration, production database, identity provider, evidence authenticity service, legal advice, certification or safety clearance is included.
