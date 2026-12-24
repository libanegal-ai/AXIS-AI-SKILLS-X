import sys, unittest, uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
for p in ["services/secure-runtime/src","services/identity/src","services/road_cameras/src"]:
    sys.path.insert(0,str(ROOT/p))
from oidc_context import AuthenticatedPrincipal
from security import ExecutionContext, PolicyDenied
from engine import RoadsideCameraOperationsEngine, CameraOperationsError
TENANT=str(uuid.uuid4()); ACCOUNT=str(uuid.uuid4()); NOW=1766448000

class CameraOperationsTests(unittest.TestCase):
    def setUp(self):
        self.principal=AuthenticatedPrincipal(ACCOUNT,TENANT,
            ExecutionContext(TENANT,ACCOUNT,"req","corr",("road:*",),("internal",),"test"),
            ("tenant:operator",),("road.cameras.asset.assess",),NOW,True)
        self.engine=RoadsideCameraOperationsEngine()
        self.args={"principal":self.principal,"now":NOW,"camera_ref":"cam-1",
            "operator_ref":"operator-1","jurisdiction_ref":"jurisdiction-1",
            "lawful_authority_ref":"authority-document-1","purpose":"traffic_flow_monitoring",
            "privacy_review_ref":"privacy-review-1","retention_days":30,
            "health_status":"online","feed_status":"available",
            "observed_at_utc":"2026-12-23T10:00:00Z","source_ref":"asset-inventory-1"}
    def assess(self, **kwargs):
        args={**self.args,**kwargs}
        return self.engine.assess_asset(**args)
    def test_authorised_metadata_assessment(self):
        out=self.assess()
        self.assertEqual(out["review_state"],"human_review_required")
        self.assertFalse(out["raw_video_processed"])
    def test_offline_camera_requires_maintenance_review(self):
        self.assertEqual(self.assess(health_status="offline",feed_status="unavailable")["review_state"],
                         "maintenance_or_connectivity_review")
    def test_rejects_video_payload(self):
        with self.assertRaises(CameraOperationsError): self.assess(raw_video_included=True)
    def test_rejects_biometrics(self):
        with self.assertRaises(CameraOperationsError): self.assess(biometric_processing_enabled=True)
    def test_rejects_person_tracking(self):
        with self.assertRaises(CameraOperationsError): self.assess(person_tracking_enabled=True)
    def test_rejects_unapproved_purpose(self):
        with self.assertRaises(CameraOperationsError): self.assess(purpose="person_tracking")
    def test_retention_is_bounded(self):
        with self.assertRaises(CameraOperationsError): self.assess(retention_days=365)
    def test_rejects_naive_timestamp(self):
        with self.assertRaises(CameraOperationsError):
            self.assess(observed_at_utc="2026-12-23T10:00:00")
    def test_rejects_conflicting_feed_and_health(self):
        with self.assertRaises(CameraOperationsError):
            self.assess(health_status="offline",feed_status="available")
    def test_permission_denied(self):
        denied=AuthenticatedPrincipal(ACCOUNT,TENANT,
            ExecutionContext(TENANT,ACCOUNT,"req","corr",("road:*",),("internal",),"test"),
            ("tenant:operator",),(),NOW,True)
        with self.assertRaises(PolicyDenied): self.assess(principal=denied)
    def test_rejects_cross_tenant_context(self):
        other=str(uuid.uuid4())
        principal=AuthenticatedPrincipal(ACCOUNT,other,
            ExecutionContext(TENANT,ACCOUNT,"req","corr",("road:*",),("internal",),"test"),
            ("tenant:operator",),("road.cameras.asset.assess",),NOW,True)
        with self.assertRaises(CameraOperationsError): self.assess(principal=principal)

if __name__=="__main__": unittest.main()
