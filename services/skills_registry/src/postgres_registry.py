"""Tenant-scoped, append-only metadata registry for AXIS Skill versions."""
from __future__ import annotations
import hashlib, json, re, uuid
from typing import Any, Callable, Mapping
from authorization import AuthorizationRequest, authorize
from manifest_validator import SkillManifestValidator, ManifestValidationError

_SHA = re.compile(r"^[a-f0-9]{64}$")
_COMMIT = re.compile(r"^[a-f0-9]{40}$")

class SkillRegistryError(ValueError):
    pass

class PostgresSkillRegistry:
    def __init__(self, *, validator: SkillManifestValidator,
                 transaction_for_tenant: Callable, audit_append: Callable):
        if not isinstance(validator, SkillManifestValidator):
            raise TypeError("canonical SkillManifestValidator required")
        if not callable(transaction_for_tenant) or not callable(audit_append):
            raise TypeError("trusted tenant transaction and same-transaction audit adapters required")
        self.validator = validator
        self.tx = transaction_for_tenant
        self.audit = audit_append

    def get_version(self, *, tenant_id: str, skill_id: str, skill_version: str):
        """Read one immutable tenant-scoped version for the trusted execution orchestrator."""
        try:
            tenant = str(uuid.UUID(tenant_id))
        except (TypeError, ValueError, AttributeError):
            raise SkillRegistryError("tenant_id must be a UUID") from None
        if not isinstance(skill_id, str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{2,127}", skill_id):
            raise SkillRegistryError("invalid skill_id")
        if not isinstance(skill_version, str) or len(skill_version) > 100:
            raise SkillRegistryError("invalid skill_version")
        with self.tx(tenant) as conn:
            cur = conn.cursor()
            try:
                cur.execute("""SELECT tenant_id::text,skill_id,skill_version,manifest_json,
                    manifest_sha256,package_sha256,source_commit,lifecycle_status
                    FROM axis_skill_registry_versions
                    WHERE tenant_id=%s AND skill_id=%s AND skill_version=%s""",
                    (tenant, skill_id, skill_version))
                row = cur.fetchone()
                if row is None:
                    return None
                manifest = row[3]
                if isinstance(manifest, str):
                    try:
                        manifest = json.loads(manifest)
                    except (TypeError, ValueError):
                        raise SkillRegistryError("stored manifest JSON is invalid") from None
                if not isinstance(manifest, Mapping):
                    raise SkillRegistryError("stored manifest is not a JSON object")
                return {
                    "tenant_id": str(uuid.UUID(row[0])),
                    "skill_id": row[1],
                    "skill_version": row[2],
                    "manifest": dict(manifest),
                    "manifest_sha256": str(row[4]).strip(),
                    "package_sha256": str(row[5]).strip(),
                    "source_commit": str(row[6]).strip(),
                    "lifecycle_status": row[7],
                }
            finally:
                cur.close()

    def register_version(self, *, principal: Any, now: int, manifest: Mapping[str, Any],
                         package_sha256: str, source_commit: str):
        try:
            tenant = str(uuid.UUID(principal.tenant_id))
            actor = str(uuid.UUID(principal.account_id))
        except (AttributeError, TypeError, ValueError):
            raise SkillRegistryError("authenticated principal requires UUID tenant_id and account_id") from None
        if getattr(principal.context, "tenant_id", None) != tenant or getattr(principal.context, "actor_id", None) != actor:
            raise SkillRegistryError("principal context does not match authenticated identity")
        authorize(principal, AuthorizationRequest(action="skills.registry.write",
            resource_tenant_id=tenant, required_permission="skills.registry.write",
            data_classification="internal", environment=principal.context.environment), now=now)
        if not isinstance(manifest, Mapping):
            raise SkillRegistryError("manifest must be an object")
        try:
            validated = self.validator.validate(dict(manifest))
        except ManifestValidationError as exc:
            raise SkillRegistryError("manifest validation failed: " + str(exc)) from None
        if not isinstance(package_sha256, str) or not _SHA.fullmatch(package_sha256):
            raise SkillRegistryError("package_sha256 must be lowercase SHA-256")
        if not isinstance(source_commit, str) or not _COMMIT.fullmatch(source_commit):
            raise SkillRegistryError("source_commit must be a 40-character Git commit SHA")
        lifecycle = manifest["lifecycle"]["status"]
        if lifecycle not in {"draft", "under_review", "approved_for_testing"}:
            raise SkillRegistryError("registry accepts draft, under_review or approved_for_testing only")
        try:
            manifest_json = json.dumps(dict(manifest), sort_keys=True, separators=(",", ":"),
                                       ensure_ascii=False, allow_nan=False)
        except (TypeError, ValueError):
            raise SkillRegistryError("manifest must contain finite JSON-compatible values") from None
        digest = hashlib.sha256(manifest_json.encode("utf-8")).hexdigest()
        skill_id = validated["skill_id"]
        version = validated["skill_version"]
        with self.tx(tenant) as conn:
            cur = conn.cursor()
            try:
                cur.execute("""INSERT INTO axis_skill_registry_versions
                  (tenant_id,skill_id,skill_version,manifest_version,manifest_json,manifest_sha256,
                   package_sha256,source_commit,lifecycle_status,created_by)
                  VALUES(%s,%s,%s,%s,%s::jsonb,%s,%s,%s,%s,%s)
                  ON CONFLICT(tenant_id,skill_id,skill_version) DO NOTHING
                  RETURNING skill_id""",
                  (tenant, skill_id, version, manifest["manifestVersion"], manifest_json,
                   digest, package_sha256, source_commit, lifecycle, actor))
                inserted = cur.fetchone()
                if inserted:
                    self.audit(conn, tenant, actor, {"event_type":"skills.registry.version_registered",
                        "skill_id":skill_id,"skill_version":version,"manifest_sha256":digest,
                        "package_sha256":package_sha256,"source_commit":source_commit,
                        "lifecycle_status":lifecycle})
                    return {"registered":True,"idempotent_replay":False,"tenant_id":tenant,
                            "skill_id":skill_id,"version":version,"manifest_sha256":digest,
                            "package_sha256":package_sha256,"lifecycle_status":lifecycle}
                cur.execute("""SELECT manifest_sha256,package_sha256,source_commit,lifecycle_status
                  FROM axis_skill_registry_versions
                  WHERE tenant_id=%s AND skill_id=%s AND skill_version=%s""",
                  (tenant,skill_id,version))
                existing = cur.fetchone()
                expected = (digest, package_sha256, source_commit, lifecycle)
                if existing != expected:
                    raise SkillRegistryError("immutable Skill version already exists with different content")
                return {"registered":True,"idempotent_replay":True,"tenant_id":tenant,
                        "skill_id":skill_id,"version":version,"manifest_sha256":digest,
                        "package_sha256":package_sha256,"lifecycle_status":lifecycle}
            finally:
                cur.close()
