"""Mandatory GCTI policy -> atomic quota -> verified Skills Runtime orchestration."""
from __future__ import annotations
import hashlib, json, re, uuid
from typing import Any, Callable, Mapping

class SkillOrchestrationError(RuntimeError):
    """A request was denied or a required trusted integration failed."""

_SKILL_ID = re.compile(r"^[a-z0-9][a-z0-9._-]{2,127}$")
_VERSION = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(-[0-9A-Za-z.-]+)?(\+[0-9A-Za-z.-]+)?$")
_IDEMPOTENCY = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{7,127}$")

class SkillOrchestrator:
    def __init__(self, *, registry_get: Callable, policy_engine: Any,
                 execution_engine: Any, cost_estimator: Callable,
                 quota_reserve: Callable, quota_settle: Callable,
                 recovery_register: Callable | None = None, audit_append: Callable, clock: Callable):
        required = (registry_get, cost_estimator, quota_reserve, quota_settle, audit_append, clock)
        if any(not callable(x) for x in required):
            raise TypeError("all trusted orchestration adapters are required")
        if recovery_register is not None and not callable(recovery_register):
            raise TypeError("recovery_register must be callable when provided")
        if not callable(getattr(policy_engine, "evaluate", None)):
            raise TypeError("policy_engine.evaluate required")
        if not callable(getattr(execution_engine, "execute", None)):
            raise TypeError("execution_engine.execute required")
        self.registry_get, self.policy = registry_get, policy_engine
        self.runtime, self.cost_estimator = execution_engine, cost_estimator
        self.reserve, self.settle = quota_reserve, quota_settle
        self.recovery_register = recovery_register
        self.audit, self.clock = audit_append, clock

    @staticmethod
    def _identity(principal):
        try:
            tenant = str(uuid.UUID(principal.tenant_id))
            actor = str(uuid.UUID(principal.account_id))
        except (AttributeError, TypeError, ValueError):
            raise SkillOrchestrationError("authenticated UUID principal required") from None
        ctx = getattr(principal, "context", None)
        if getattr(ctx, "tenant_id", None) != tenant or getattr(ctx, "actor_id", None) != actor:
            raise SkillOrchestrationError("authenticated principal context mismatch")
        return tenant, actor

    @staticmethod
    def _digest(payload):
        try:
            raw = json.dumps(payload, sort_keys=True, separators=(",", ":"),
                             ensure_ascii=False, allow_nan=False).encode("utf-8")
        except (TypeError, ValueError):
            raise SkillOrchestrationError("payload must be finite JSON data") from None
        if len(raw) > 1024 * 1024:
            raise SkillOrchestrationError("payload exceeds 1 MiB")
        return hashlib.sha256(raw).hexdigest()

    def execute(self, *, principal, skill_id: str, skill_version: str,
                input_payload: Mapping[str, Any], idempotency_key: str,
                approval_reference: str | None = None):
        tenant, actor = self._identity(principal)
        if not isinstance(skill_id, str) or not _SKILL_ID.fullmatch(skill_id):
            raise SkillOrchestrationError("invalid skill_id")
        if not isinstance(skill_version, str) or not _VERSION.fullmatch(skill_version):
            raise SkillOrchestrationError("invalid skill_version")
        if not isinstance(idempotency_key, str) or not _IDEMPOTENCY.fullmatch(idempotency_key):
            raise SkillOrchestrationError("invalid idempotency_key")
        digest = self._digest(input_payload)
        now = self.clock()
        if isinstance(now, bool) or not isinstance(now, int) or now < 0:
            raise SkillOrchestrationError("trusted clock returned invalid timestamp")
        if principal.context.environment != "test":
            raise SkillOrchestrationError("orchestrated Skill execution is restricted to test")
        try:
            record = self.registry_get(tenant, skill_id, skill_version)
        except Exception as exc:
            raise SkillOrchestrationError("trusted registry lookup failed") from exc
        if not isinstance(record, Mapping) or record.get("tenant_id") != tenant:
            raise SkillOrchestrationError("registry record missing or tenant mismatch")
        if record.get("skill_id") != skill_id or record.get("skill_version") != skill_version:
            raise SkillOrchestrationError("registry Skill/version binding mismatch")
        manifest = record.get("manifest")
        skill = manifest.get("skill", {}) if isinstance(manifest, Mapping) else {}
        if skill.get("id") != skill_id or skill.get("version") != skill_version:
            raise SkillOrchestrationError("registry manifest identity mismatch")
        if record.get("lifecycle_status") != "approved_for_testing":
            raise SkillOrchestrationError("Skill is not approved_for_testing")
        permissions = manifest.get("permissions", {})
        scopes, data_classes = permissions.get("scopes"), permissions.get("dataClasses")
        if not isinstance(scopes, list) or not isinstance(data_classes, list):
            raise SkillOrchestrationError("manifest permission declarations are invalid")
        try:
            estimate = self.cost_estimator(tenant_id=tenant, actor_id=actor,
                skill_id=skill_id, skill_version=skill_version,
                input_payload=input_payload, manifest=manifest)
        except Exception as exc:
            raise SkillOrchestrationError("trusted cost estimation failed") from exc
        if not isinstance(estimate, Mapping):
            raise SkillOrchestrationError("cost estimator returned invalid result")
        cost, currency = estimate.get("estimated_cost_minor"), estimate.get("currency")
        if isinstance(cost, bool) or not isinstance(cost, int) or cost < 0:
            raise SkillOrchestrationError("cost must be a non-negative integer minor-unit amount")
        if not isinstance(currency, str) or len(currency) != 3 or not currency.isalpha() or currency.upper() != currency:
            raise SkillOrchestrationError("cost currency must be an uppercase three-letter code")
        try:
            decision = self.policy.evaluate(principal=principal, now=now,
                skill_id=skill_id, skill_version=skill_version,
                input_payload=input_payload, requested_scopes=scopes,
                requested_data_classes=data_classes, estimated_cost_minor=cost,
                currency=currency, approval_reference=approval_reference)
        except Exception as exc:
            self._audit_denial(tenant, actor, skill_id, skill_version, digest, "gcti_policy_denied")
            raise SkillOrchestrationError("GCTI policy denied execution") from exc
        if not isinstance(decision, Mapping) or any((
            decision.get("decision") != "allow", decision.get("tenant_id") != tenant,
            decision.get("actor_id") != actor, decision.get("input_sha256") != digest,
            decision.get("skill_id") != skill_id, decision.get("skill_version") != skill_version)):
            raise SkillOrchestrationError("GCTI decision binding invalid")

        # Host adapter contract: atomic budget/quota reservation plus unique
        # (tenant, actor, idempotency_key) constraint; no read-then-write race.
        try:
            reservation = self.reserve(tenant_id=tenant, actor_id=actor,
                skill_id=skill_id, skill_version=skill_version,
                idempotency_key=idempotency_key, input_sha256=digest,
                estimated_cost_minor=cost, currency=currency,
                policy_decision=dict(decision), created_at=now)
        except Exception as exc:
            raise SkillOrchestrationError("atomic quota reservation failed") from exc
        if not isinstance(reservation, Mapping) or reservation.get("status") != "reserved" or not isinstance(reservation.get("reservation_id"), str) or not reservation["reservation_id"]:
            raise SkillOrchestrationError("quota unavailable or idempotency reservation conflict")
        rid = reservation["reservation_id"]
        recovery_case_id = reservation.get("recovery_case_id")
        if not isinstance(recovery_case_id, str) or not recovery_case_id:
            try:
                if not callable(self.recovery_register):
                    raise RuntimeError("atomic recovery case missing and no recovery_register adapter supplied")
                recovery_case_id = self.recovery_register(
                    reservation_id=rid, tenant_id=tenant, actor_id=actor,
                    idempotency_key=idempotency_key)
                if not isinstance(recovery_case_id, str) or not recovery_case_id:
                    raise ValueError("durable recovery registration returned no identifier")
            except Exception as exc:
                try:
                    self.settle(reservation_id=rid,tenant_id=tenant,actor_id=actor,
                        status="cancelled_before_dispatch",actual_cost_minor=0,
                        currency=currency,outcome="recovery_registration_failed")
                finally:
                    raise SkillOrchestrationError("durable recovery registration failed; dispatch blocked") from exc
        try:
            self.audit({"event_type":"skills.orchestration.execution_authorised",
                "tenant_id":tenant,"actor_id":actor,"skill_id":skill_id,
                "skill_version":skill_version,"input_sha256":digest,
                "reservation_id":rid,"recovery_case_id":recovery_case_id,"policy_decision":dict(decision),
                "package_sha256":record.get("package_sha256"),
                "manifest_sha256":record.get("manifest_sha256")})
        except Exception as exc:
            try:
                self.settle(reservation_id=rid,tenant_id=tenant,actor_id=actor,
                    status="cancelled_before_dispatch",actual_cost_minor=0,
                    currency=currency,outcome="audit_unavailable")
            finally:
                raise SkillOrchestrationError("durable pre-dispatch audit failed") from exc
        try:
            outcome = self.runtime.execute(principal=principal,now=now,
                skill_id=skill_id,skill_version=skill_version,
                input_payload=input_payload,idempotency_key=idempotency_key,
                approval_reference=approval_reference)
        except Exception as exc:
            # A transport/runtime exception does not prove that dispatch did not
            # happen. Keep the reservation open for receipt-based reconciliation.
            try:
                self.audit({"event_type":"skills.orchestration.execution_outcome_unknown",
                    "tenant_id":tenant,"actor_id":actor,"skill_id":skill_id,
                    "skill_version":skill_version,"reservation_id":rid,
                    "recovery_case_id":recovery_case_id,"input_sha256":digest})
            except Exception:
                pass
            raise SkillOrchestrationError(
                "runtime outcome is unknown; reservation remains fenced for recovery") from exc
        if not isinstance(outcome, Mapping) or outcome.get("sandbox_status") not in {"succeeded", "failed"}:
            try:
                self.audit({"event_type":"skills.orchestration.execution_outcome_unknown",
                    "tenant_id":tenant,"actor_id":actor,"skill_id":skill_id,
                    "skill_version":skill_version,"reservation_id":rid,
                    "recovery_case_id":recovery_case_id,"input_sha256":digest,
                    "reason":"runtime_outcome_invalid"})
            except Exception:
                pass
            raise SkillOrchestrationError(
                "runtime returned an unverified outcome; reservation remains fenced for recovery")
        actual = outcome.get("actual_cost_minor", cost)
        if isinstance(actual, bool) or not isinstance(actual, int) or actual < 0 or actual > cost:
            try:
                self.audit({"event_type":"skills.orchestration.execution_outcome_unknown",
                    "tenant_id":tenant,"actor_id":actor,"skill_id":skill_id,
                    "skill_version":skill_version,"reservation_id":rid,
                    "recovery_case_id":recovery_case_id,"input_sha256":digest,
                    "reason":"actual_cost_outside_reserved_estimate"})
            except Exception:
                pass
            raise SkillOrchestrationError(
                "runtime cost is outside the reserved estimate; recovery/manual review required")
        status = "settled" if outcome.get("sandbox_status") == "succeeded" else "failed"
        try:
            # Persist the observed runtime outcome before settlement. If settlement
            # fails, the recovery worker can verify the original runtime receipt.
            self.audit({"event_type":"skills.orchestration.execution_settlement_requested",
                "tenant_id":tenant,"actor_id":actor,"skill_id":skill_id,
                "skill_version":skill_version,"reservation_id":rid,
                "recovery_case_id":recovery_case_id,"input_sha256":digest,
                "settlement_status":status,"actual_cost_minor":actual,
                "currency":currency,"execution_id":outcome.get("execution_id")})
        except Exception as exc:
            raise SkillOrchestrationError(
                "runtime outcome observed but evidence persistence failed; reservation remains fenced for recovery") from exc
        try:
            self.settle(reservation_id=rid,tenant_id=tenant,actor_id=actor,status=status,
                actual_cost_minor=actual,currency=currency,
                outcome=outcome.get("sandbox_status"))
        except Exception as exc:
            raise SkillOrchestrationError(
                "execution occurred but durable settlement failed; reconcile reservation") from exc
        return {"reservation_id":rid,"recovery_case_id":recovery_case_id,"policy_decision":"allow",
                "execution":outcome,"quota_status":status}

    def _audit_denial(self, tenant, actor, skill_id, skill_version, digest, reason):
        try:
            self.audit({"event_type":"skills.orchestration.execution_denied",
                "tenant_id":tenant,"actor_id":actor,"skill_id":skill_id,
                "skill_version":skill_version,"input_sha256":digest,"reason":reason})
        except Exception:
            pass
