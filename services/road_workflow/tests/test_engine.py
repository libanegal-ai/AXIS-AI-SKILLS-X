import sys, unittest, uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
for p in ["services/secure-runtime/src","services/identity/src","services/road_workflow/src"]: sys.path.insert(0,str(ROOT/p))
from oidc_context import AuthenticatedPrincipal
from security import ExecutionContext, PolicyDenied
from engine import RoadVehicleMaintenanceWorkflowEngine, MaintenanceWorkflowError
TENANT=str(uuid.uuid4()); ACCOUNT=str(uuid.uuid4()); NOW=1766448000
class MaintenanceWorkflowTests(unittest.TestCase):
 def setUp(self):
  self.principal=AuthenticatedPrincipal(ACCOUNT,TENANT,ExecutionContext(TENANT,ACCOUNT,"req","corr",("road:*",),("internal",),"test"),("tenant:operator",),("road.maintenance.workflow.create",),NOW,True)
  self.diag={"tenant_id":TENANT,"asset_ref":"vehicle-1","input_sha256":"a"*64,"findings":[{"code":"CONFIGURED_RANGE_REVIEW","rule_ref":"voltage-rule","severity":"review_required"}]}
  self.pred={"tenant_id":TENANT,"asset_ref":"vehicle-1","input_sha256":"b"*64,"maintenance_review_signals":[{"code":"CONFIGURED_TREND_REVIEW","policy_ref":"trend-policy","severity":"warning"}]}
  self.history=[{"service_ref":"svc-1","task_code":"inspect-electrical","status":"completed","completed_at":"2026-12-01T10:00:00Z","source_ref":"workshop-record-1"}]
  self.pack={"policy_pack_ref":"service-policy-1","version":"1.0.0","approval_status":"caller_declared_approved","task_definitions":[
   {"task_code":"inspect-electrical","title":"Electrical system inspection","description":"Review the configured electrical signal and document the technician's findings.","trigger_codes":["CONFIGURED_RANGE_REVIEW","CONFIGURED_TREND_REVIEW"],"priority":"prompt_review","required_evidence":["Diagnostic readings","Technician inspection record"]}]}
  self.engine=RoadVehicleMaintenanceWorkflowEngine()
 def create(self,**kwargs):
  args={"principal":self.principal,"now":NOW,"asset_ref":"vehicle-1","work_package_ref":"wp-1","diagnostic_result":self.diag,"maintenance_result":self.pred,"service_history":self.history,"service_policy_pack":self.pack}
  args.update(kwargs); return self.engine.create_draft(**args)
 def test_creates_draft_tasks_from_both_signal_sources(self):
  out=self.create(); self.assertEqual(out["status"],"draft_review_required"); self.assertEqual(len(out["tasks"]),2)
 def test_human_approval_is_mandatory_and_no_dispatch(self):
  out=self.create(); self.assertTrue(out["human_approval_required"]); self.assertFalse(out["automatic_dispatch"])
 def test_service_history_is_context_not_auto_suppression(self):
  out=self.create(); self.assertEqual(len(out["tasks"]),2); self.assertEqual(len(out["tasks"][0]["recent_service_context"]),1)
 def test_unknown_signal_gets_manual_review(self):
  d={**self.diag,"findings":[{"code":"UNASSESSABLE_UNIT","severity":"warning"}]}
  out=self.create(diagnostic_result=d); self.assertEqual(out["tasks"][0]["task_code"],"manual_evidence_review")
 def test_cross_tenant_result_rejected(self):
  with self.assertRaises(MaintenanceWorkflowError): self.create(diagnostic_result={**self.diag,"tenant_id":str(uuid.uuid4())})
 def test_cross_asset_result_rejected(self):
  with self.assertRaises(MaintenanceWorkflowError): self.create(maintenance_result={**self.pred,"asset_ref":"another-vehicle"})
 def test_unapproved_policy_is_marked_draft(self):
  out=self.create(service_policy_pack={**self.pack,"approval_status":"draft"})
  self.assertEqual(out["service_policy_pack"]["approval_status"],"draft")
  self.assertIn("NOT_INDEPENDENTLY_VERIFIED",out["service_policy_pack"]["verification"])
 def test_completed_service_requires_timestamp(self):
  h=[{**self.history[0],"completed_at":None}]
  with self.assertRaises(MaintenanceWorkflowError): self.create(service_history=h)
 def test_permission_denied(self):
  denied=AuthenticatedPrincipal(ACCOUNT,TENANT,ExecutionContext(TENANT,ACCOUNT,"req","corr",("road:*",),("internal",),"test"),("tenant:operator",),(),NOW,True)
  with self.assertRaises(PolicyDenied): self.create(principal=denied)
 def test_principal_context_mismatch_rejected(self):
  other=AuthenticatedPrincipal(ACCOUNT,TENANT,ExecutionContext(str(uuid.uuid4()),ACCOUNT,"req","corr",("road:*",),("internal",),"test"),("tenant:operator",),("road.maintenance.workflow.create",),NOW,True)
  with self.assertRaises(MaintenanceWorkflowError): self.create(principal=other)
if __name__=="__main__": unittest.main()
