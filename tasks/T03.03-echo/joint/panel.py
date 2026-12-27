"""Supplement only, not a new v2-scored test. Use unmodified joint.py and board executable.
The only difference in the second run is suppression of one status notification.
"""
import hashlib,json,sys,csv,shutil
import joint
from pathlib import Path
import concurrent.futures as cf
D=Path(__file__).resolve().parent; out=D/'evidence/panel'; src=out/'panel.json'
log=json.loads(src.read_bytes()); events=log['events']; checks=log['checkpoints']
assert all(e['trusted'] for e in events)
assert [q['button'] for q in checks]==['phoneA','h1','h2','h0','remote','h1','h1']
assert [e['id'] for e in events]==['phoneA','h1','h1','h2','h2','h0','h0','remote','h1','h1','h1','h1']
# Chrome on a software renderer can leave multi-second pauses. Cap only gaps between gestures,
# never key durations. Retain both clocks and never use this test to judge latency.
wall=sim=0
for event in events:
 elapsed=event['ms']-wall;wall=event['ms'];assert elapsed>0
 sim+=elapsed if event['type']=='pointerup' else min(225,elapsed)
 event['sandbox_ms']=sim
gestures=[]; anchors=[]; start=None
for e in events:
 t=e['sandbox_ms']
 if e['type']=='pointerdown': start=t
 elif e['type']=='pointerup':
  assert 48<=t-start<650;gestures.append((start,t,1<<int(e['id'][-1])));start=None;anchors.append(t)
 else:anchors.append(t)
assert len(anchors)==7 and min(t2-t1 for t1,t2 in zip(anchors,anchors[1:]))>210
# Check after the filter, phone response and load settling time, well before the next action.
windows=[(t+140,t+200,500 if x['peak'] else 0) for t,x in zip(anchors,checks)]
for (_,end,_),next_ev in zip(windows,[e['sandbox_ms'] for e in events[1:] if e['type']!='pointerup']):assert end<next_ev

def run(lost):
 name='panel_loss' if lost else 'panel_ok';joint.cases[name]=(anchors[-1]+240,gestures,{anchors[0]:1,anchors[4]:4 if lost else 3},windows)
 r=joint.evaluate(('A',name,8)); folder=D/'evidence/jointA'/name;rows=list(csv.DictReader((folder/'trace.csv').open()))
 shutil.copyfile(folder/'trace.csv',out/(name+'.csv'));shutil.copyfile(folder/'summary.json',out/(name+'.json'))
 report=[]
 for i,(w,seen) in enumerate(zip(r['windows'],checks)):
  s,e=w['ms'];expected={'已连接':2,'已暂停':5,'播放中':4}[seen['state']];level=int(seen['level'].split('/')[0])-1
  ok=all(int(row['phase'])==expected and int(row['level'])==level and int(row['amp'])==int(seen['peak']>0) and int(row['owner'])==1 for row in rows[s:e]) and w['ok']
  report.append(dict(step=seen['button'],window=[s,e],phase_expected=expected,phase_board=int(rows[e-1]['phase']),level_board=1+int(rows[e-1]['level']),current_mA=w['Irms']*1000,match=ok))
 return dict(command_times=r['cmds'],checks=report,match_count=sum(int(q['match']) for q in report))
if __name__=='__main__':
 with cf.ProcessPoolExecutor(2) as pool: normal,lost=list(pool.map(run,[False,True]))
 obj={'note':'Original browser key durations, inter-gesture idle gaps capped at 225 ms to bound transient solver cost. 500 Hz identification tone instead of music, 30 ms simulated phone reply. No direct browser-to-server connection. Not added to the 13 v2 diagnostic cases.', 'time_map':events,'hashes':{str(p.relative_to(D)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [src,D/'test/joint',D/'joint.py']},'normal':normal,'one_notification_lost':lost}
 (out/'comparison.json').write_text(json.dumps(obj,indent=2));print(json.dumps(obj));assert normal['match_count']==7
