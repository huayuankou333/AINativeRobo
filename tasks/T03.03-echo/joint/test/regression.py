from pathlib import Path
import subprocess as sp,tempfile,csv,json
D=Path(__file__).resolve().parents[1];dest=D/'evidence'/'regression';dest.mkdir(exist_ok=True)
summary={}
with tempfile.TemporaryDirectory() as d:
 for src in ['board','regression']:
  exe=Path(d)/(src+'.exe');sp.run(['g++','-std=c++17','-O2',str(D/'test'/(src+'.cpp')),'-o',str(exe)],check=True)
  if src=='board':(D/'evidence'/'board.csv').write_bytes(sp.check_output([str(exe)]))
 for sc in ['pause','reconnect','low','remote','retry','pause_wait','stall_wait','pause_tap','stall_tap','pause_tap_unknown']:
  raw=sp.check_output([str(exe),sc]);(dest/(sc+'.csv')).write_bytes(raw)
  rows=[list(map(int,r)) for r in list(csv.reader(raw.decode().splitlines()))[1:]]
  cmds=[(r[0],r[3]) for r in rows if r[3]];startstop=[(r[0],r[6]) for i,r in enumerate(rows) if not i or rows[i-1][6]!=r[6]]
  def sound(a,b):return len(rows)>b and all(r[5]==1 and r[6]==48 for r in rows[a:b+1])
  def quiet(a,b):return len(rows)>b and all(not r[5] and not r[6] for r in rows[a:b+1])
  if sc=='pause':ok=quiet(0,79) and sound(140,299) and quiet(360,4000)
  elif sc=='retry':ok=quiet(0,3199) and sound(3300,4000)
  elif '_' not in sc:ok=sound(140,299) and quiet(300,1099) and sound(1200,4000)
  else:
   directions=[c for t,c in cmds if t>=300];on=sc.startswith('pause_tap') or sc=='stall_wait'
   ok=sound(140,299) and quiet(300,449) and (sound if on else quiet)(620,1200) and directions==([1] if sc.startswith('pause_tap') else [-1] if sc=='stall_tap' else [])
  summary[sc]={'passed':ok,'commands':cmds,'changes':startstop};print(sc,ok,cmds,startstop)
  assert ok==(sc!='pause_tap_unknown'),sc
(dest/'summary.json').write_text(json.dumps(summary,indent=2))
