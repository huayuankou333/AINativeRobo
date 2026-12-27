"""Compile each defect independently; retain only result tables, not injected firmware."""
from pathlib import Path
import json, tempfile, sys, subprocess as sp, os
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from build import build
source=Path('firmware/src/engine.h').read_text(encoding='utf8')
bridge=Path('runtime/bridge.cpp').read_text(encoding='utf8')
variants={
 'no_pause':('ev==Paused','false'),
 'no_timeout':('waiting&&now-asked>=2000','false'),
 'wrong_phone':('owner==peer&&epoch==session','epoch==session'),
 'old_audio':('owner==peer&&epoch==session','owner==peer'),
 'low_unprotected':('if(mv<3520)low=true;', 'if(false)low=true;'),
 'silent_amp':('mix(l,r,level):0','0:0'),
 'full_volume':('activity=now;used=false;level=1;', 'activity=now;used=false;level=3;'),
 'no_stall_recovery':('ev==StreamOff){stream=packet=false;', 'ev==StreamOff){mute();used=true;'),
 'no_memory':('saved=remembered;', 'saved=0;'),
 'accept_intruder':('if(!power&&!owner&&from&&((transfer&&from!=old)||(!transfer&&(!saved||from==saved))))','if(!power&&from)'),
}
result={}
with tempfile.TemporaryDirectory(dir='.') as work:
 d=Path(work);(d/'bridge.cpp').write_text(bridge.replace('../firmware/src/engine.h','engine.h'),encoding='utf8')
 for name,(a,b) in variants.items():
  assert source.count(a)==1,a
  (d/'engine.h').write_text(source.replace(a,b),encoding='utf8');wasm=d/(name+'.wasm');build(str(wasm),str(d/'bridge.cpp'))
  run=sp.run(['node','test/grade.cjs'],env=dict(os.environ,ECHO_WASM=str(wasm),OUT=str(d),NATIVE=''),stdout=sp.PIPE)
  if run.returncode!=1:raise RuntimeError(name+': missing detection or infrastructure error')
  rows=json.loads((d/'traces.json').read_text(encoding='utf8'));assert len(rows)==50
  fail={r['id']:r['fail'] for r in rows if not r['pass']};assert fail
  print(name,len(fail));result[name]={'sha256':json.loads((d/'summary.json').read_text())['wasm'],'failures':fail}
Path('evidence/mutations.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')

