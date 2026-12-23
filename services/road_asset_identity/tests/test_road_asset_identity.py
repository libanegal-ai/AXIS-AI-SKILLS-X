import sys
import unittest
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "services" / "secure-runtime" / "src"))
sys.path.insert(0, str(ROOT / "services" / "identity" / "src"))
sys.path.insert(0, str(ROOT / "services" / "road_asset_identity" / "src"))

from authorization import AuthorizationRequest
from oidc_context import AuthenticatedPrincipal
from security import ExecutionContext, PolicyDenied
from road_asset_identity import RoadAssetIdentityService, RoadIdentityError

TENANT = str(uuid.uuid4())
ACCOUNT = str(uuid.uuid4())

class Cursor:
    def __init__(self, conn):
        self.conn = conn
        self.row = None
    def execute(self, sql, args):
        self.conn.calls.append((sql, args))
        if sql.lstrip().startswith("INSERT INTO axis_road_assets"):
            self.row = (args[1], args[4], "2026-12-23T00:00:00Z")
        elif sql.lstrip().startswith("INSERT INTO axis_road_configurations"):
            self.row = (args[2], args[4], "2026-12-23T00:00:00Z")
        elif sql.lstrip().startswith("INSERT INTO axis_road_components"):
            self.row = (args[2], args[6], "2026-12-23T00:00:00Z")
        elif "SELECT asset_ref, asset_type, identity_record, record_sha256, created_at" in sql:
            self.row = ("vehicle-001", "passenger_vehicle", {"manufacturer": "Example"}, "a" * 64, "2026-12-23T00:00:00Z")
        else:
            self.row = (1,)
    def fetchone(self):
        row, self.row = self.row, None
        return row
    def close(self):
        pass

class Connection:
    def __init__(self):
        self.calls = []
    def cursor(self):
        return Cursor(self)

class Transaction:
    def __init__(self, conn):
        self.conn = conn
    def __enter__(self):
        return self.conn
    def __exit__(self, exc_type, exc, tb):
        return False

class RoadIdentityTests(unittest.TestCase):
    def setUp(self):
        self.conn = Connection()
        self.audit = []
        self.permissions = (
            "road.asset.register", "road.asset.read", "road.asset.configure",
            "road.component.register",
        )
        self.principal = AuthenticatedPrincipal(
            ACCOUNT, TENANT,
            ExecutionContext(TENANT, ACCOUNT, "req-1", "corr-1", ("road:*",), ("internal",), "test"),
            ("tenant:operator",), self.permissions, 1766448000, True,
        )
        self.service = RoadAssetIdentityService(
            transaction_for_tenant=lambda tenant: Transaction(self.conn),
            audit_append=lambda conn, tenant, actor, event: self.audit.append((tenant, actor, event)),
        )

    def test_register_asset_is_tenant_scoped_and_audited(self):
        out = self.service.register_asset(
            principal=self.principal, now=1766448000, asset_ref="vehicle-001",
            asset_type="passenger_vehicle", manufacturer="Example", model="Model A",
            identifiers={"vin_ref": "restricted-reference"}, provenance={"source": "customer-supplied"},
        )
        self.assertEqual(out["identity_state"], "SUPPLIED_UNVERIFIED")
        sql, args = self.conn.calls[0]
        self.assertIn("tenant_id", sql)
        self.assertEqual(args[0], TENANT)
        self.assertEqual(len(self.audit), 1)

    def test_read_uses_principal_tenant(self):
        self.service.get_asset(principal=self.principal, now=1766448000, asset_ref="vehicle-001")
        self.assertEqual(self.conn.calls[0][1], (TENANT, "vehicle-001"))
        out = self.service.get_asset(principal=self.principal, now=1766448000, asset_ref="vehicle-001")
        self.assertEqual(out["asset_type"], "passenger_vehicle")
        self.assertEqual(out["identity_state"], "SUPPLIED_UNVERIFIED")

    def test_configuration_snapshot_is_append_only_and_audited(self):
        self.service.add_configuration_snapshot(
            principal=self.principal, now=1766448000, asset_ref="vehicle-001",
            configuration_ref="config-v1", configuration={"powertrain": "hybrid"},
            provenance={"source": "declared"},
        )
        self.assertIn("INSERT INTO axis_road_configurations", self.conn.calls[-1][0])
        self.assertEqual(self.audit[-1][2]["event_type"], "road.asset.configuration_recorded")

    def test_component_registration_is_tenant_scoped(self):
        out = self.service.register_component(
            principal=self.principal, now=1766448000, asset_ref="vehicle-001",
            component_ref="component-001", component_type="traction-battery",
            lifecycle_state="installed", provenance={"source": "workshop"},
        )
        self.assertEqual(out["identity_state"], "SUPPLIED_UNVERIFIED")
        self.assertEqual(self.conn.calls[-1][1][0], TENANT)

    def test_missing_permission_denied_before_database_access(self):
        p = AuthenticatedPrincipal(
            ACCOUNT, TENANT, self.principal.context, ("tenant:viewer",),
            ("road.asset.read",), 1766448000, True,
        )
        with self.assertRaises(PolicyDenied):
            self.service.register_asset(principal=p, now=1766448000,
                asset_ref="vehicle-002", asset_type="passenger_vehicle")
        self.assertEqual(self.conn.calls, [])

    def test_cross_tenant_context_cannot_be_selected_by_payload(self):
        self.service.get_asset(principal=self.principal, now=1766448000, asset_ref="vehicle-002")
        self.assertEqual(self.conn.calls[0][1][0], TENANT)

    def test_invalid_asset_type_rejected(self):
        with self.assertRaises(RoadIdentityError):
            self.service.register_asset(principal=self.principal, now=1766448000,
                asset_ref="vehicle-003", asset_type="aircraft")
        self.assertEqual(self.conn.calls, [])

    def test_non_finite_configuration_rejected(self):
        with self.assertRaises(RoadIdentityError):
            self.service.add_configuration_snapshot(principal=self.principal, now=1766448000,
                asset_ref="vehicle-001", configuration_ref="config-bad",
                configuration={"temperature": float("nan")}, provenance={})
        self.assertEqual(self.conn.calls, [])

if __name__ == "__main__":
    unittest.main()
