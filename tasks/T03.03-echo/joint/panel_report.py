"""Build a static comparison from real browser events and the two remote replays.
This adds no new application JavaScript, hardware changes or scoring rules.
"""
import csv,json,base64,hashlib,io,math,re
from pathlib import Path
D=Path(__file__).resolve().parent; P=D/'evidence/panel'
def render_page(html):
    read=lambda name:json.loads((P/name).read_bytes())
    digest=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
    ref=read('panel.json');result=read('comparison.json')
    assert hashlib.sha256(html.encode()).hexdigest()==ref['site_sha256'], 'capture build differs; do not silently re-use a previous control session'
    assert result['hashes']['joint.py']==digest(D/'joint.py') and result['hashes']['evidence/panel/panel.json']==digest(P/'panel.json')
    assert len(ref['checkpoints'])==7
    normal=result['normal'];loss=result['one_notification_lost']
    assert [normal['match_count'],loss['match_count']]==[7,4]
    traces=[list(csv.DictReader((P/f).read_text().splitlines())) for f in ['panel_ok.csv','panel_loss.csv']]
    assert len(traces[0])==len(traces[1])
    assert all(all(a[k]==b[k] for k in ('ms','keys','usb','ocv_V')) for a,b in zip(*traces))
    assert [(a['event'],b['event']) for a,b in zip(*traces) if a['event']!=b['event']]==[('3','4')]
    labels=['连接 A','中键播放','音量 ＋','音量 −','手机暂停','中键续播','中键暂停']
    states={2:'已连接',4:'播放中',5:'已暂停',6:'音频中断'}
    cells=[];out=io.StringIO();w=csv.writer(out)
    w.writerow(['操作','窗口起点 ms','窗口终点 ms（不含）','网页状态','网页档位','网页输出峰值（数字量）','正常通知状态','正常音圈 mA RMS','正常一致','丢通知状态','丢通知音圈 mA RMS','丢通知一致'])
    for i,(name,obs,a,b) in enumerate(zip(labels,ref['checkpoints'],normal['checks'],loss['checks'])):
        left,right=a['window'];assert a['window']==b['window']
        row=[name,left,right,obs['state'],obs['level'][0],obs['peak']]
        entry=f'''<tr><th scope="row">{i+1}. {name}</th><td>{obs['state']}<small>{obs['level'][0]} 档</small></td>'''
        for r,data in zip([a,b],traces):
            subset=data[left:right];val=math.sqrt(sum(float(q['coil_Arms'])**2 for q in subset)/len(subset))*1000
            assert math.isclose(val,r['current_mA'],abs_tol=1e-5)
            phase=states[r['phase_board']];row.extend([phase,f'{val:.6f}','是' if r['match'] else '否'])
            flag='' if r['match'] else ' class="diff"';ma=f'{val:.2f}' if val>=.01 else '&lt;0.01'
            entry+=f'<td{flag}>{phase}<small>{ma} mA</small></td>'
        cells.append(entry+'</tr>');w.writerow(row)
    blob=base64.b64encode(out.getvalue().encode('utf-8-sig')).decode()
    extra=(D/'web/panel-proof.html').read_text('utf8').replace('%%ROWS%%',''.join(cells)).replace('%%OBS%%',blob)
    assert html.count('<details class="historical">')==1
    final=html.replace('<details class="historical">',extra+'<details class="historical">').replace('查看失败轨迹 →</a>','查看失败轨迹 →</a>　<a class="jumpTrace" href="#panel-proof" id="proofLink">核对网页 7 步操作 →</a>')
    scripts=lambda s: re.findall(r'<script[^>]*>.*?</script>',s,flags=re.S)
    assert scripts(final)==scripts(html) and scripts(html) and '%%' not in final
    return final
