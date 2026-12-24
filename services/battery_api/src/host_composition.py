"""Explicit composition root for the AXIS Battery & Energy WSGI MVP.

The host injects identity/JWKS and KMS providers; the standard PostgreSQL pool,
tenant-signed transactions, audit writer, evidence authorizer and Skill wiring
are composed here. No credentials or live cloud services are bundled.
"""
from __future__ import annotations

from pathlib import Path

# Support both package imports (services.battery_api.src.host_composition)
# and the legacy src-on-PYTHONPATH layout used by existing deployment hosts.
if __package__:
    from .battery_api import BatteryAPI
    from .wsgi import BatteryWSGI
    from .service import BatteryEnergyService
    from .orchestrator import BatteryEnergyOrchestrator
    from .adapters import build_skill_adapters
else:  # pragma: no cover - exercised by legacy deployment import layout
    from battery_api import BatteryAPI
    from wsgi import BatteryWSGI
    from service import BatteryEnergyService
    from orchestrator import BatteryEnergyOrchestrator
    from adapters import build_skill_adapters


def build_battery_wsgi_app(
    *,
    authenticator,
    repository_root: str | Path,
    repository=None,
    execution_audit_append=None,
    evidence_authorise=None,
    pool=None,
    signer=None,
    actor_resolver=None,
):
    """Build API -> OIDC principal -> signed PostgreSQL -> 16 Skills.

    Supply either a prebuilt repository plus the execution/evidence adapters, or
    a PostgreSQL pool, SignedTenantContext signer and trusted actor resolver.
    The latter path builds the repository and PostgreSQL audit/evidence adapters.
    """
    if not callable(authenticator):
        raise TypeError("trusted OIDC authenticator required")

    if repository is None:
        if pool is None or signer is None or not callable(actor_resolver):
            raise TypeError(
                "PostgreSQL pool, KMS-backed signer and actor resolver required"
            )
        if __package__:
            from .transaction_context import SignedContextTransactionFactory
            from .postgres_repository import PostgresBatteryRepository
            from .host_adapters import (
                PooledPostgresTransactionFactory,
                PostgresBatteryAuditWriter,
                PostgresExecutionAuditAppender,
                PostgresEvidenceAuthorizer,
            )
        else:  # pragma: no cover - legacy deployment import layout
            from transaction_context import SignedContextTransactionFactory
            from postgres_repository import PostgresBatteryRepository
            from host_adapters import (
                PooledPostgresTransactionFactory,
                PostgresBatteryAuditWriter,
                PostgresExecutionAuditAppender,
                PostgresEvidenceAuthorizer,
            )

        transaction_factory = SignedContextTransactionFactory(
            base_transaction_factory=PooledPostgresTransactionFactory(pool),
            signer=signer,
            actor_resolver=actor_resolver,
        )
        audit_writer = PostgresBatteryAuditWriter()
        repository = PostgresBatteryRepository(
            transaction_for_tenant=transaction_factory,
            audit_append=audit_writer,
        )
        execution_audit_append = PostgresExecutionAuditAppender(
            transaction_for_tenant=transaction_factory,
            audit_writer=audit_writer,
        )
        evidence_authorise = PostgresEvidenceAuthorizer(
            transaction_for_tenant=transaction_factory,
        )

    if not callable(execution_audit_append) or not callable(evidence_authorise):
        raise TypeError("execution audit and evidence authorisation adapters required")

    adapters = build_skill_adapters(repository_root)
    if len(adapters) != 16:
        raise RuntimeError("all 16 allowlisted Battery Skills must be available")

    orchestrator = BatteryEnergyOrchestrator(
        adapters=adapters,
        audit_append=execution_audit_append,
        evidence_authorise=evidence_authorise,
    )
    service = BatteryEnergyService(orchestrator=orchestrator, repository=repository)
    api = BatteryAPI(repository=repository, service=service, authenticate=authenticator)
    return BatteryWSGI(api=api)
