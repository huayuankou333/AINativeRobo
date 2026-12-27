"""Independent design-intent table. No imports from board generator. See README for source sheets."""
from pathlib import Path
import json,os,xml.etree.ElementTree as ET,math,csv
os.chdir(Path(__file__).resolve().parents[1])
tree=ET.parse('test/design.xml');nets={(q.get('ref'),int(q.get('pin'))):('-' if 'no_connect' in q.get('pintype','') else n.get('name').lstrip('/')) for n in tree.findall('.//nets/net') for q in n.findall('node')}
intent={'U1':'GND V33 RESET - - VBAT_ADC PG_N KEY_M KEY_P KEY_PLAY STATUS - - - GND - - - - - - - - - BOOT - AMP_EN - - DOUT BCK - WS RX TX - - GND GND',
'U2':'DIN - GND AMP_EN - - SYS SYS SP_P SP_N GND - - LRCLK GND BCLK GND',
'U3':'NTC BAT BAT GND GND SYS PG_N GND CHG_N SYS SYS ILIM USB5 TMR - ISET GND',
'U4':'SYS GND SYS - V33','J1':'RAW5 CC1 CC2 GND','J2':'BAT NTC GND','J3':'SP_N SP_P','J4':'GND TX RX RESET BOOT V33',
'R6':'WS LRCLK','R7':'BCK BCLK','R8':'DOUT DIN','R9':'AMP_EN GND','R10':'ISET GND','R13':'CC1 GND','R14':'CC2 GND','F1':'RAW5 USB5','D3':'USB5 GND','D1':'CHG_N LED_A','D2':'GND LED_B'}
expected={(ref,i):name for ref,s in intent.items() for i,name in enumerate(s.split(),1)}
def faults(n):return [f'{a}.{b} expected {v}, got {n.get((a,b))}' for (a,b),v in expected.items() if n.get((a,b))!=v]
assert not faults(nets),faults(nets)
neg={}
for tag,ref,i,j in [('btl_swap','U2',9,10),('wrong_limit','U3',5,6),('pack_polarity','J2',1,3),('clock_data','U1',30,31)]:
 alt=nets.copy();alt[ref,i],alt[ref,j]=alt[ref,j],alt[ref,i];neg[tag]=faults(alt);assert len(neg[tag])==2
# Far-end design interfaces, in mechanical drawing coordinates. Not vendor pinouts of a selected cable assembly.
end={'J3_SP_N':('driver.-',[74.73,34,31]),'J3_SP_P':('driver.+',[77.27,34,31]),'J2_BAT':('pack.+',[106,87,67]),'J2_NTC':('pack.T',[106,89,67]),'J2_GND':('pack.-',[106,91,67]),'J1_RAW5':('panel.VBUS',[121,40,78]),'J1_CC1':('panel.CC1',[123,40,78]),'J1_CC2':('panel.CC2',[125,40,78]),'J1_GND':('panel.GND',[127,40,78])}
wires=json.load(open('cad/harness.json'));assert len(wires)==len(end) and {w['id'] for w in wires}==set(end)
with open('cad/wirelist.csv','w',newline='') as f:
 out=csv.writer(f);out.writerow(['board','net','far_end','outside_diameter_mm','path_mm','cut_allowance_included_mm','min_radius_mm'])
 for w in wires:
  ref,k=w['id'].split('_',1);name,xyz=end[w['id']];assert math.dist(xyz,w['waypoints'][-1])<1e-4 and nets[ref,w['pad']]==k
  out.writerow([ref+'.'+str(w['pad']),k,name,2*w['radius'],w['curve_mm'],w['cut_mm'],w['min_curve_radius_mm']])
result=dict(pin_checks=len(expected),tested_IC_pins=sum(1 for r,i in expected if r.startswith('U')),mutations=neg,ends=len(wires),scope='Intent vs schematic XML and declared endpoint coordinates only, not a package or manufacturing check.')
Path('test/pins.json').write_text(json.dumps(result,indent=2));print(result)
