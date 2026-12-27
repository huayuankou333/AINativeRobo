"""Record real, trusted browser actions, not internal state-machine inputs.
Only DOM events and the output meter are observed. No changes to the application.
"""
from pathlib import Path
import sys, hashlib, json
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parents[1]
url=sys.argv[1] if len(sys.argv)>1 else 'https://huayuankou333.github.io/AINativeRobo/?v=2b4da0a'
folder=Path(sys.argv[2]) if len(sys.argv)>2 else D/'recapture';folder.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True,args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 page=b.new_page(viewport={'width':1366,'height':925});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 r=page.goto(url,wait_until='load',timeout=65000)
 assert r and r.status==200 and r.body()==(D/'review/Echo.html').read_bytes()
 log={'url':url,'site_sha256':hashlib.sha256(r.body()).hexdigest(),'browser':b.version,'checkpoints':[]}
 page.evaluate('''()=>{window.panelEvents=[]; for(const type of ['pointerdown','pointerup','click']) document.addEventListener(type,e=>{
 const id=e.target.closest('#phoneA,#remote,#h0,#h1,#h2')?.id;
 if(id && (/^h[012]$/.test(id)?type!=='click':type==='click')) panelEvents.push({id,type,t:e.timeStamp,trusted:e.isTrusted});
 },true)}''')
 for id,state,level,audible in [('phoneA','已连接',2,False),('h1','播放中',2,True),('h2','播放中',3,True),('h0','播放中',2,True),('remote','已暂停',2,False),('h1','播放中',2,True),('h1','已暂停',2,False)]:
  page.locator('#'+id).click(delay=72)
  page.wait_for_function('''([s,l,a])=>document.querySelector('#state').textContent===s&&document.querySelector('#level').textContent===l+' / 4'&&(Number(document.querySelector('#signal').dataset.peak)>0)===a''',arg=[state,level,audible],timeout=10000)
  page.wait_for_timeout(165)
  check=page.evaluate('''()=>({state:document.querySelector('#state').innerText,level:document.querySelector('#level').innerText,peak:+document.querySelector('#signal').dataset.peak})''')
  assert check['state']==state and (check['peak']>0)==audible and not errors
  log['checkpoints'].append({'button':id,**check});print(id,check,flush=True)
 ev=page.evaluate('window.panelEvents');assert len(ev)==12 and all(e['trusted'] for e in ev)
 t=ev[0]['t']
 for e in ev:e['ms']=round(e.pop('t')-t)+20
 log['events']=ev;print(ev);b.close()
 assert not (folder/'panel.json').exists(), 'Choose a new output folder'
 (folder/'panel.json').write_text(json.dumps(log,indent=2,ensure_ascii=False),encoding='utf8')
