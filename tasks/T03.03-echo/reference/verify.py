"""Read-only clean rebuild and replay. Trusted reference engineering environment only."""
import json,hashlib,os,base64,tempfile,subprocess as sp
from pathlib import Path
from build import build,D

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for record in ['hardware/baseline.sha256','manifest.sha256']:
 f=D/record
 if f.exists():
  for row in f.read_text(encoding='utf8').splitlines():
   digest,name=row.split('  ',1);assert sha(f.parent/name)==digest,name
for line in (D/'evidence/candidate1/lock.txt').read_text().splitlines():
 digest,name=line.split();p=next(p/name for p in [D/'firmware/src',D/'runtime',D/'test'] if (p/name).exists());assert sha(p)==digest.lower(),name
with tempfile.TemporaryDirectory() as t:
 d=Path(t);exe=d/'host.exe';out=d/'core.wasm';build(str(out));assert sha(out)==sha(D/'runtime/echo.wasm'),'WASM byte mismatch: check Zig version'
 assert base64.b64encode(out.read_bytes()) in (D/'review/Echo.html').read_bytes()
 sp.run(['g++','-std=c++17','-O2','-DNATIVE','runtime/bridge.cpp','-o',str(exe)],check=True)
 for name,args in [('native',[]),('coarse',['--coarse'])]:
  env=dict(os.environ,NATIVE=str(exe) if name=='native' else '',ECHO_WASM=str(out),OUT=str(d/name))
  sp.run(['node','test/grade.cjs',*args],env=env,check=True)
  assert (d/name/'results.csv').read_bytes()==(D/'evidence/run1/results.csv').read_bytes()
  ref=D/'evidence'/('run1' if name=='native' else 'coarse')
  for f in ['traces.json','summary.json']:assert json.loads((d/name/f).read_bytes())==json.loads((ref/f).read_bytes()),name+' '+f
print('PASS: locked files, hardware, WASM rebuild + embedded image, two independent trace replays')
