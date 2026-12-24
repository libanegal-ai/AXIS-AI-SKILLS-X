import sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services"/"secure-runtime"/"src"))
sys.path.insert(0,str(ROOT/"services"/"identity"/"src"))
from kms_key_provider import KMSHMACKeyProvider
from security import PolicyDenied

class KMSKeyProviderTests(unittest.TestCase):
 def test_resolves_active_key_without_caching(self):
  current={"key_id":"axis-v1","status":"ACTIVE"};lookups=[]
  p=KMSHMACKeyProvider(active_key_lookup=lambda:current,
   key_material_lookup=lambda kid:(lookups.append(kid) or {"status":"ACTIVE","secret":b"a"*32}))
  self.assertEqual(p(),("axis-v1",b"a"*32))
  current.update(key_id="axis-v2")
  self.assertEqual(p(),("axis-v2",b"a"*32))
  self.assertEqual(lookups,["axis-v1","axis-v2"])
 def test_rejects_revoked_or_decrypt_only_key_for_signing(self):
  p=KMSHMACKeyProvider(active_key_lookup=lambda:{"key_id":"axis-v1","status":"ACTIVE"},
   key_material_lookup=lambda _:{"status":"DECRYPT_ONLY","secret":b"a"*32})
  with self.assertRaises(PolicyDenied):p()
 def test_rejects_missing_active_key(self):
  p=KMSHMACKeyProvider(active_key_lookup=lambda:{"key_id":"axis-v1","status":"DISABLED"},
   key_material_lookup=lambda _:{"status":"ACTIVE","secret":b"a"*32})
  with self.assertRaises(PolicyDenied):p()
 def test_rejects_weak_material(self):
  p=KMSHMACKeyProvider(active_key_lookup=lambda:{"key_id":"axis-v1","status":"ACTIVE"},
   key_material_lookup=lambda _:{"status":"ACTIVE","secret":b"short"})
  with self.assertRaises(PolicyDenied):p()
 def test_fails_closed_on_provider_exception(self):
  def broken():raise RuntimeError("secret backend unavailable")
  p=KMSHMACKeyProvider(active_key_lookup=broken,key_material_lookup=lambda _:None)
  with self.assertRaises(PolicyDenied):p()
if __name__=="__main__":unittest.main()
