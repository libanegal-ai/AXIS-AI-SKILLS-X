import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from production_config import OIDCProductionConfig,OIDCConfigurationError
class OIDCProductionConfigTests(unittest.TestCase):
 def test_valid_https_config(self):
  c=OIDCProductionConfig.from_mapping({"issuer":"https://id.example/tenant","jwks_url":"https://id.example/keys","audience":"axis-api"})
  self.assertEqual(c.allowed_algorithms,("RS256",))
 def test_http_rejected(self):
  with self.assertRaises(OIDCConfigurationError):OIDCProductionConfig.from_mapping({"issuer":"http://id.example","jwks_url":"https://id.example/keys","audience":"axis-api"})
 def test_credential_url_rejected(self):
  with self.assertRaises(OIDCConfigurationError):OIDCProductionConfig.from_mapping({"issuer":"https://user:pass@id.example","jwks_url":"https://id.example/keys","audience":"axis-api"})
 def test_wrong_algorithm_rejected(self):
  with self.assertRaises(OIDCConfigurationError):OIDCProductionConfig.from_mapping({"issuer":"https://id.example","jwks_url":"https://id.example/keys","audience":"axis-api","allowed_algorithms":["none"]})
 def test_audience_required(self):
  with self.assertRaises(OIDCConfigurationError):OIDCProductionConfig.from_mapping({"issuer":"https://id.example","jwks_url":"https://id.example/keys","audience":""})
if __name__=="__main__":unittest.main()
