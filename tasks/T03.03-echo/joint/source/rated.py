"""Additional test: real level-3 software output into a small-signal model. NOT measured runtime."""
from pathlib import Path
import subprocess,math,os,numpy as np,json,itertools
os.chdir(Path(__file__).resolve().parents[1]);o=Path('test');p=json.load(open(o/'linked.json'));coupled=json.load(open(o/'coupled.json'))
f,s=np.loadtxt(o/'rated_pcm.txt').T;tones=np.unique(f);assert len(s)==7680 and list(tones)==[125,250,500,800]
vrms=np.array([np.mean((s[f==t]/32768*coupled['full_scale_Vpeak'])**2)**.5 for t in tones]);assert np.ptp(vrms)<.001
h=np.arange(30,1001);jw=2j*np.pi*h;air=p['estimated_net_litres'];R=p['copper_ohm']+p['loom_ohm']+.16
# Nominal port gain and datasheet spread; driver tolerance applied independently. Half-space piston proxy only.
rows=[]
for gain,dr,dc in itertools.product([-.6,0,.6],[-.07,0,.07],[-.10,0,.10]):
 cm=1/(1/(.00126*(1+dc))+1.2*343**2*.00156**2/(air*.001));zm=jw*.0025+2*math.pi*89.5*.0025/5.56+1/(jw*cm);y=1/(R+3.5*(1+dr)+jw*.00044+2.68**2/zm);u=vrms.mean()*10**(gain/20);velocity=u*y*2.68/zm
 if (gain,dr,dc)==(0,0,0):
  ac=np.loadtxt(o/'ac.dat');assert np.max(abs(y-ac[:,3]-1j*ac[:,4]))<1e-6
 spl=20*np.log10(1.2*.00156*abs(jw*velocity)/(2*np.pi*20e-6));stroke=1000*math.sqrt(2)*abs(velocity/jw)
 rows.append(dict(gain_delta_dB=gain,Re_delta=dr,Cms_delta=dc,port_Vrms=float(u),port_W=float((y.real[tones.astype(int)-30]*vrms**2*10**(gain/10)).mean()),dB120=float(spl[90]),mid_mean_dB=float(spl[220:601].mean()),ripple_dB=float(np.ptp(spl[90:771])),xpeak_mm=float(stroke.max())))
results=[]
for case in coupled['projections']:
 for load in ('nominal','max_power'):
  row=rows[13] if load=='nominal' else max(rows,key=lambda a:a['port_W']);pout=row['port_W'];soc=1.;sec=0;vpk=row['port_Vrms']*math.sqrt(2)
  while soc>0:
   voc=np.interp(soc,[0,.1,.2,.5,.8,1],[3.15,3.45,3.58,3.74,3.97,4.2]);i=case['logic_A'];r=case['series_ohm']
   for _ in range(12):i=case['logic_A']+pout/(case['amp_eff']*(voc-i*(r+.08)))
   cell=voc-r*i;sys=cell-.08*i
   if cell<3.52 or .9*sys<vpk:break
   sec+=5;soc-=i*5/3600/case['cell_Ah']
  results.append(dict(case=case['case'],load=load,hours=round(sec/3600,3),meets_6h_estimate=sec>=21600,usb_net_A_approx=round(min(.445,.50-case['logic_A']-pout/4.4/case['amp_eff']),4)))
report={'note':'160 ms capture with software SDK substitutes. Full-scale sines, maximum user volume, not a music profile. 27 linear load/gain corners. Constant mean power; not lab results. USB budget ignores taper, source and thermal derating.','nominal':rows[13],'max_excursion_mm':max(a['xpeak_mm'] for a in rows),'min_dB120':min(a['dB120'] for a in rows),'min_mid_mean_dB':min(a['mid_mean_dB'] for a in rows),'max_ripple_dB':max(a['ripple_dB'] for a in rows),'battery':results};print(report);report['sweep']=rows;(o/'rated.json').write_text(json.dumps(report,indent=2))
