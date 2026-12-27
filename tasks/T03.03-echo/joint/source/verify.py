"""Read back native CAD + board and firmware interfaces. Simplified, bounded physical diagnostic; not a component model of a switched amplifier or charger."""
from pathlib import Path
import xml.etree.ElementTree as et,json,re,math,numpy as np,os,subprocess as sp,sexpdata as sx
os.chdir(Path(__file__).resolve().parents[1]);read=lambda f:json.loads(Path(f).read_text());test=Path('test');P=read('pcb/project.json');H=read('cad/harness.json');M=read('test/mechanics.json');assert M['overlap_mm3']==[];D=read('test/drc.json');assert not(D['unconnected_items']+D['schematic_parity']+D['violations']);assert all(not s['violations'] for s in read('test/erc.json')['sheets'])
xml=et.parse('test/design.xml');values={q.get('ref'):q.find('value').text for q in xml.findall('.//components/comp')};nets={}
for n in xml.findall('.//nets/net'):
 for q in n.findall('node'):nets[(q.get('ref'),q.get('pin'))]=n.get('name').strip('/')
assert len(values)==50
for ref,p in P['parts'].items():
 if ref[0]=='H':continue
 assert values[ref]==p['value']
 for pad in p['pads']:
  if pad['net']:assert nets[ref,pad['num']]==pad['net']
for w in H:
 ref,n=w['id'].split('_',1);assert nets[ref,str(w['pad'])]==n
 p=P['parts'][ref]['pads'][w['pad']-1];assert math.dist([p['x']+19,p['y']+16],w['waypoints'][0][:2])<.001 and w['min_curve_radius_mm']>=w['radius']*6
pins={k:int(v) for k,v in re.findall(r'(\w+)=(\d+)',Path('firmware/src/main.cpp').read_text().split('constexpr int KEY_M')[1].split(';')[0].join(['KEY_M','']).replace('LED_D2','STATUS'))};assert len(pins)==10
for k,v in pins.items():assert any(p['name']=='IO'+str(v) and p['net']==k for p in P['parts']['U1']['pads'])
# Independently use KiCad's native track geometry in mm, not the router grid counts.
board=sx.loads(Path('pcb/Echo.kicad_pcb').read_text());children=lambda e,s:[t for t in e if isinstance(t,list) and str(t[0])==s];get=lambda e,s:children(e,s)[0][1:];names={v[1]:v[2].strip('/') for v in children(board,'net')};tracks=children(board,'segment');vias=children(board,'via');r={};length={}
for t in tracks:
 n=names[get(t,'net')[0]];mm=math.dist(get(t,'start'),get(t,'end'));r[n]=r.get(n,0)+.00001724*mm/(get(t,'width')[0]*.035);length[n]=length.get(n,0)+mm
assert len(tracks)==len(P['segments']) and len(vias)==len(P['vias']);assert all(not any(names[get(v,'net')[0]]==k for v in vias) for k in ['SP_P','SP_N'])
for k in ['SP_P','SP_N']:
 assert len([key for key in nets if nets[key]==k])==2
wire=sum(z['cut_mm']*.000085 for z in H if z['id'].startswith('J3_'));rcu=r['SP_P']+r['SP_N'];series=wire+rcu+.16
for i in [1,2,3]:
 assert nets['R'+str(i+16),'1']==nets['C'+str(i+13),'1']==nets['SW'+str(i),'1']
assert [values[k] for k in ['R10','R11','R13','R14','R3','R4','C4','C15','R18']]==['2k','68k','5k1','5k1','100k','100k','100n','10n','10k']
# ND65-4: same nominal T/S parameters as T03 original task. Approximate acoustic displacement.
vol=M['air_before_driver_L']-.070;cm=1/(1/.00126+1.2*343**2*.00156**2/(vol*.001));fr=2*math.pi*89.5*.0025/5.56
code=f'''T03A: small signal test from BTL differential port at 1.00 Vrms, no chip macromodel
Vport port 0 ac 1
Rboard port loom {rcu}
Rwire loom drv {wire}
Rseries drv e .16
Ve e r 0
Re r l 3.5
Le l k .44m
Hback k 0 Vm 2.68
Hforce f 0 Ve 2.68
Vm f m 0
Lm m c .0025
Cm c d {cm}
Rm d 0 {fr}
.control
set wr_singlescale
ac lin 971 30 1000
wrdata ac.dat v(drv) i(Ve) i(Vm)
quit
.endc
.end
'''
# Logic chain: RC, ADC divider, rated to stressed cell step, idealized detector.
trans='''T03A: peripherals only, injected 1S voltage at the battery pads
Vcell cell 0 PWL(0 3.85 40m 3.85 40.1m 3.4 100m 3.4)
R3 cell sense 100k
R4 sense 0 100k
C4 sense 0 100n
Vrail rail 0 3.3
R18 rail key 10k
C15 key 0 10n
Vctrl ctrl 0 PWL(0 0 5m 0 5.001m 3.3 8m 3.3 8.001m 0 32m 0 32.001m 3.3 53m 3.3 53.001m 0)
Splay key 0 ctrl 0 swmod
.model swmod sw(ron=2 roff=1G vt=1.65 vh=0.1)
.control
set wr_singlescale
tran 10u 100m 0 10u
wrdata io.dat v(key) v(sense)
quit
.endc
.end
'''
base=Path('/opt/vrz-sandbox/tools');env=dict(os.environ,SPICE_LIB_DIR=str(base/'usr/share/ngspice'),LD_PRELOAD=str(base/'spice_tmp.so'))
for f,text in [('load',code),('keys',trans)]:
 (test/(f+'.cir')).write_text(text);log=sp.run([base/'usr/bin/ngspice','-n','-b',f+'.cir'],cwd=test,env=env,stdout=sp.PIPE,stderr=sp.STDOUT,timeout=20);(test/(f+'.log')).write_bytes(log.stdout);log.check_returncode()
a=np.loadtxt('test/ac.dat');assert len(a)==971;hz=a[:,0];s=2j*np.pi*hz;z=s*.0025+fr+1/(s*cm);current=a[:,3]+1j*a[:,4];vel=a[:,5]+1j*a[:,6];err=np.max(abs(current-1/(series+3.5+s*.00044+2.68**2/z)));assert err<1e-6
spl=20*np.log10(1.2*.00156*abs(s*vel)/(2*np.pi*20e-6));stroke=1000*math.sqrt(2)*abs(vel/s);np.savetxt('test/sweep.csv',np.c_[hz,spl,stroke,abs(current)],delimiter=',',header='Hz,estimated_dB_1m_half_space,peak_mm,Arms',comments='')
t,key,sense=np.loadtxt('test/io.dat').T;low=t[sense<1.76][0];assert abs(low-(.04005+.005*math.log((3.85-3.40)/(3.52-3.40))))<.000025 and np.interp(.039,t,key)<.1
with open('test/io.txt','w') as f:
 for j in range(101):print(j,round(np.interp(.02*(j//20),t,sense)*2000),int(np.interp(j/1000,t,key)<.99),file=f)
rep=dict(schematic_parts=len(values),tracks=len(tracks),vias=len(vias),gpio=pins,wire_count=len(H),spk_trace_mm=[length['SP_P'],length['SP_N']],copper_ohm=rcu,loom_ohm=wire,assumed_35um_copper=True,estimated_net_litres=vol,adc_crossing_ms=low*1e3,frequency_points=len(a),independent_current_error_A=float(err),dB315_at_1Vrms=float(spl[285]),max_peak_mm=float(stroke.max()),note='Simulated load only: fixed 1 Vrms differential stimulus, estimated driver displacement 70 cm3. No battery life, RF, Class D or charge qualification.')
print(rep);Path('test/linked.json').write_text(json.dumps(rep,indent=2))


