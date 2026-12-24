"""Production-oriented composition root for authenticated infrastructure HTTP."""
from __future__ import annotations
from typing import Callable
from request_actor_context import RequestActorContext
from transaction_context import SignedContextTransactionFactory
from postgres_store import PostgresInfrastructureGraphStore
from pipeline import InfrastructureIntelligencePipeline
from api import InfrastructureResilienceReadAPI
from wsgi_app import InfrastructureWSGIApp
from postgres_asset_store import PostgresAssetStore
from catalog_reader import PostgresSkillCatalogReader
from evidence_reader import PostgresEvidenceReader
from catalog_api import TenantCatalogAPI
from gateway import ProductSurfaceGateway
from readiness import ReadinessProbe

def build_infrastructure_wsgi_app(*, principal_resolver:Callable, base_transaction_factory:Callable,
    signer, connector_gateway, tenant_uuid_resolver:Callable,
    asset_catalog_api=None, skills_catalog_api=None, evidence_catalog_api=None,
    surface_adapters=None, surface_audit=None, readiness_checks=None):
    """Compose shared OIDC principal resolution and signed tenant DB transactions.

    The WSGI request binds the actor only after principal authentication. The
    transaction wrapper obtains that actor from a ContextVar, avoiding a
    process-global mutable actor and cross-request identity leakage.
    """
    actor_context=RequestActorContext()
    transaction_factory=SignedContextTransactionFactory(
        base_transaction_factory=base_transaction_factory,
        signer=signer,
        actor_resolver=actor_context.current_actor_id,
    )
    graph_store=PostgresInfrastructureGraphStore(transaction_factory=transaction_factory)
    pipeline=InfrastructureIntelligencePipeline(
        principal_resolver=principal_resolver,
        connector_gateway=connector_gateway,
        graph_store=graph_store,
        tenant_uuid_resolver=tenant_uuid_resolver,
    )
    read_api=InfrastructureResilienceReadAPI(
        principal_resolver=principal_resolver,
        graph_store=graph_store,
    )
    asset_catalog_api = asset_catalog_api or TenantCatalogAPI(
        store=PostgresAssetStore(transaction_factory=transaction_factory),
        permission="assets:read", resource_name="assets")
    skills_catalog_api = skills_catalog_api or TenantCatalogAPI(
        store=PostgresSkillCatalogReader(transaction_factory=transaction_factory),
        permission="skills:catalogue:read", resource_name="skills")
    evidence_catalog_api = evidence_catalog_api or TenantCatalogAPI(
        store=PostgresEvidenceReader(transaction_factory=transaction_factory),
        permission="evidence:read", resource_name="evidence")
    surface_gateway = None
    if surface_adapters is not None:
        if not callable(surface_audit):
            raise ValueError("surface_audit is required when surface adapters are configured")
        surface_gateway = ProductSurfaceGateway(adapters=surface_adapters, audit=surface_audit)
    readiness_probe = ReadinessProbe(checks=readiness_checks) if readiness_checks is not None else None
    app=InfrastructureWSGIApp(
        principal_resolver=principal_resolver,
        pipeline=pipeline,
        resilience_api=read_api,
        actor_context=actor_context,
        asset_catalog_api=asset_catalog_api,
        skills_catalog_api=skills_catalog_api,
        evidence_catalog_api=evidence_catalog_api,
        surface_gateway=surface_gateway,
        readiness_check=readiness_probe,
    )
    return app
