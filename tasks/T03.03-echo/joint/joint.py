"""T03.03 supplemental physical histories. Thresholds below are laboratory diagnostics, not v2 gates."""
from pathlib import Path
import numpy as np, subprocess as sp,json,os,sys,math,hashlib,concurrent.futures as cf,xml.etree.ElementTree as ET
D=Path(__file__).resolve().parent;os.chdir(D)
T=Path('/opt/vrz-sandbox/tools');env=dict(os.environ,SPICE_LIB_DIR=str(T/'usr/share/ngspice'),LD_PRELOAD=str(T/'spice_tmp.so'))
# [start ms, end exclusive ms, expected media Hz]; 0 = expected quiet, not a calibrated audible limit.
# Model diagnostics require driven port >0.01 Vrms, tone amplitude at expected frequency >10x alternative,
# quiet window port <1mV rms and coil <1mA rms. Extra challenge cases are NOT frozen hidden scenarios.
K=(40,80,2);P=[(40,80,4),(120,160,4),(200,240,2)];A={12:1}
cases={
'control':(580,[(5,9,2),K,(200,240,4),(320,360,1),(440,480,2)],A,[(140,200,500),(270,330,500),(390,450,500),(530,570,0)]),
'remote':(480,[K,(300,340,2)],{12:1,230:3},[(140,200,500),(260,320,0),(400,460,500)]),
'unknown':(480,[K,(300,340,2)],{12:1,230:4},[(140,200,500),(260,320,0),(400,460,500)]),
'stall':(440,[K],{12:1,230:4,320:5},[(140,200,500),(265,305,0),(360,420,500)]),
'cancel':(520,[K,(270,310,2)],{12:1,230:4,400:5},[(140,200,500),(270,310,0),(440,500,0)]),
'retry':(2470,[K,(2250,2290,2)],A,[(180,240,0),(2120,2220,0),(2370,2450,500)]),
'disconnect':(1610,[K,(1380,1420,2)],{12:1,230:6},[(140,200,500),(270,330,0),(1300,1360,0),(1510,1590,500)]),
'low':(640,[K,(450,490,2)],A,[(140,200,500),(300,360,0),(410,450,0),(550,630,500)]),
'usb':(740,[K,(370,410,2)],A,[(140,200,500),(270,310,0),(340,400,0),(490,550,500),(650,730,0)]),
'normalusb':(520,[K],A,[(140,200,500),(250,310,500),(400,480,500)]),
'handoff':(1580,[K,(270,310,2),(380,1300,2),(1410,1450,2)],{12:1,1340:1,1380:2},[(140,200,500),(360,420,0),(1390,1450,0),(1510,1570,750)]),
'rated':(460,P,A,[(300,340,0)]),
'sag':(520,P,A,[(440,500,0)])}
# Rated uses its own four-bin check, not the quiet/tone operator above.
cases['rated']=(*cases['rated'][:3],[])
full=math.sqrt(2)*10**((2.1+9)/20)
def rms(x):return float(np.sqrt(np.mean(x*x)))
def pwl(y):
 p=['0 %.10g'%y[0]]
 for t in np.where(y[:-1]!=y[1:])[0]+1:p.append(f'{t-.001:.3f}m {y[t-1]:.10g} {t}m {y[t]:.10g}')
 return '\n+ '.join(p)
def evaluate(task):
 build,name,dt=task;B=D/build;folder=D/'evidence'/('joint'+build+('fine' if dt==4 else ''))/name;folder.mkdir(exist_ok=True,parents=True)
 def load(f):return json.loads((B/f).read_bytes())
 m=load('test/mechanics.json');h=load('cad/harness.json');l=load('test/linked.json');assert l['gpio']['KEY_PLAY']==25
 xml=ET.parse(B/'test/design.xml');vals={q.get('ref'):q.findtext('value') for q in xml.findall('.//components/comp')};assert all(vals['C'+str(i+13)]=='10n' and vals['R'+str(i+16)]=='10k' for i in [1,2,3]);assert [vals[k] for k in ['R3','R4','C4']]==['100k','100k','100n']
 def spice(id,net):
  (folder/(id+'.cir')).write_text(net);log=sp.run([T/'usr/bin/ngspice','-n','-b',id+'.cir'],cwd=folder,env=env,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=200);(folder/(id+'.log')).write_bytes(log.stdout);log.check_returncode();return np.loadtxt(folder/(id+'.dat')).T
 n,gestures,events,windows=cases[name];t=np.arange(n);voc=np.full(n,3.55 if name=='sag' else 3.90);usb=np.zeros(n,int);inputs=np.zeros(n,int)
 if name=='low':voc[230:380]=3.4
 if name=='usb':voc[230:]=3.4;usb[320:600]=1
 if name=='normalusb':usb[230:360]=1
 for at,e in events.items():inputs[at]=e
 keynet='V33 rail 0 3.3\n.model swmod sw(ron=2 roff=1G vt=1.65 vh=0.1)\n'
 for j,b in enumerate(m['buttons']):
  # 0.50 mm travel, 1 ms ramp imposed by actuator. Gap read back from CAD, contact throw assumed.
  travel=np.zeros(n)
  for at,end,mask in gestures:
   if mask&(1<<j):travel[at+1:end+1]=.5
  drive=np.where(travel>=b['gap_mm']+b['assumed_throw_mm'],3.3,0)
  keynet+=f"R{17+j} rail k{j} {vals['R'+str(j+17)]}\nC{14+j} k{j} 0 {vals['C'+str(14+j)]}\nVctrl{j} c{j} 0 PWL({pwl(drive)})\nS{j} k{j} 0 c{j} 0 swmod\n"
 rbat=.15+.000085*sum(w['cut_mm'] for w in h if w['id'] in ('J2_BAT','J2_GND'))
 base=.115;amps=np.where(usb,0,base);hist=[];prev=None
 for it in range(6):
  net=f'''Echo: key contacts and cell impedance at the board, PG_N external stimulus
Vcell ocv 0 PWL({pwl(voc)})
Rcell ocv cell {rbat}
Iload cell 0 PWL({pwl(amps)})
Cbat cell 0 10u
R3 cell sense {vals['R3']}
R4 sense 0 {vals['R4']}
C4 sense 0 {vals['C4']}
{keynet}
.control
set wr_singlescale
tran 50u {n}m 0 50u
wrdata rail.dat v(cell) v(sense) v(k0) v(k1) v(k2)
quit
.endc
.end
'''
  tr,rail,adc,*keys=spice('rail',net);clock=(t+.4)*.001
  sensed=np.rint(1000*np.interp(clock,tr,adc)).astype(int);key=sum((np.interp(clock,tr,k)<.99).astype(int)*(1<<i) for i,k in enumerate(keys))
  stim=''.join('%d %d %d %d %d\n'%row for row in zip(t,sensed,key,usb,inputs));(folder/'stim.txt').write_text(stim)
  data=sp.check_output([D/'test/joint',name],input=stim.encode(),cwd=folder);a=np.fromstring(data.decode(),dtype=int,sep=' ').reshape(n,59);assert (t==a[:,0]).all()
  pcm=a[:,11:].flatten();en=a[:,2];assert not np.any(pcm.reshape(n,48)[(en==0)]);idx=np.arange(n*48);vbat=np.interp(clock,tr,rail);supply=np.where(usb,4.4,vbat-.08*amps);v=pcm*full/32768;limit=np.repeat(supply-.3,48);port=np.clip(v,-limit,limit);clip=int((port!=v).sum());
  # Send the actual captured samples, compacting only constant zero runs.
  points=(port!=0);points=points|np.r_[points[1:],False]|np.r_[False,points[:-1]];points[[0,-1]]=True
  stim_pwl='\n'.join(f'+ {i/48000:.11f} {port[i]:.9g}' for i in idx[points]);net=(B/'test/load.cir').read_text().split('.control')[0].replace('Vport port 0 ac 1',f'Vport port 0 PWL(\n{stim_pwl}\n+ {n}m 0)')+f'''.control
set wr_singlescale
tran {dt}u {n}m 0 {dt}u
wrdata load.dat v(port) v(drv) i(Ve) i(Vm) v(c,d)
quit
.endc
.end
'''
  # Mechanical velocity is i(Vm); Cm voltage times its capacitance is displacement.
  tl,u,drv,coil,velocity,cmv=spice('load',net);cm=float(next(line.split()[-1] for line in net.splitlines() if line.startswith('Cm ')));disp=cmv*cm*1000
  grid=(np.arange(n*125)+.5)*8e-6
  at=lambda x:np.interp(grid,tl,x).reshape(n,125)
  watts=at(u*coil).mean(1);new=np.where(usb,0,base+np.maximum(0,watts)/(.85*supply));change=float(abs(new-amps).max());edges=(np.where(en[:-1]!=en[1:])[0]+1).tolist()
  hist.append(dict(edges_ms=edges,delta_A=change,min_cell_V=float(vbat.min()),min_sampled_mV=int(2*min(sensed[::20]))))
  if prev is not None and np.array_equal(prev,en) and change<.0001:break
  amps=new;prev=en.copy()
 else:raise RuntimeError('feedback did not converge '+name)
 windows_out=[];tests={};va=at(drv);ia=at(coil);vv=at(velocity);xx=at(disp)
 for start,end,f in windows:
  vec=ia[start:end].flatten();s=np.arange(len(vec))*8e-6;mag=lambda hz:float(2*abs(np.mean(vec*np.exp(2j*np.pi*hz*s))))
  y=rms(va[start:end]);i=rms(vec);ratio=mag(f)/(mag(1250-f)+1e-12) if f else None
  ok=(y>.01 and ratio>10) if f else (y<.001 and i<.001)
  windows_out.append(dict(ms=[start,end],Hz=f,Vrms=y,Irms=i,velocity_rms=rms(vv[start:end]),ratio=ratio,ok=ok));tests[f'window{start}']=ok
 if name=='control':tests.update(one_play=int((a[:,1]==1).sum())==1,louder=windows_out[1]['velocity_rms']>1.5*windows_out[0]['velocity_rms'],back=bool(abs(windows_out[2]['velocity_rms']/windows_out[0]['velocity_rms']-1)<.02))
 if name=='sag':tests['feedback_trip']=len(hist[0]['edges_ms'])==1 and len(edges)==2 and int(a[-1,7])==8 and hist[0]['min_sampled_mV']>=3520 and hist[-1]['min_sampled_mV']<3520
 if name=='handoff':tests['old_rejected']=int(a[1340,10])==1 and int(a[-1,4])==2
 if name=='retry':tests['timeout']=int(a[2150,7])==7 and int((a[:,1]==1).sum())==2
 if name=='normalusb':tests['continuous']=bool(en[170:].all())
 if name=='rated':
  start=int(np.flatnonzero(en)[0]);block=pcm[48*start:48*(start+160)];assert len(block)==7680
  np.savetxt(B/'test/rated_pcm.txt',np.c_[np.repeat([125,250,500,800],1920),block],fmt='%d');freqs=[int(np.argmax(abs(np.fft.rfft(x)))*25) for x in block.reshape(4,-1)]
  tests['four_tones']=freqs==[125,250,500,800];tests['full_scale']=int(a[-1,6])==3 and int(max(block))==32767*11000//32768 and int(min(block))==-(32767*11000//32768)
 def msr(z):return np.mean(z*z,axis=1)**.5
 tail=[]
 for e in edges:
  if not en[e]:
   bad=np.flatnonzero((msr(ia[e:e+40])>=.001)|(msr(va[e:e+40])>=.001));tail.append(int(bad[-1]+1) if len(bad) else 0)
 rec=dict(case=name,pass_diagnostic=all(tests.values()),checks=tests,windows=windows_out,iterations=hist,peak_mm=float(abs(disp).max()),peak_A=float(abs(coil).max()),peak_V=float(abs(u).max()),clipped_samples=clip,settled_after_amp_off_ms=tail,cmds=[[int(i),int(a[i,1])] for i in np.flatnonzero(a[:,1])],sample_count=len(pcm),active_ms=int(en.sum()),dt_us=dt)
 (folder/'summary.json').write_text(json.dumps(rec,indent=2));np.savez_compressed(folder/'raw.npz',pcm=pcm,t=tl,port=u,driver=drv,current=coil,velocity=velocity,disp=disp,rail_t=tr,cell=rail,adc=adc,keys=keys)
 np.savetxt(folder/'trace.csv',np.c_[t,key,usb,inputs,voc,vbat,sensed*2,amps,a[:,1:11],msr(va),msr(ia),msr(vv),abs(xx).max(axis=1)],fmt='%.9g',delimiter=',',header='ms,keys,usb,event,ocv_V,cell_V,adc_equiv_mV,battery_A,cmd,amp,green,link,media,level,phase,owner,recall,disconnect,driver_Vrms,coil_Arms,velocity_rms,peak_mm',comments='')
 print(build,name,dt,rec['pass_diagnostic'],tests,'edge',edges, 'iterations',len(hist),flush=True);return rec
if __name__=='__main__':
 build=sys.argv[1];dt=int(sys.argv[2]);names=sys.argv[3:] or list(cases)
 with cf.ProcessPoolExecutor(5) as pool:rows=list(pool.map(evaluate,[(build,k,dt) for k in names]))
 (D/'evidence'/('summary'+build+str(dt)+'.json')).write_text(json.dumps(rows,indent=2))
 if 'rated' in names:
  B=D/build;proj=[dict(case=c,cell_Ah=cap,series_ohm=r,logic_A=I,amp_eff=e) for c,cap,r,I,e in [('nom',3.2,.105,.115,.85),('aged',2.72,.16,.15,.80),('stress',2.72,.24,.205,.75)]]
  (B/'test/coupled.json').write_text(json.dumps(dict(projections=proj,full_scale_Vpeak=full)))
  sp.run([sys.executable,B/'source/rated.py'],check=True)
