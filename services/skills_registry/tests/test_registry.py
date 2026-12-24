import json, sys, unittest, uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
for p in ["services/secure-runtime/src","services/identity/src","services/skills_registry/src"]:
    sys.path.insert(0,str(ROOT/p))
from oidc_context import AuthenticatedPrincipal
from security import ExecutionContext, PolicyDenied
from manifest_validator import SkillManifestValidator, ManifestValidationError
from postgres_registry import PostgresSkillRegistry, SkillRegistryError

SCHEMA=json.loads((ROOT/"standards/skill-manifest/skill-manifest.schema.json").read_text())
TENANT=str(uuid.uuid4()); ACTOR=str(uuid.uuid4()); NOW=1766448000
def manifest():
    return {"manifestVersion":"1.0.0","skill":{"id":"axis.road.vehicle-report","name":"Vehicle Report","version":"0.1.0","summary":"Creates a structured vehicle report.","domain":"road_electric_mobility","category":"reporting"},
    "publisher":{"publisherId":"axis-ledger-lab","name":"Axis Ledger Lab"},
    "interfaces":{"inputSchema":{"type":"object"},"outputSchema":{"type":"object"}},
    "execution":{"mode":"request_response","timeoutSeconds":30,"idempotency":True,"networkAccess":False},
    "permissions":{"scopes":[],"dataClasses":["internal"],"tenantIsolationRequired":True},
    "risk":{"classification":"low","humanApprovalRequired":True,"safetyImpact":"none_declared","knownLimitations":["No safety or compliance certification."]},
    "licensing":{"spdxExpression":"LicenseRef-AXIS-Internal","commercialUseAllowed":False,"thirdPartyMaterialsReviewed":True},
    "lifecycle":{"status":"draft","createdAt":"2026-12-23T00:00:00Z"}}
class FakeCursor:
    def __init__(self, db): self.db=db; self.row=None
    def execute(self, sql, params):
        if sql.lstrip().startswith("INSERT"):
            key=(params[0],params[1],params[2])
            if key not in self.db.rows:
                self.db.rows[key]=(params[5],params[6],params[7],params[8]); self.row=(params[1],)
            else: self.row=None
        elif sql.lstrip().startswith("SELECT"):
            self.row=self.db.rows.get((params[0],params[1],params[2]))
    def fetchone(self): return self.row
    def close(self): pass
class FakeConnection:
    def __init__(self,db): self.db=db
    def cursor(self): return FakeCursor(self.db)
class FakeDB:
    def __init__(self): self.rows={}
    def tx(self, tenant): return self
    def __enter__(self): return FakeConnection(self)
    def __exit__(self,*args): return False
class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.validator=SkillManifestValidator(SCHEMA)
        self.db=FakeDB(); self.audit_events=[]
        self.registry=PostgresSkillRegistry(validator=self.validator,transaction_for_tenant=self.db.tx,
            audit_append=lambda conn,tenant,actor,event:self.audit_events.append(event))
        self.principal=AuthenticatedPrincipal(ACTOR,TENANT,ExecutionContext(TENANT,ACTOR,"req","corr",("skills:*",),("internal",),"test"),
            ("tenant:operator",),("skills.registry.write",),NOW,True)
    def register(self,m=None,principal=None,sha="a"*64,commit="b"*40):
        return self.registry.register_version(principal=principal or self.principal,now=NOW,
            manifest=m or manifest(),package_sha256=sha,source_commit=commit)
    def test_tenant_scoped_registry_read_returns_execution_record(self):
        class Cursor:
            def execute(self, sql, params):
                self.params = params
                self.row = (TENANT, "axis.road.vehicle-report", "0.1.0",
                    json.dumps(manifest()), "a"*64, "b"*64, "c"*40, "approved_for_testing")
            def fetchone(self): return self.row
            def close(self): pass
        class Connection:
            def cursor(self): return Cursor()
        class Transaction:
            def __enter__(self): return Connection()
            def __exit__(self, *args): return False
        registry = PostgresSkillRegistry(validator=self.validator,
            transaction_for_tenant=lambda tenant: Transaction(), audit_append=lambda *a: None)
        record = registry.get_version(tenant_id=TENANT,
            skill_id="axis.road.vehicle-report", skill_version="0.1.0")
        self.assertEqual(record["tenant_id"], TENANT)
        self.assertEqual(record["lifecycle_status"], "approved_for_testing")
        self.assertEqual(record["package_sha256"], "b"*64)
        self.assertEqual(record["manifest"]["skill"]["id"], "axis.road.vehicle-report")

    def test_registry_read_rejects_invalid_tenant(self):
        with self.assertRaisesRegex(SkillRegistryError, "tenant_id must be a UUID"):
            self.registry.get_version(tenant_id="not-a-uuid",
                skill_id="axis.road.vehicle-report", skill_version="0.1.0")

    def test_valid_manifest_passes_canonical_schema(self):
        self.assertTrue(self.validator.validate(manifest())["valid"])
    def test_missing_required_property_rejected(self):
        m=manifest(); del m["skill"]["id"]
        with self.assertRaises(ManifestValidationError): self.validator.validate(m)
    def test_unknown_manifest_property_rejected(self):
        m=manifest(); m["unapprovedField"]="x"
        with self.assertRaises(ManifestValidationError): self.validator.validate(m)
    def test_bad_semver_rejected(self):
        m=manifest(); m["skill"]["version"]="v1"
        with self.assertRaises(ManifestValidationError): self.validator.validate(m)
    def test_network_requires_declared_endpoints(self):
        m=manifest(); m["execution"]["networkAccess"]=True
        with self.assertRaises(ManifestValidationError): self.validator.validate(m)
    def test_published_status_blocked(self):
        m=manifest(); m["lifecycle"]["status"]="published"
        with self.assertRaises(ManifestValidationError): self.validator.validate(m)
    def test_registration_records_audit_and_digest(self):
        out=self.register()
        self.assertTrue(out["registered"]); self.assertFalse(out["idempotent_replay"])
        self.assertEqual(len(self.audit_events),1); self.assertEqual(len(out["manifest_sha256"]),64)
    def test_exact_replay_is_idempotent(self):
        self.register(); out=self.register()
        self.assertTrue(out["idempotent_replay"]); self.assertEqual(len(self.audit_events),1)
    def test_immutable_version_rejects_changed_artifact(self):
        self.register()
        with self.assertRaises(SkillRegistryError): self.register(sha="c"*64)
    def test_permission_denied(self):
        denied=AuthenticatedPrincipal(ACTOR,TENANT,self.principal.context,("tenant:operator",),(),NOW,True)
        with self.assertRaises(PolicyDenied): self.register(principal=denied)
    def test_principal_context_mismatch_rejected(self):
        bad=AuthenticatedPrincipal(ACTOR,TENANT,ExecutionContext(str(uuid.uuid4()),ACTOR,"req","corr",("skills:*",),("internal",),"test"),
            ("tenant:operator",),("skills.registry.write",),NOW,True)
        with self.assertRaises(SkillRegistryError): self.register(principal=bad)
    def test_published_cannot_be_registered(self):
        m=manifest(); m["lifecycle"]["status"]="deprecated"
        with self.assertRaises(SkillRegistryError): self.register(m=m)
if __name__=="__main__": unittest.main()
