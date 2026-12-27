from pathlib import Path
import gzip,base64,json,csv
from score import score
D=Path(__file__).resolve().parent;w=D/'web';E=D/'evidence';S=score()
def read(f):return (D/f).read_text(encoding='utf8').strip()
s=gzip.decompress((w/'base.html.gz').read_bytes()).decode()
control=read('runtime/rig.js')+'\n'+read('web/control.js').replace('%%WASM%%',base64.b64encode((D/'runtime/echo.wasm').read_bytes()).decode()).replace('%%PROJECTION%%',read('web/projection.js'))
series={}
for rec in json.loads((E/'summaryA8.json').read_bytes()):
 n=rec['case'];rows=csv.DictReader((E/'jointA'/n/'trace.csv').read_text().splitlines());data=[[int(r['adc_equiv_mV']),int(r['amp']),round(1000*float(r['coil_Arms']),4),int(r['phase']),round(float(r['peak_mm']),6)] for r in rows];series[n]=dict(data=data,ok=rec['pass_diagnostic'])
js=read('web/report.js').replace('%%RUNS%%',json.dumps(series,separators=(',',':'))).replace('%%SCORE%%',json.dumps(S,ensure_ascii=False)).replace('%%CSV%%',json.dumps((E/'score.csv').read_text(encoding='utf-8-sig'),ensure_ascii=False))
page=read('web/tests.html');at=page.index('<details id="lab"');page=page[:at]+read('web/report.html').split('<div class="box" id="traces">')[0]+page[at:]+'<div class="box" id="traces">'+read('web/report.html').split('<div class="box" id="traces">')[1]
for key,sub in [('THEME',read('web/theme.html')+read('web/report-style.html')),('TESTS',page),('DECK',read('web/deck.html')),('CONTROL',control)]:
 token='%%'+key+'%%';assert s.count(token)==1;s=s.replace(token,sub)
s=s.replace('<span>T03.03 · 固件交互仿真</span>',f'''<a href="#scores" id="reportLink"><b>已获 {S['earned']:.2f} 分</b><em>整机未通过</em> 评测详情 <i>↓</i></a>''').replace('</script></html>','</script><script>'+js+'</script></html>').replace('T03.03 / 双人共享音箱','T03.03 / 双人共享音箱 · 联合仿真评测')
s=s.replace('<div class="box"><div class="row"><h2>03　按键','<details class="historical"><summary>历史工程数据 · T03-Board-02（不计入本轮得分）</summary><div class="box"><div class="row"><h2>03　按键').replace('<p>仅供研究评审。','</details><p>仅供研究评审。')
assert '%%' not in s and 'id="reportLink"' in s and 'id="casePick"' in s
from panel_report import render_page
s=render_page(s)
(D/'review').mkdir(exist_ok=True);(D/'review/Echo.html').write_bytes(s.encode())
