import json,tempfile,hashlib,unittest
from pathlib import Path
import civilpaper as c
class PushAssets(unittest.TestCase):
 def test_verified_public_assets(self):
  with tempfile.TemporaryDirectory() as d:
   out=Path(d); m=c.build(c.seed({},None),out)
   self.assertEqual(set(m['assets']),{'push-setup.html','push-setup.js','push-sw.js','manifest.webmanifest','icon-192.png','icon-512.png'})
   for p,h in m['assets'].items():self.assertEqual(hashlib.sha256((out/p).read_bytes()).hexdigest(),h)
   self.assertEqual(json.loads((out/'manifest.webmanifest').read_text())['scope'],'./')
   self.assertIn('push-setup.html',(out/'index.html').read_text())
 def test_no_secret_literal_in_public_bundle(self):
  with tempfile.TemporaryDirectory() as d:
   from unittest.mock import patch
   import os
   with patch.dict(os.environ,{'WEB_PUSH_CONFIG':'PRIVATE-TEST-SENTINEL'},clear=False):
    out=Path(d);c.build(c.seed({},None),out)
   for p in out.glob('*'):self.assertNotIn(b'PRIVATE-TEST-SENTINEL',p.read_bytes())
