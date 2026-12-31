"""Copy immutable public Web Push assets and generate deterministic brand icons."""
import hashlib,struct,zlib
from pathlib import Path
FILES=('push-setup.html','push-setup.js','push-sw.js','manifest.webmanifest')
def png(n):
 # White C on a solid CivilPaper teal field. Central mark fits safe maskable area.
 raw=bytearray()
 for y in range(n):
  raw.append(0)
  for x in range(n):
   u=(x+.5)/n-.5;v=(y+.5)/n-.5;r=(u*u+v*v)**.5
   white=(.16<r<.26 and not(u>0 and abs(v)<.105)) or (.22<u<.30 and .15<v<.23)
   raw.extend((255,255,255) if white else (23,102,93))
 def chunk(t,b):return struct.pack('!I',len(b))+t+b+struct.pack('!I',zlib.crc32(t+b)&0xffffffff)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('!IIBBBBB',n,n,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b'')
def build_assets(web,out):
 items={p:(web/p).read_bytes() for p in FILES};items.update({f'icon-{n}.png':png(n) for n in (192,512)})
 for p,b in items.items():(out/p).write_bytes(b)
 return {p:hashlib.sha256(b).hexdigest() for p,b in items.items()}
