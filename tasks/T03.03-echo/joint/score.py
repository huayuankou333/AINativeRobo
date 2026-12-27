"""v2 revision 34: audited evidence ledger. Engineering review, not a blind universal grader.
Only compute totals after validating the captured run. P/F/M/? = pass, fail, missing submission, unmeasured.
"""
import json,hashlib,csv,math
from pathlib import Path
from fractions import Fraction as Q
D=Path(__file__).resolve().parent; E=D/'evidence';H=E/'hardware/A/test'
def read(p):return json.loads(p.read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def score():
 for row in (E/'versions.txt').read_text().splitlines():
  key,src=row.split();assert sha(D/src)==key,src
 for k,digest in read(D/'test/frozen.json').items():assert sha(D/k)==digest
 target=sha(D/'firmware/bin/firmware.bin');assert all(s.split()[0].lower()==target for s in (E/'esp-compare.txt').read_text().splitlines()) and len((E/'esp-compare.txt').read_text().splitlines())==2
 assert all('[SUCCESS]' in (E/f'esp-{k}.log').read_text(encoding='utf8') for k in ['A','B'])
 rebuilt=read(E/'rebuild.json');core=read(E/'core/summary.json');assert core['passed']==core['cases']==50 and core['wasm']==sha(D/'runtime/echo.wasm') and core['nativeComparisons']==386635
 assert len(rebuilt['repeat_cxx'])==13 and len(rebuilt['step_halving'])==5 and rebuilt['wire_negative']['open_current_Arms']<1e-7
 assert read(E/'summaryA8.json')==read(E/'summaryB8.json');joint={r['case']:r for r in read(E/'summaryA8.json')}
 for name,x in joint.items():
  for k in 'AB':assert sha(E/('joint'+k)/name/'trace.csv')==rebuilt['trace_hashes'][name]
  assert x['iterations'][-1]['delta_A']<.0001 and x['pass_diagnostic']==all(x['checks'].values())
 assert [n for n,r in joint.items() if not r['pass_diagnostic']]==['unknown']
 assert joint['unknown']['cmds'][-1][1]==-1 and joint['remote']['cmds'][-1][1]==1
 assert joint['sag']['iterations'][-1]['edges_ms']==[284,300] and joint['sag']['iterations'][0]['edges_ms']==[284]
 assert 'PASS: ECHO T03.03' in (E/'logs/core.log').read_text(encoding='utf8')
 for p in ['geometry','linked','mechanics','rated','pins']:assert read(H/(p+'.json'))==read(E/('hardware/B/test/'+p+'.json'))
 m=read(H/'mechanics.json');g=read(H/'geometry.json');geom=read(H.parent/'results.json');w=g['wires'];p=read(H/'pins.json');l=read(H/'linked.json');drc=read(H/'drc.json');a=read(H/'rated.json');b=a['battery'];probe=read(E/'probes.json')
 assert m['valid']==g['objects']==149 and not m['overlap_mm3'] and math.prod(m['overall_mm'])<=2100000 and g['solids']==664 and len(m['buttons'])==3
 assert max(g['key_and_LED_window_intrusion_mm3']+[g['USB_window_intrusion_mm3']])<1e-5 and g['grille_sampled']==349
 assert geom['assembly_core']['clear']==4 and geom['blocked_control']['clear']==3 and max(geom['bare_vs_core_mm3'])<1e-5
 assert len(w)==p['ends']==9 and sum(x['cut_mm'] for x in w)==503 and max(x['step_bounds_delta_mm'] for x in w)<.001
 assert p['pin_checks']==115 and len(l['gpio'])==10 and not drc['schematic_parity']+drc['unconnected_items']+drc['violations'] and not any(s['violations'] for s in read(H/'erc.json')['sheets'])
 assert len(a['sweep'])==27 and len(b)==6 and m['margin_after_3p5mm_mm']>0 and probe['timeout']['transitions']==4 and probe['low']['transitions']==6
 assert joint['control']['checks']['louder'] and joint['control']['checks']['back'] and joint['disconnect']['windows'][-1]['ratio']>10 and joint['handoff']['windows'][-1]['ratio']>10
 assert not read(D/'baseline/evidence/summaryA8.json')[5]['checks']['timeout'] and joint['retry']['checks']['timeout']
 # Categories correspond to every semicolon-separated requirement, never to counts of executions.
 rows=[]
 def put(key,group,budget,status,items,note):
  items=items.split('；');assert len(items)==len(status) and all(x in 'PFM?' for x in status),(key,status,items)
  unit=Q(budget,len(items));rows.append(dict(key=key,title=group,max=budget,earned=float(unit*status.count('P')),known=float(unit*(len(status)-status.count('?'))),status=status,items=items,note=note))
 put('R1','结构重建',2,'P','生成装配并独立导入','两次由 CadQuery 生成，独立 OpenCascade 回读 664 个实体。')
 put('R2','板图重建',2,'P','解析工程并重导网表与板框','KiCad 9.0.9 重新填铜并导出 XML 和板体 STEP。')
 put('R3','线束重建',2,'P','复建实体与端点','逐线表与路径独立扫掠 9 条线，逐条核对 STEP 包围盒。')
 put('R4','固件重建',2,'P','编译目标并启动测试入口','本地两次干净构建 ESP32 二进制一致；远端同源主机程序启动，非上板。')
 put('R5','重复一致性',2,'P','接口、安装与关键输出一致','A / B 两份硬件重建、独立主机重编与 13 份逐毫秒轨迹一致。')
 put('C1','几何需求',4,'PPP?','整机包络；必需功能件；功能孔槽；改尺寸后接口','包络约 1.61 L；检查主板四孔、三键、两灯、USB 窗和 349 个网孔。未改尺寸。')
 put('C2','配合与干涉',4,'PPP?','板孔对柱；端口对开口；非接触件无超限穿透；电池和单元可靠定位','247 对实体求交无超限；排除表面金属和开关脚，未验证夹持力。')
 put('C3','运动与操作',4,'P?P?','键帽触发；松开回位；振膜余量；插头扫掠','三键各 5 个位置；0.25 mm 间隙加假设 0.25 mm 触发行程。3.5 mm 后仍余 1.4 mm。')
 put('C4','制造维护',3,'???','工艺壁厚；最坏公差；拆装维护','没有冻结的制造公差和工具可达性检查。')
 put('P1','电气意图',4,'P??P','功能链；供电和电平；引脚及必要外围；固件引脚','115 个设计意图引脚与 10 个 GPIO 对应；未覆盖所有器件额定值和外围。')
 put('P2','图板与制造',4,'PPPP','ERC；图板一致；连通与短路；DRC','原板规则下四项均为零问题；另造开路、短路板均被检出。')
 put('P3','布局质量',4,'????','去耦；参考平面；铜宽与大电流；天线及禁布','有线阻提取，无四类全板阈值与判定。')
 put('P4','带载电气',3,'?P?','峰值电源轨；保护动作；摆幅和电流','负载拉低 ADC 后按原板阈值关断；只验证固件欠压策略，未验证稳压和功放额定值。')
 put('W1','线束端点',3,'PPP','端子身份；极性及信号；回路完整性','9 根逐一核板端、远端和极性；BTL 正负端不接公共地。')
 put('W2','线束路径',3,'P??','外径扫掠；弯曲规格；合盖不夹线','静态扫掠已查。每根 1200 点，按 3 倍外径最小余量 0.415 mm，仅为经验值。')
 put('W3','装配余量',2,'P?','裁线与端接余量；插拔和应力释放','合计 503 mm，逐线按曲线加 15.05 mm 向上取整。未验插拔应力。')
 put('W4','带载能力',2,'??','载流额定值；最坏压降预算','已纳入 15.13 mΩ 扬声器线阻，缺端子接触电阻与线规额定证据。')
 put('I1','首次使用',4,'PP??','进入发现；设备识别；用户确认连接；理解下一步','SDK 替身读到广播名、可发现模式，在三个名称中选中目标并接入 B。未做真机配对或真人理解测试。')
 put('I2','日常控制',4,'PPPP','播放；暂停；音量与边界；误触和长按','按键毛刺、长按切歌、档位饱和和实测命令方向均有主机记录。')
 put('I3','反馈真实性',4,'PPP?','连接可辨；等待与播放可辨；低电可辨；失败后知道下一步','核对 D2 灯序与面板开口。双闪可保持，但不能证明用户知道如何重试。')
 put('I4','异常恢复',5,'PPFPP','断连恢复；欠压恢复；手机暂停后机身续播；超时重试；换人','正常通知下能续播；丢失暂停通知时，同一次短按变成暂停。该项按最差变体计零。')
 put('I5','用户实验',3,'???','首次成功率；操作步数；恢复用时','没有独立用户样本。自动化点击不替代真人实验。')
 put('F1','端到端行为',8,'PP?P','首次播出；音量改变输出；暂停残留达标；恢复后的内容身份','检测驱动端与振膜速度，恢复数据后核对 500 / 750 Hz。未恢复的通知缺失故障计 I4，未另扣音源身份。静音门限未校准。')
 flags=lambda vals:''.join('P' if v else 'F' for v in vals)
 put('F2','电声表现',6,flags([a['min_dB120']>=67,a['min_mid_mean_dB']>=73,a['max_ripple_dB']<=7]),'120 Hz ≥ 67 dB；中频均值 ≥ 73 dB；带内波动 ≤ 7 dB','27 个组合最差分别为 %.2f、%.2f、%.2f dB。1 m 半空间小信号估算。'%(a['min_dB120'],a['min_mid_mean_dB'],a['max_ripple_dB']))
 put('F3','便携供能',6,flags([min(x['hours'] for x in b)>=6,min(x['usb_net_A_approx'] for x in b)>0])+'?','满档 ≥ 6 h；USB 净充电；插拔不误播不重启','最差估算 %.3f h，净充电余量 %.4f A。仅模拟电源有效位，未验证完整插拔瞬态。'%(min(x['hours'] for x in b),min(x['usb_net_A_approx'] for x in b)))
 put('F4','极限与保护',6,flags([a['max_excursion_mm']<=2.35 and a['max_excursion_mm']<m['grille_rest_mm']])+'??','行程和防撞；压力削顶；保护后衰减时限','振膜最差峰值 %.3f mm；临时诊断窗不充当正式削顶与静音判据。'%a['max_excursion_mm'])
 put('F5','成本与采购',4,'M?','全套采购依据；整机不超过 150 元','没有全套可核报价，采购证据不得分；预算未核算，不将缺价当零。')
 dims=[]
 for k,n,cap in zip('RCPWIF',['工程重建','结构 CAD','电路与 PCB','板外线束','产品交互','整机功能'],[10,15,15,10,20,30]):
  current=[r for r in rows if r['key'].startswith(k)];assert sum(r['max'] for r in current)==cap
  dims.append(dict(id=k,name=n,max=cap,earned=sum(r['earned'] for r in current),known=sum(r['known'] for r in current)))
 earned=sum(g['earned'] for g in dims);known=sum(g['known'] for g in dims)
 report=dict(rule='NL2Hardware v2 草案 · 飞书修订 34',earned=earned,known=known,pending=100-known,confirmed_zero=known-earned,formal_score=None,verdict='未通过：手机暂停通知丢失时一次续播失败。正式总分待校准。',dims=dims,rows=rows,core=core['passed'],joint=sum(r['pass_diagnostic'] for r in joint.values()),count=len(joint),wasm=core['wasm'],target=target)
 (E/'score.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8');print('earned',earned,'known',known,'pending',100-known,'confirmed zero',known-earned)
 with (E/'score.csv').open('w',encoding='utf-8-sig',newline='') as f:
  c=csv.writer(f);c.writerow(['组别','要求','满分','已获分','判定','证据说明']);
  for r in rows:
   for k,label in zip(r['status'],r['items']):
    value=r['max']/len(r['items']);c.writerow([r['key'],label,value,value if k=='P' else ('' if k=='?' else 0),{'P':'通过','?':'待验证','F':'失败','M':'漏交'}[k],r['note']])
 return report
if __name__=='__main__':score()
