"""Review server artifacts before assessing v2. Output telemetry contains no access credentials."""
import hashlib,os,subprocess as sp,json,tarfile,math
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;os.chdir(D);E=D/'evidence';T=Path('/opt/vrz-sandbox/tools')
read=lambda p:json.loads(Path(p).read_bytes())
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=read(E/'summaryA8.json');b=read(E/'summaryB8.json');f=read(E/'summaryB4.json');assert a==b and len(a)==13
for p in ['test/geometry.json','test/linked.json','test/mechanics.json','test/pins.json','test/rated.json','cad/harness.json','cad/wirelist.csv']:
 assert sha('A/'+p)==sha('B/'+p),p
assert read('A/results.json')['assembly_core']==read('B/results.json')['assembly_core']
assert read('A/results.json')['blocked_control']['clear']==3
assert (D/'A/ok').exists() and (D/'B/ok').exists()
log={'trace_hashes':{},'step_halving':{},'repeat_cxx':[]}
for x in a:
 n=x['case'];aa=E/'jointA'/n;bb=E/'jointB'/n;assert sha(aa/'trace.csv')==sha(bb/'trace.csv');log['trace_hashes'][n]=sha(aa/'trace.csv')
 with np.load(bb/'raw.npz') as q:
  original=np.loadtxt(bb/'trace.csv',delimiter=',',skiprows=1);replay=np.loadtxt('repeat/'+n+'.out',dtype=int)
  assert np.array_equal(replay[:,11:].flatten(),q['pcm']);assert np.array_equal(replay[:,1:11],original[:,8:18]);log['repeat_cxx'].append(n)
for x in f:
 n=x['case'];y=next(r for r in a if r['case']==n);assert x['checks']==y['checks'];assert x['iterations'][-1]['edges_ms']==y['iterations'][-1]['edges_ms'];log['step_halving'][n]={k:abs(y[k]-x[k]) for k in ['peak_mm','peak_A','peak_V']}
# Open the speaker wire in a separate netlist, retaining identical digital output and input voltage.
folder=E/'open_wire';folder.mkdir(exist_ok=True);src=(E/'jointA/control/load.cir').read_text().splitlines();assert sum(l.startswith('Rwire ') for l in src)==1
(folder/'open.cir').write_text('\n'.join('Rwire loom drv 1e9' if l.startswith('Rwire ') else l for l in src)+'\n');env=dict(os.environ,SPICE_LIB_DIR=str(T/'usr/share/ngspice'),LD_PRELOAD=str(T/'spice_tmp.so'))
sp.run([T/'usr/bin/ngspice','-n','-b','open.cir'],cwd=folder,env=env,stdout=(folder/'open.log').open('w'),stderr=sp.STDOUT,check=True);t,u,drv,i,*_=np.loadtxt(folder/'load.dat').T;grid=np.arange(.14,.20,8e-6);rms=lambda z:float((np.interp(grid,t,z)**2).mean()**.5)
log['wire_negative']={'port_Vrms':rms(u),'open_current_Arms':rms(i),'normal_Arms':next(x for x in a if x['case']=='control')['windows'][0]['Irms']};assert rms(u)>.3 and rms(i)<1e-7
print(log['wire_negative'],log['step_halving']);(E/'rebuild.json').write_text(json.dumps(log,indent=2))
with tarfile.open('export.tgz','w:gz') as z:
 for prefix in ['evidence','baseline/evidence','A','B']:
  for p in Path(prefix).rglob('*'):
   if not p.is_file():continue
   if p.parts[0] in ['A','B']:
    if p.parts[1] not in ['test','cad','results.json'] or p.suffix not in ['.log','.xml','.json','.txt','.csv','.cir']:continue
    name='evidence/hardware/'+p.as_posix()
   else:
    if p.suffix not in ['.json','.txt','.csv','.log','.cir']:continue
    if p.suffix=='.cir' and p.parts[1]!='jointA':continue
    name=p.as_posix()
   z.add(p,name)
 for filename in ['core.log','hardware.log','geom.log','fine.log','run-A.log','run-B.log','preflight-v2.txt','baseline/run-A.log','baseline/preflight.txt','baseline/core.log']:
  z.add(filename,'evidence/logs/'+filename)
print('export',sha('export.tgz'),Path('export.tgz').stat().st_size)
