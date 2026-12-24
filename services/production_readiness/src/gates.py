"""Fail-closed production release evidence gates; no self-certification."""
from __future__ import annotations
import re
from dataclasses import dataclass
from typing import Any,Callable,Mapping
REQUIRED_GATES=(
 "immutable_image_digest","oidc_provider","kms_hsm_signing","database_migrations_and_rls",
 "exact_commit_ci","staging_acceptance","payment_provider_approval","backup_restore_dr",
 "monitoring_alerting","independent_security_review","domain_safety_and_privacy_review")
@dataclass(frozen=True)
class GateResult:
 gate_id:str
 passed:bool
 evidence_ref:str|None
 reason:str
class ProductionGateError(RuntimeError):pass
def evaluate_release(*,release_sha:str,evidence:Mapping[str,Mapping[str,Any]],evidence_verifier:Callable[[str,Mapping[str,Any]],bool]):
 if not isinstance(release_sha,str) or not re.fullmatch(r"[0-9a-f]{40}",release_sha):raise ProductionGateError("release must identify an exact Git commit SHA")
 if not isinstance(evidence,Mapping) or not callable(evidence_verifier):raise ProductionGateError("signed evidence and verifier are required")
 results=[]
 for gate in REQUIRED_GATES:
  item=evidence.get(gate)
  if not isinstance(item,Mapping):
   results.append(GateResult(gate,False,None,"evidence_missing"));continue
  ref=item.get("evidence_ref");digest=item.get("sha256")
  if not isinstance(ref,str) or not ref.startswith(("https://","s3://","gs://","vault://")) or not isinstance(digest,str) or not re.fullmatch(r"[0-9a-f]{64}",digest):
   results.append(GateResult(gate,False,None,"evidence_reference_or_digest_invalid"));continue
  try:verified=evidence_verifier(gate,item) is True
  except Exception:verified=False
  if not verified:
   results.append(GateResult(gate,False,ref,"independent_evidence_verification_failed"));continue
  if item.get("release_sha")!=release_sha:
   results.append(GateResult(gate,False,ref,"evidence_not_bound_to_release_commit"));continue
  if item.get("gate_id")!=gate or not isinstance(item.get("issued_at"),str) or not item.get("issuer"):
   results.append(GateResult(gate,False,ref,"evidence_provenance_or_gate_binding_missing"));continue
  if gate=="independent_security_review" and item.get("reviewer_independent") is not True:
   results.append(GateResult(gate,False,ref,"independent_reviewer_not_confirmed"));continue
  if gate in {"staging_acceptance","backup_restore_dr","monitoring_alerting","domain_safety_and_privacy_review"} and item.get("status")!="passed":
   results.append(GateResult(gate,False,ref,"required_acceptance_status_not_passed"));continue
  results.append(GateResult(gate,True,ref,"verified"))
 passed=all(x.passed for x in results)
 return {"release_sha":release_sha,"production_approved":passed,
         "passed_gates":sum(x.passed for x in results),"required_gates":len(REQUIRED_GATES),
         "results":[x.__dict__ for x in results]}
