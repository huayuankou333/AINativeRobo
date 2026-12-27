from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,hashlib
D=Path(__file__).resolve().parents[1];errors=[];local=(D/'review/Echo.html');mode='online' if len(sys.argv)>1 else 'local';scenario=[];checks={}
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',headless=True,args=['--enable-unsafe-swiftshader','--use-angle=swiftshader']);page=b.new_page(viewport=dict(width=1366,height=940));page.set_default_timeout(12000);page.on('pageerror',lambda e:(print('error',e),errors.append(str(e))))
 r=page.goto(sys.argv[1] if len(sys.argv)>1 else local.as_uri(),wait_until='load',timeout=70000);page.wait_for_timeout(350)
 assert not errors;assert page.locator('#earned').inner_text()=='61.00';assert page.locator('#dims button').count()==6;assert page.locator('#casePick option').count()==13
 page.screenshot(path=D/'review'/('overview-'+mode+'.png'));page.click('#reportLink');page.wait_for_timeout(220);page.locator('#scores').screenshot(path=D/'review'/('score-'+mode+'.png'))
 page.click('button[data-id="I"]');assert page.locator('.scoreItem').count()==5 and page.locator('.scoreItem .F').count()==1;page.click('button[data-id="I"]');assert page.locator('.scoreItem').count()==27;page.locator('#breakdown summary').click()
 page.click('#badJump');page.wait_for_timeout(120);assert page.locator('#casePick').input_value()=='unknown';assert '未通过' in page.locator('#traceState').inner_text()
 for name in page.locator('#casePick option').evaluate_all('os=>os.map(o=>o.value)'):
  page.select_option('#casePick',name);text=page.locator('#traceRead').inner_text();scenario.append([name,text]);assert 'NaN' not in text
 page.select_option('#casePick','sag');assert '3.514' in page.locator('#traceRead').inner_text();page.locator('#traces').screenshot(path=D/'review'/('feedback-'+mode+'.png'));page.click('#tracePlay');page.wait_for_timeout(400);assert 0<int(page.locator('#jointSeek').input_value())<280;page.click('#tracePlay')
 page.click('#proofLink');assert page.locator('#panel-proof tbody tr').count()==7 and page.locator('#panel-proof .diff').count()==3
 page.locator('#panel-proof').screenshot(path=D/'review'/('web-board-'+mode+'.png'))
 for name in ['#scoreCsv','#traceCsv','#proofCsv']:
  with page.expect_download() as ev:page.click(name)
  download=ev.value;txt=Path(download.path()).read_text(encoding='utf-8-sig');checks[name]=len(txt.splitlines());assert len(txt.splitlines())=={'#scoreCsv':81,'#traceCsv':521,'#proofCsv':8}[name]
 page.set_viewport_size({'width':375,'height':812});page.click('#reportLink');page.wait_for_timeout(300);page.screenshot(path=D/'review'/('mobile-score-'+mode+'.png'));assert page.evaluate('document.documentElement.scrollWidth')<=375
 page.click('#phoneA');page.click('#h1');page.wait_for_function('()=>document.querySelector("#state").textContent==="播放中" && Number(document.querySelector("#signal").dataset.peak)>0');page.click('#remote');page.wait_for_function('()=>document.querySelector("#state").textContent==="已暂停"');assert not errors
 print('pass',checks,len(scenario),mode);(D/'evidence'/('report-ui-'+mode+'.json')).write_text(json.dumps(dict(scenarios=scenario,csv=checks,errors=errors),ensure_ascii=False,indent=2),encoding='utf8');b.close()
