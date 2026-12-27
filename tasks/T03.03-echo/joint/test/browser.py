from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json
D=Path(__file__).resolve().parents[1];logs=[];errors=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True,args=['--enable-unsafe-swiftshader','--use-angle=swiftshader'])
 page=b.new_page(viewport=dict(width=1366,height=925));page.set_default_timeout(9000)
 page.on('pageerror',lambda e:(print('error',e),errors.append(str(e))))
 page.add_init_script('''window.probe={peak:0,count:0};const old=AudioContext.prototype.createScriptProcessor;AudioContext.prototype.createScriptProcessor=function(...args){let node=old.apply(this,args); setTimeout(()=>{let f=node.onaudioprocess;node.onaudioprocess=function(e){f.call(this,e);let a=e.outputBuffer.getChannelData(0);probe.count++;probe.peak=Math.max(...a.map(Math.abs));}},0);return node};''')
 page.goto(sys.argv[1] if len(sys.argv)>1 else (D/'review/Echo.html').as_uri(),wait_until='load',timeout=35000)
 def tap(i):page.locator('#'+i).click()
 def wait(t):page.wait_for_function("s=>document.querySelector('#state').textContent===s",arg=t)
 def read(i):return page.locator('#'+i).text_content()
 def check(op,t,hearing=False):
  wait(t);n=page.evaluate('probe.count');page.wait_for_function('n=>probe.count>n+1',arg=n);page.wait_for_function('b=>probe.count>0&&(b?probe.peak>0.0001:probe.peak===0)',arg=hearing)
  info=page.evaluate('probe');assert (info['peak']>0)==hearing and not errors,(info,errors)
  logs.append(dict(action=op,state=t,output=info,pins=read('readouts'),level=read('level')));print(op,t,info)
 try:
  wait('待连接');page.screenshot(path=D/'review/initial.png');tap('phoneA');check('pair A','已连接');tap('h1');check('SW2','播放中',True);page.wait_for_timeout(500);page.screenshot(path=D/'review/playing.png');
  tap('h2');assert read('level')=='3 / 4';tap('h0');assert read('level')=='2 / 4';tap('h3');assert 'USB 1' in read('readouts');tap('h3');tap('phoneB');check('B rejected','播放中',True);assert '来源 A' in read('readouts');
  tap('remote');check('remote pause','已暂停');tap('remote');check('remote resume','播放中',True);tap('remote');check('remote pause again','已暂停');tap('h1');check('SW2 resume','播放中',True);tap('stall');check('stall','音频中断');tap('stall');check('resume','播放中',True)
  tap('toggle');check('local pause','已暂停');tap('remote');check('local pause blocks remote','已暂停');tap('fail');tap('h1');check('drop','请求超时');tap('h1');check('retry','播放中',True);
  tap('swap');check('handoff','等待交接');tap('phoneA');check('A blocked','等待交接');tap('phoneB');check('B accepted','已连接');tap('h1');check('play B','播放中',True);assert '来源 B' in read('readouts');
  tap('low');check('low','低电保护');tap('plug');check('USB','已暂停');tap('toggle');check('manual restart','播放中',True);tap('plug');check('unplug','低电保护');tap('low');check('recharge','已暂停');
  tap('boot');check('memory','已连接');assert '来源 B' in read('readouts');tap('sleep');check('idle','待机');tap('toggle');check('wake','已连接');tap('toggle');check('play','播放中',True)
  for j in ['2','1','0']:page.select_option('#songs',j);check('track:'+j,'播放中',True)
  page.locator('#h2').hover();page.mouse.down();page.wait_for_timeout(850);page.mouse.up();page.wait_for_timeout(180);assert page.locator('#songs').input_value()=='1';check('long plus','播放中',True)
  page.locator('#h1').hover();page.mouse.down();page.wait_for_timeout(1100);page.mouse.up();check('hold SW2','等待交接');tap('phoneA');check('A again','已连接');tap('h1');check('replay','播放中',True);
  page.click('button[data-mode="0"]');tap('mini');check('mini pause','已暂停');
  for j in [1,2,3,4,5]:page.click('button[data-mode="%s"]'%j)
  page.locator('#net').select_option(label='SP_P');assert 'U2' in read('note');page.locator('.historical summary').click();tap('play');page.wait_for_timeout(300);assert float(page.locator('#time').input_value())>0
  tap('forget');check('clear','待连接');page.set_viewport_size({'width':375,'height':812});page.evaluate('window.scrollTo(0,0)');tap('phoneB');tap('h1');check('mobile','播放中',True);page.evaluate('window.scrollTo(0,0)');page.wait_for_timeout(400);page.screenshot(path=D/'review/mobile.png');assert page.evaluate('document.documentElement.scrollWidth')<=375
  assert not errors; (D/'evidence/browser.json').write_text(json.dumps({'chrome':b.version,'checks':logs,'errors':errors},ensure_ascii=False,indent=2),encoding='utf8')
 except Exception:
  page.screenshot(path=D/'evidence/diagnostic.png');print('state',read('state'),read('hint'),read('readouts'),page.evaluate('probe'));raise
 finally:b.close()
