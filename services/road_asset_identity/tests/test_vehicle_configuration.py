import sys
import unittest
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
for p in ("services/secure-runtime/src", "services/identity/src", "services/road_asset_identity/src"):
    sys.path.insert(0, str(ROOT / p))

from oidc_context import AuthenticatedPrincipal
from security import ExecutionContext, PolicyDenied
from vehicle_configuration import VehicleConfigurationService, RoadIdentityError

TENANT, ACCOUNT = str(uuid.uuid4()), str(uuid.uuid4())

class Cursor:
    def __init__(self, conn): self.conn, self.row, self.rows = conn, None, []
    def execute(self, sql, args):
        self.conn.calls.append((sql, args))
        if sql.lstrip().startswith("INSERT INTO axis_road_configurations"):
            self.row = (args[2], args[4], "2026-12-23T00:00:00Z")
        elif "SELECT event_ref,event_type,occurred_at,details" in sql:
            self.rows = []
        elif "RETURNING event_ref,event_type,occurred_at,created_at" in sql:
            self.row = (args[3], args[4], args[5], "2026-12-23T00:00:00Z")
        else: self.row = (1,)
    def fetchone(self): r,self.row=self.row,None; return r
    def fetchall(self): r,self.rows=self.rows,[]; return r
    def close(self): pass
class Conn:
    def __init__(self): self.calls=[]
    def cursor(self): return Cursor(self)
class Tx:
    def __init__(self,c): self.c=c
    def __enter__(self): return self.c
    def __exit__(self,*a): return False

class VehicleConfigurationTests(unittest.TestCase):
    def setUp(self):
        self.conn=Conn(); self.audit=[]
        permissions=("road.asset.configure","road.component.lifecycle","road.component.read")
        self.principal=AuthenticatedPrincipal(
            ACCOUNT,TENANT,
            ExecutionContext(TENANT,ACCOUNT,"req-1","corr-1",("road:*",),("internal",),"test"),
            ("tenant:operator",),permissions,1766448000,True)
        self.svc=VehicleConfigurationService(
            transaction_for_tenant=lambda t: Tx(self.conn),
            audit_append=lambda c,t,a,e:self.audit.append((t,a,e)))

    def test_valid_configuration_is_stored_and_audited(self):
        out=self.svc.record_configuration(principal=self.principal,now=1766448000,
            asset_ref="veh-1",configuration_ref="cfg-1",
            configuration={"powertrain":"battery_electric","battery_capacity_kwh":72.5,"battery_chemistry":"LFP"},
            provenance={"source":"owner_declaration"})
        self.assertEqual(out["verification_state"],"NOT_VERIFIED")
        self.assertEqual(self.audit[0][2]["event_type"],"road.vehicle.configuration_recorded")

    def test_unknown_configuration_field_rejected(self):
        with self.assertRaises(RoadIdentityError):
            self.svc.record_configuration(principal=self.principal,now=1766448000,
                asset_ref="veh-1",configuration_ref="cfg-2",
                configuration={"secret_unreviewed_field":"x"},provenance={})
        self.assertEqual(self.conn.calls,[])

    def test_invalid_powertrain_rejected(self):
        with self.assertRaises(RoadIdentityError):
            self.svc.record_configuration(principal=self.principal,now=1766448000,
                asset_ref="veh-1",configuration_ref="cfg-3",
                configuration={"powertrain":"nuclear"},provenance={})

    def test_lifecycle_event_append_only_and_audited(self):
        out=self.svc.record_component_event(principal=self.principal,now=1766448000,
            asset_ref="veh-1",component_ref="battery-1",event_ref="evt-1",
            event_type="replaced",occurred_at="2026-12-23T10:00:00Z",
            details={"reason":"scheduled_service"},provenance={"source":"workshop"})
        self.assertEqual(out["event_type"],"replaced")
        self.assertEqual(self.audit[0][2]["event_type"],"road.component.lifecycle_recorded")

    def test_timezone_required(self):
        with self.assertRaises(RoadIdentityError):
            self.svc.record_component_event(principal=self.principal,now=1766448000,
                asset_ref="veh-1",component_ref="battery-1",event_ref="evt-2",
                event_type="installed",occurred_at="2026-12-23T10:00:00",
                details={},provenance={})
        self.assertEqual(self.conn.calls,[])

    def test_missing_permission_denied(self):
        p=AuthenticatedPrincipal(ACCOUNT,TENANT,self.principal.context,
            ("tenant:viewer",),("road.component.read",),1766448000,True)
        with self.assertRaises(PolicyDenied):
            self.svc.record_component_event(principal=p,now=1766448000,
                asset_ref="veh-1",component_ref="battery-1",event_ref="evt-3",
                event_type="installed",occurred_at="2026-12-23T10:00:00Z",
                details={},provenance={})
        self.assertEqual(self.conn.calls,[])

if __name__=="__main__": unittest.main()
