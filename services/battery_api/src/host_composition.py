"""Explicit composition root for the AXIS Battery & Energy WSGI MVP.

All environment-specific trust boundaries are injected. This module does not
invent OIDC credentials, KMS clients, database connections or object storage.
"""
from __future__ import annotations
from pathlib import Path
from battery_api import BatteryAPI
from wsgi import BatteryWSGI
from service import BatteryEnergyService
from orchestrator import BatteryEnergyOrchestrator
from adapters import build_skill_adapters

def build_battery_wsgi_app(*, repository, transaction_audit_append,
                           execution_audit_append, evidence_authorise,
                           authenticator, repository_root: str | Path):
    """Build API -> OIDC principal -> tenant-scoped service -> 16 allowlisted Skills.

    The repository must be a PostgresBatteryRepository using a signed transaction
    context factory and same-transaction durable audit writer. The authenticator
    must be BatteryOIDCAuthenticator or an equivalent trusted host callback.
    """
    if not callable(transaction_audit_append) or not callable(execution_audit_append):
        raise TypeError("durable audit adapters required")
    if not callable(evidence_authorise) or not callable(authenticator):
        raise TypeError("evidence authorizer and trusted authenticator required")
    adapters=build_skill_adapters(repository_root)
    if len(adapters)!=16:
        raise RuntimeError("all 16 allowlisted Battery Skills must be available")
    orchestrator=BatteryEnergyOrchestrator(
        adapters=adapters,
        audit_append=execution_audit_append,
        evidence_authorise=evidence_authorise,
    )
    service=BatteryEnergyService(orchestrator=orchestrator,repository=repository)
    api=BatteryAPI(repository=repository,service=service,authenticate=authenticator)
    return BatteryWSGI(api=api)
