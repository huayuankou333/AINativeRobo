from pathlib import Path
import gzip,base64
D=Path(__file__).resolve().parent;w=D/'web'
def read(f):return (D/f).read_text(encoding='utf8').strip()
s=gzip.decompress((w/'base.html.gz').read_bytes()).decode()
control=read('runtime/rig.js')+'\n'+read('web/control.js').replace('%%WASM%%',base64.b64encode((D/'runtime/echo.wasm').read_bytes()).decode()).replace('%%PROJECTION%%',read('web/projection.js'))
for key,sub in [('THEME',read('web/theme.html')),('TESTS',read('web/tests.html')),('DECK',read('web/deck.html')),('CONTROL',control)]:
 token='%%'+key+'%%';assert s.count(token)==1;s=s.replace(token,sub)
(D/'review').mkdir(exist_ok=True);(D/'review/Echo.html').write_bytes(s.encode())
