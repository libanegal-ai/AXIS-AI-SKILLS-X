import unittest
from src.orchestrator import BatteryEnergyOrchestrator,TenantContext,SkillResult,SKILLS
class Tests(unittest.TestCase):
 def setUp(self):
  self.events=[]; self.ctx=TenantContext("tenant-a","actor-a",frozenset({"battery.skills.execute"}),"req-1")
  def adapter(e): return SkillResult("AX-BAT-03",e["tenant_id"],e["asset_ref"],"EVIDENCE_REFERENCED",{},tuple(e["evidence_refs"]))
  self.o=BatteryEnergyOrchestrator({"AX-BAT-03":adapter},self.events.append,lambda t,a,r:t=="tenant-a" and r.startswith("ev-"))
 def test_registry_has_16(self): self.assertEqual(len(SKILLS),16)
 def test_success_and_audit(self):
  r=self.o.execute(context=self.ctx,skill_id="AX-BAT-03",asset_ref="bat-1",input_data={},evidence_refs=("ev-1",)); self.assertEqual(r.output_state,"EVIDENCE_REFERENCED"); self.assertEqual(len(self.events),2)
 def test_missing_permission(self):
  with self.assertRaises(PermissionError): self.o.execute(context=TenantContext("t","a",frozenset(),"r"),skill_id="AX-BAT-03",asset_ref="b",input_data={})
 def test_unknown_skill(self):
  with self.assertRaises(ValueError): self.o.execute(context=self.ctx,skill_id="AX-BAT-99",asset_ref="b",input_data={})
 def test_adapter_missing(self):
  with self.assertRaises(RuntimeError): self.o.execute(context=self.ctx,skill_id="AX-BAT-16",asset_ref="b",input_data={})
 def test_cross_tenant_evidence(self):
  with self.assertRaises(PermissionError): self.o.execute(context=self.ctx,skill_id="AX-BAT-03",asset_ref="b",input_data={},evidence_refs=("wrong",))
 def test_duplicate_evidence(self):
  with self.assertRaises(ValueError): self.o.execute(context=self.ctx,skill_id="AX-BAT-03",asset_ref="b",input_data={},evidence_refs=("ev-1","ev-1"))
 def test_invalid_context(self):
  with self.assertRaises(ValueError): self.o.execute(context=TenantContext("","a",frozenset(),"r"),skill_id="AX-BAT-03",asset_ref="b",input_data={})
 def test_result_tenant_mismatch(self):
  def bad(e): return SkillResult("AX-BAT-03","tenant-b",e["asset_ref"],"BLOCKED",{})
  o=BatteryEnergyOrchestrator({"AX-BAT-03":bad},self.events.append,lambda *a:True)
  with self.assertRaises(PermissionError): o.execute(context=self.ctx,skill_id="AX-BAT-03",asset_ref="b",input_data={})
 def test_no_verified_claim(self):
  def bad(e): return SkillResult("AX-BAT-03",e["tenant_id"],e["asset_ref"],"BLOCKED",{},verification_state="verified")
  o=BatteryEnergyOrchestrator({"AX-BAT-03":bad},self.events.append,lambda *a:True)
  with self.assertRaises(ValueError): o.execute(context=self.ctx,skill_id="AX-BAT-03",asset_ref="b",input_data={})
 def test_human_review_cannot_be_disabled(self):
  def bad(e): return SkillResult("AX-BAT-03",e["tenant_id"],e["asset_ref"],"BLOCKED",{},human_review_required=False)
  o=BatteryEnergyOrchestrator({"AX-BAT-03":bad},self.events.append,lambda *a:True)
  with self.assertRaises(ValueError): o.execute(context=self.ctx,skill_id="AX-BAT-03",asset_ref="b",input_data={})
 def test_output_state_allowlist(self):
  def bad(e): return SkillResult("AX-BAT-03",e["tenant_id"],e["asset_ref"],"CERTIFIED",{})
  o=BatteryEnergyOrchestrator({"AX-BAT-03":bad},self.events.append,lambda *a:True)
  with self.assertRaises(ValueError): o.execute(context=self.ctx,skill_id="AX-BAT-03",asset_ref="b",input_data={})
 def test_result_evidence_authorisation(self):
  def bad(e): return SkillResult("AX-BAT-03",e["tenant_id"],e["asset_ref"],"BLOCKED",{},("ev-other",))
  o=BatteryEnergyOrchestrator({"AX-BAT-03":bad},self.events.append,lambda t,a,r:r=="ev-good")
  with self.assertRaises(PermissionError): o.execute(context=self.ctx,skill_id="AX-BAT-03",asset_ref="b",input_data={})
 def test_unregistered_adapter(self):
  with self.assertRaises(ValueError): BatteryEnergyOrchestrator({"AX-BAT-99":lambda x:x},self.events.append,lambda *a:True)
 def test_skill_cannot_assert_human_approval(self):
  def bad(e): return SkillResult("AX-BAT-03",e["tenant_id"],e["asset_ref"],"HUMAN_APPROVED",{})
  o=BatteryEnergyOrchestrator({"AX-BAT-03":bad},self.events.append,lambda *a:True)
  with self.assertRaises(ValueError): o.execute(context=self.ctx,skill_id="AX-BAT-03",asset_ref="b",input_data={})
 def test_input_must_be_mapping(self):
  with self.assertRaises(ValueError): self.o.execute(context=self.ctx,skill_id="AX-BAT-03",asset_ref="b",input_data="bad")
 def test_audit_scope_consistent(self):
  self.o.execute(context=self.ctx,skill_id="AX-BAT-03",asset_ref="b",input_data={}); self.assertEqual(self.events[0]["request_id"],self.events[1]["request_id"])
if __name__=="__main__": unittest.main()
