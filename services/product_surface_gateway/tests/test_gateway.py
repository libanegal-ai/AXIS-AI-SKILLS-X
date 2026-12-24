import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from gateway import ProductSurfaceGateway,SURFACES,SurfaceGatewayError
class SurfaceGatewayTests(unittest.TestCase):
 def setUp(self):
  self.calls=[];self.audit=[]
  self.g=ProductSurfaceGateway(adapters={s.backend_id:(lambda **kw:self.calls.append(kw) or {"ok":True}) for s in SURFACES},audit=lambda x:self.audit.append(x) or True)
  self.principal={"tenant_id":"tenant-a","actor_id":"actor-a","permissions":[s.permission for s in SURFACES]}
 def test_exactly_twelve_surfaces_and_adapters(self):
  self.assertEqual(len(self.g.catalogue()),12)
  for s in SURFACES:
   with self.subTest(surface=s.surface_id):
    self.assertTrue(self.g.read(surface_id=s.surface_id,principal=self.principal,query={})["data"]["ok"])
  self.assertEqual(len(self.calls),12);self.assertEqual(len(self.audit),12)
 def test_tenant_and_actor_are_bound_to_backend(self):
  self.g.read(surface_id="assets",principal=self.principal,query={"limit":5})
  self.assertEqual(self.calls[0]["tenant_id"],"tenant-a");self.assertEqual(self.calls[0]["actor_id"],"actor-a")
 def test_missing_permission_denied(self):
  with self.assertRaises(SurfaceGatewayError):self.g.read(surface_id="assets",principal={**self.principal,"permissions":[]},query={})
 def test_missing_backend_fails_closed(self):
  g=ProductSurfaceGateway(adapters={},audit=lambda x:True)
  with self.assertRaises(SurfaceGatewayError):g.read(surface_id="assets",principal=self.principal,query={})
 def test_unknown_surface_denied(self):
  with self.assertRaises(SurfaceGatewayError):self.g.read(surface_id="root",principal=self.principal,query={})
 def test_audit_failure_fails_closed(self):
  g=ProductSurfaceGateway(adapters={s.backend_id:(lambda **kw:{"ok":True}) for s in SURFACES},audit=lambda x:False)
  with self.assertRaises(SurfaceGatewayError):g.read(surface_id="assets",principal=self.principal,query={})
if __name__=="__main__":unittest.main()
