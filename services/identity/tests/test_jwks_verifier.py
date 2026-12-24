import sys,unittest,base64,json,time
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric import rsa,padding
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.serialization import Encoding,PublicFormat
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"services"/"secure-runtime"/"src"))
sys.path.insert(0,str(ROOT/"services"/"identity"/"src"))
from jwks_verifier import RS256JWKSVerifier,JWKSVerificationError

def b64(v):return base64.urlsafe_b64encode(v).decode().rstrip("=")
def segment(v):return b64(json.dumps(v,separators=(",",":")).encode())
def jwk(key,kid="k1"):
 n=key.public_key().public_numbers()
 return {"kty":"RSA","use":"sig","alg":"RS256","kid":kid,
  "n":b64(n.n.to_bytes((n.n.bit_length()+7)//8,"big")),
  "e":b64(n.e.to_bytes((n.e.bit_length()+7)//8,"big"))}
def token(key,header=None,claims=None):
 h=segment(header or {"alg":"RS256","kid":"k1","typ":"at+jwt"})
 p=segment(claims or {"iss":"https://issuer.invalid","sub":"s","exp":2000,"iat":1000})
 msg=(h+"."+p).encode()
 sig=key.sign(msg,padding.PKCS1v15(),hashes.SHA256())
 return h+"."+p+"."+b64(sig)

class JWKSVerifierTests(unittest.TestCase):
 def setUp(self):
  self.key=rsa.generate_private_key(public_exponent=65537,key_size=2048);self.now=1000
  self.doc={"keys":[jwk(self.key)]};self.fetches=[]
  self.fetch=lambda uri:(self.fetches.append(uri) or self.doc)
  self.verifier=RS256JWKSVerifier(jwks_uri="https://issuer.invalid/jwks",fetch_json=self.fetch,
   cache_ttl_seconds=30,clock=lambda:self.now)
 def test_valid_rs256_signature_and_claims(self):
  claims=self.verifier(token(self.key),("RS256",));self.assertEqual(claims["sub"],"s")
 def test_cached_jwks_reused(self):
  self.verifier(token(self.key),("RS256",));self.verifier(token(self.key),("RS256",));self.assertEqual(len(self.fetches),1)
 def test_unknown_kid_forces_one_rotation_refresh(self):
  other=rsa.generate_private_key(public_exponent=65537,key_size=2048)
  self.doc={"keys":[jwk(other,"k2")]}
  with self.assertRaises(JWKSVerificationError):self.verifier(token(self.key),("RS256",))
  self.assertEqual(len(self.fetches),2)
 def test_invalid_signature_rejected(self):
  other=rsa.generate_private_key(public_exponent=65537,key_size=2048)
  with self.assertRaises(JWKSVerificationError):self.verifier(token(other),("RS256",))
 def test_algorithm_confusion_rejected(self):
  with self.assertRaises(JWKSVerificationError):self.verifier(token(self.key,{"alg":"none","kid":"k1"}),("RS256",))
 def test_wrong_token_type_rejected(self):
  with self.assertRaises(JWKSVerificationError):self.verifier(token(self.key,{"alg":"RS256","kid":"k1","typ":"id+jwt"}),("RS256",))
 def test_weak_rsa_key_rejected(self):
  small=rsa.generate_private_key(public_exponent=65537,key_size=1024)
  self.doc={"keys":[jwk(small)]}
  with self.assertRaises(JWKSVerificationError):self.verifier(token(small),("RS256",))
 def test_duplicate_kid_rejected(self):
  self.doc={"keys":[jwk(self.key),jwk(self.key)]}
  with self.assertRaises(JWKSVerificationError):self.verifier(token(self.key),("RS256",))
 def test_https_uri_required(self):
  with self.assertRaises(ValueError):RS256JWKSVerifier(jwks_uri="http://bad",fetch_json=self.fetch)
 def test_jwks_expiry_refetch(self):
  self.verifier(token(self.key),("RS256",));self.now+=31
  self.verifier(token(self.key),("RS256",));self.assertEqual(len(self.fetches),2)
if __name__=="__main__":unittest.main()
