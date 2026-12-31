"""Verify the exact deployed artifact, not just a 200 response. Read-only."""
import argparse, json, hashlib, time, urllib.request
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('base');p.add_argument('status',type=Path);a=p.parse_args()
expect=json.loads(a.status.read_text());a.base=a.base.rstrip('/')+'/'
if not a.base.startswith('https://lucio911.github.io/civilpaper-phase0/'):
 raise SystemExit('Unexpected destination; only dedicated project Pages URL is approved')
for i in range(6):
 try:
  with urllib.request.urlopen(a.base.rstrip('/')+'/index.html?v='+expect['sha256'][:12],timeout=25) as r:
   assert r.status==200
   body=r.read()
  assert hashlib.sha256(body).hexdigest()==expect['sha256']
  with urllib.request.urlopen(a.base.rstrip('/')+'/status.json?v='+expect['sha256'][:12],timeout=25) as r:public=json.load(r)
  assert public==expect
  allowed={"push-setup.html","push-setup.js","push-sw.js","manifest.webmanifest","icon-192.png","icon-512.png"}
  assert set(expect.get("assets",{}))<=allowed
  for asset,digest in expect.get("assets",{}).items():
   with urllib.request.urlopen(a.base+asset+"?v="+digest[:12],timeout=25) as r: assert hashlib.sha256(r.read()).hexdigest()==digest
  print('Public HTML and status match expected SHA-256:',expect['sha256']);break
 except Exception:
  if i==5:raise
  time.sleep(10)
