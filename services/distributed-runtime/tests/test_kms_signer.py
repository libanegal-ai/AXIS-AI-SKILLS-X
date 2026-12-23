import base64,hashlib,hmac,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services"/"distributed-runtime"/"src"))
from kms_signer import KmsEnvelopeSigner
class FakeKms:
 def __init__(self): self.sign_calls=[]; self.verify_calls=[]
 def sign(self,**kw):
  self.sign_calls.append(kw); return {"Signature":hmac.new(kw["KeyId"].encode(),kw["Message"],hashlib.sha256).digest()}
 def verify(self,**kw):
  self.verify_calls.append(kw); expected=hmac.new(kw["KeyId"].encode(),kw["Message"],hashlib.sha256).digest()
  return {"SignatureValid":hmac.compare_digest(expected,kw["Signature"])}
class KmsSignerTests(unittest.TestCase):
 def setUp(self): self.kms=FakeKms(); self.signer=KmsEnvelopeSigner(self.kms,key_id="arn:aws:kms:region:acct:key/new")
 def test_sign_uses_digest_and_algorithm(self):
  sig=self.signer.sign(b"axis"); self.assertTrue(sig.startswith("axis-kms-v1:"))
  self.assertEqual(self.kms.sign_calls[0]["Message"],hashlib.sha256(b"axis").digest())
  self.assertEqual(self.kms.sign_calls[0]["MessageType"],"DIGEST")
  self.assertEqual(self.kms.sign_calls[0]["SigningAlgorithm"],"ECDSA_SHA_256")
 def test_valid_signature(self):
  sig=self.signer.sign(b"payload"); self.assertTrue(self.signer.verify(b"payload",sig))
 def test_tampering_fails(self):
  sig=self.signer.sign(b"payload"); self.assertFalse(self.signer.verify(b"changed",sig))
 def test_unknown_key_fails_closed(self):
  sig=self.signer.sign(b"payload"); parts=sig.split(":",2)
  unknown=base64.urlsafe_b64encode(b"unknown").decode().rstrip("=")
  self.assertFalse(self.signer.verify(b"payload",parts[0]+":"+unknown+":"+parts[2]))
 def test_retained_key_rotation(self):
  old="arn:aws:kms:region:acct:key/old"
  raw=hmac.new(old.encode(),hashlib.sha256(b"payload").digest(),hashlib.sha256).digest()
  old_token=base64.urlsafe_b64encode(old.encode()).decode().rstrip("=")
  sig="axis-kms-v1:"+old_token+":"+base64.urlsafe_b64encode(raw).decode().rstrip("=")
  rotated=KmsEnvelopeSigner(self.kms,key_id="new",verify_keys={old:old})
  self.assertTrue(rotated.verify(b"payload",sig)); self.assertEqual(rotated.active_key_id,"new")
 def test_malformed_signature_fails_closed(self): self.assertFalse(self.signer.verify(b"x","bad"))
 def test_kms_error_fails_closed(self):
  class Broken(FakeKms):
   def verify(self,**kw): raise RuntimeError("sensitive")
  signer=KmsEnvelopeSigner(Broken(),key_id="kms-key")
  self.assertFalse(signer.verify(b"x",signer.sign(b"x")))
 def test_bad_key_rejected(self):
  with self.assertRaises(ValueError): KmsEnvelopeSigner(self.kms,key_id="")
 def test_non_bytes_rejected(self):
  with self.assertRaises(TypeError): self.signer.sign("x")
if __name__=="__main__": unittest.main()
