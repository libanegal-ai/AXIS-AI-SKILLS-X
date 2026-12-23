"""API-neutral orchestration for AXIS road vehicle data services."""
from __future__ import annotations
from typing import Any, Mapping
from authorization import AuthorizationRequest, authorize
from vehicle_data_pipeline import RoadVehicleDataPipeline, VehicleDataError
from postgres_repository import PostgresRoadDataRepository, RoadRepositoryError

class RoadDataAPIError(RuntimeError):
    def __init__(self, code: str, message: str):
        super().__init__(message); self.code=code

class RoadVehicleDataOrchestrator:
    """Compose identity, ingestion and repository services; no network listener."""
    def __init__(self, *, asset_identity: Any, pipeline: RoadVehicleDataPipeline,
                 repository: PostgresRoadDataRepository):
        for name,service in (("asset_identity",asset_identity),("pipeline",pipeline),("repository",repository)):
            if service is None: raise TypeError(name+" service is required")
        self.assets=asset_identity; self.pipeline=pipeline; self.repository=repository

    @staticmethod
    def _tenant(principal):
        tenant=getattr(principal,"tenant_id",None)
        if not isinstance(tenant,str) or not tenant: raise RoadDataAPIError("AUTHENTICATION_REQUIRED","authenticated AXIS principal required")
        return tenant

    def ingest_vehicle_data(self, *, principal: Any, now: int, payload: Mapping[str,Any]) -> dict[str,Any]:
        tenant=self._tenant(principal)
        if not isinstance(payload,Mapping): raise RoadDataAPIError("INVALID_REQUEST","payload must be an object")
        if set(payload)!={"request_id","asset_ref","source","permission","purpose","observations"}:
            raise RoadDataAPIError("INVALID_REQUEST","payload has missing or unsupported top-level fields")
        asset_ref=payload.get("asset_ref")
        if not isinstance(asset_ref,str) or not asset_ref.strip(): raise RoadDataAPIError("INVALID_ASSET_REFERENCE","asset_ref is required")
        try:
            asset=self.assets.get_asset(principal=principal,now=now,asset_ref=asset_ref)
            if asset is None: raise RoadDataAPIError("ASSET_NOT_FOUND","asset does not exist in the authenticated tenant")
            processed=self.pipeline.process(principal=principal,now=now,payload=payload)
            if processed.get("tenant_id")!=tenant or processed.get("asset_ref")!=asset_ref:
                raise RoadDataAPIError("TENANT_OR_ASSET_MISMATCH","processed batch does not match authenticated tenant and asset")
            persisted=self.repository.batch_put(principal=principal,now=now,processed_batch=processed)
            return {"request_id":processed["request_id"],"asset_ref":asset_ref,"persisted":bool(persisted.get("persisted")),
                    "idempotent_replay":bool(persisted.get("idempotent_replay")),"payload_sha256":processed["payload_sha256"],
                    "ingestion_status":processed["status"],"quality":processed["quality"],
                    "permission_status":processed["permission"]["status"],"permission_verification":processed["permission"]["verification"],
                    "identity_state":asset.get("identity_state","SUPPLIED_UNVERIFIED"),
                    "limitations":["Permission and source authenticity are not independently verified.","No measurement truth, vehicle safety, battery safety, roadworthiness or regulatory compliance is established.","Persistence depends on the host's approved tenant transaction, PostgreSQL RLS and audit adapters."]}
        except RoadDataAPIError: raise
        except VehicleDataError as exc: raise RoadDataAPIError("INVALID_VEHICLE_DATA",str(exc)) from None
        except RoadRepositoryError as exc: raise RoadDataAPIError("PERSISTENCE_REJECTED",str(exc)) from None

    def get_vehicle_data(self, *, principal: Any, now: int, request_id: str):
        self._tenant(principal)
        try: return self.repository.batch_get(principal=principal,now=now,request_id=request_id)
        except RoadRepositoryError as exc: raise RoadDataAPIError("READ_REJECTED",str(exc)) from None

    def list_vehicle_data(self, *, principal: Any, now: int, asset_ref: str, limit: int=50):
        self._tenant(principal)
        try:
            asset=self.assets.get_asset(principal=principal,now=now,asset_ref=asset_ref)
            if asset is None: raise RoadDataAPIError("ASSET_NOT_FOUND","asset does not exist in the authenticated tenant")
            return self.repository.batch_list(principal=principal,now=now,asset_ref=asset_ref,limit=limit)
        except RoadDataAPIError: raise
        except RoadRepositoryError as exc: raise RoadDataAPIError("READ_REJECTED",str(exc)) from None

    def register_evidence_metadata(self, *, principal: Any, now: int, evidence_ref: str,
                                   request_id: str, asset_ref: str, evidence_type: str,
                                   object_key: str, sha256: str, provenance: Mapping[str,Any],
                                   permission_ref: str):
        self._tenant(principal)
        try:
            batch=self.repository.batch_get(principal=principal,now=now,request_id=request_id)
            if batch is None: raise RoadDataAPIError("BATCH_NOT_FOUND","cannot attach evidence to an unknown tenant-local batch")
            batch_row=batch["batch"]
            if batch_row[1]!=asset_ref: raise RoadDataAPIError("ASSET_MISMATCH","evidence asset does not match the batch asset")
            return self.repository.evidence_register(principal=principal,now=now,evidence_ref=evidence_ref,
                request_id=request_id,asset_ref=asset_ref,evidence_type=evidence_type,object_key=object_key,
                sha256=sha256,provenance=provenance,permission_ref=permission_ref)
        except RoadDataAPIError: raise
        except RoadRepositoryError as exc: raise RoadDataAPIError("EVIDENCE_REJECTED",str(exc)) from None
