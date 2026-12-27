(()=>{
const S=%%SCORE%%, runs=%%RUNS%%;
const $=id=>document.getElementById(id), stats=['通过','失败','漏交','待验'], flags={'P':'✓ ','F':'失败 · ','M':'漏交 · ','?':'待验 · '};
const bar=x=>`<i style="width:${100*x.earned/x.max}%"></i><i style="width:${100*(x.known-x.earned)/x.max}%"></i>`;
$('earned').textContent=S.earned.toFixed(2);$('legend').innerHTML=`已判 ${S.known} 分 <b>未获 ${S.confirmed_zero} 分</b> 待验证 ${S.pending} 分`;$('totalBar').innerHTML=bar({...S,max:100});
const panel=$('breakdown');
function detail(id){
 const d=S.dims.find(d=>d.id===id);$('dimName').textContent=d?`${d.id}　${d.name} · ${d.earned} 分已获，${d.max-d.known} 分待验`:'全部 27 组要求';
 $('scoreItems').innerHTML=S.rows.filter(r=>!id||r.key[0]===id).map(r=>`<div class="scoreItem"><strong>${r.key}　${r.title}　${r.earned} / ${r.max}</strong><ul>${r.items.map((t,i)=>`<li class="${r.status[i]}">${flags[r.status[i]]}${t}</li>`).join('')}</ul><p>${r.note}</p></div>`).join('');
 for(let b of $('dims').children)b.setAttribute('aria-pressed',String(b.dataset.id===id));
}
for(const d of S.dims){let b=document.createElement('button');b.className='scoreCell';b.dataset.id=d.id;b.setAttribute('aria-controls','breakdown');b.innerHTML=`<span>${d.id} ${d.name} <b>${d.earned} / ${d.max}</b></span><span class="splitbar">${bar(d)}</span><small>${d.known===d.max?'全部已判':`待验 ${d.max-d.known} 分${d.known>d.earned?` · 未获 ${d.known-d.earned} 分`:''}`}　›</small>`;b.onclick=()=>{const showAll=panel.open&&b.getAttribute('aria-pressed')==='true';detail(showAll?null:d.id);panel.open=true;panel.scrollIntoView({block:'nearest'})};$('dims').append(b)}
detail(null);panel.ontoggle=()=>{if(!panel.open)detail(null)};
function saveCsv(name,s){let url=URL.createObjectURL(new Blob(['\ufeff'+s],{type:'text/csv;charset=utf-8'})),a=document.createElement('a');a.href=url;a.download=name+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1200)}
$('scoreCsv').onclick=e=>{e.preventDefault();saveCsv('T03.03-score',%%CSV%%)};
const meta={
 sag:['负载触发欠压保护',300,'开路电压保持 3.55 V。284 ms 满档出声后，音圈负载使电池端电压下跌。300 ms 时固件采到 3.514 V，低于 3.520 V，关闭功放。去掉负载反馈则没有这次关断。'],
 unknown:['暂停通知丢失',400,'230 ms 手机停止送流，但没有暂停通知。353 ms 音箱把单击解释为取消卡顿，发出的仍是暂停命令，音圈没有恢复输出。可对比下一组正常通知。'],
 remote:['手机暂停后续播',384,'230 ms 收到暂停通知。353 ms 发出播放，384 ms 恢复输出。与漏通知的测试使用相同按键时序。'],
 retry:['无响应与重试',2150,'首次播放无响应，2093 ms 超时，2123 ms 收到停止回执。修复后仍保留超时灯语；再次按键后 2334 ms 恢复输出。'],
 control:['按键、调音与暂停',295,'毛刺不触发播放。第 2 档到第 3 档，音圈电流从约 87 mA 升到 149 mA，调回后降至原值。493 ms 关闭功放。'],
 handoff:['A 交接给 B',1520,'A 的 500 Hz 音源先停下，交接时旧机回连被拒绝。B 接入后保持静音，手动播放时在负载端识别出 750 Hz。'],
 disconnect:['断连与回连',1464,'230 ms 断开，输出关闭。重新连上后不擅自外放，手动按键后恢复 A 的测试信号。'],
 stall:['卡顿后自动恢复',321,'只有流中断，没有主动暂停。数据恢复后功放再次启用，不需要多按一次。'],
 cancel:['卡顿时主动取消',410,'323 ms 用户取消播放。即使 400 ms 数据恢复，也不会继续外放。'],
 low:['欠压与恢复',240,'外部电池模型在 230 ms 跌至 3.4 V，240 ms 检测到欠压。电量恢复后须手动续播。'],
 usb:['欠压时插拔 USB',600,'欠压后接入外电，按键续播；600 ms 拔电时重新进入保护。这里模拟的是供电有效位，不是完整充电芯片。'],
 normalusb:['正常供电切换',230,'正常播放时切换外部供电有效位，音圈持续有输出。本测试不覆盖真实热插拔复位。'],
 rated:['满档四频负载',350,'通过两次加键再播放，采集 125、250、500、800 Hz 各 40 ms 的实际数字输出。27 个参数组合中，250–630 Hz 最低均值 73.67 dB，最差续航估算 6.478 h。']};
const pick=$('casePick'),line=$('jointSeek'),canvas=$('jointPlot'),pen=canvas.getContext('2d'),names=['待连接','寻找设备','已连接','等待确认','播放','已暂停','欠流','超时','低电保护','待机','关机','交接'];let current=null,idx=0,playing=false,animId=0;
for(const [id,m] of Object.entries(meta))pick.add(new Option(`${runs[id].ok?'通过':'失败'}　${m[0]}`,id));
function stop(){playing=false;cancelAnimationFrame(animId);$('tracePlay').textContent='播放轨迹'}
function select(id){stop();pick.value=id;current=runs[id];let [name,t,note]=meta[id];$('traceTitle').textContent=name;$('caseNote').textContent=note;$('traceState').textContent=current.ok?'诊断通过':'未通过';$('traceState').className=current.ok?'':'bad';line.max=current.data.length-1;show(t)}
function show(t){idx=t;line.value=t;const s=current.data[t];$('traceRead').innerHTML=`<b id="traceTime">${t} ms</b><strong>${names[s[3]]}</strong><span>ADC ${(s[0]/1000).toFixed(3)} V</span><span>功放 ${s[1]?'开启':'关闭'}</span><span>音圈 ${s[2].toFixed(1)} mA</span><span>位移峰值 ${s[4].toFixed(3)} mm</span>`;drawJoint()}
function drawJoint(){if(!current)return;let W=canvas.clientWidth,H=canvas.clientHeight,ratio=Math.min(devicePixelRatio,2);if(!W)return;if(canvas.width!==Math.round(W*ratio)||canvas.height!==Math.round(H*ratio)){canvas.width=Math.round(W*ratio);canvas.height=Math.round(H*ratio)}pen.setTransform(ratio,0,0,ratio,0,0);pen.clearRect(0,0,W,H);const d=current.data,x0=W<470?66:94,x=i=>x0+(W-x0-19)*i/(d.length-1),row=(H-40)/3;
 const drawLine=(x1,y1,x2,y2,c)=>{pen.strokeStyle=c;pen.beginPath();pen.moveTo(x1,y1);pen.lineTo(x2,y2);pen.stroke()};
 const spans=[[Math.min(...d.map(v=>v[0]))-3,Math.max(...d.map(v=>v[0]))+3],[0,1],[0,Math.max(...d.map(v=>v[2]),1)*1.06]];
 ['ADC / V','功放','音圈 / mA'].forEach((label,k)=>{let top=row*k+11,btm=top+row-16,col=['#2872a2','#d96a32','#087965'][k],lo=spans[k][0],hi=spans[k][1],y=v=>btm-(btm-top)*(v-lo)/(hi-lo);
 pen.font='12px Arial, Microsoft YaHei';pen.fillStyle=col;pen.fillText(label,9,top+12);pen.font='11px Consolas, monospace';pen.fillText(k===0?(d[idx][0]/1000).toFixed(3):k===1?String(d[idx][1]):d[idx][2].toFixed(1),9,top+28);
 pen.lineWidth=1;drawLine(x0,btm,W-19,btm,'#c6dad4');if(k===0&&lo<3520&&hi>3520){pen.setLineDash([4,5]);drawLine(x0,y(3520),W-19,y(3520),'#c57548');pen.setLineDash([])}
 pen.beginPath();pen.strokeStyle=col;pen.lineWidth=1.7;for(let i=0;i<d.length;i++)pen.lineTo(x(i),y(d[i][k]));pen.stroke();pen.beginPath();pen.arc(x(idx),y(d[idx][k]),3.8,0,Math.PI*2);pen.fill()});
 pen.lineWidth=1;drawLine(x(idx),7,x(idx),H-29,'#294c4d77');pen.fillStyle='#57726d';pen.textAlign='center';for(let k=0;k<=4;k++){let t=Math.round(k*(d.length-1)/4);pen.fillText(t,x(t),H-12)}pen.textAlign='left';pen.fillText('ms',10,H-12);
}
pick.onchange=()=>select(pick.value);line.oninput=()=>{stop();show(+line.value)};canvas.onclick=e=>{stop();let w=canvas.clientWidth,l=w<470?66:94;show(Math.round(Math.max(0,Math.min(1,(e.offsetX-l)/(w-l-19)))*+line.max))};
$('tracePlay').onclick=()=>{if(playing)return stop();playing=true;$('tracePlay').textContent='暂停轨迹';const start=performance.now();function advance(t){if(!playing)return;let u=Math.min(1,(t-start)/6500);show(Math.max(0,Math.floor(u*line.max)));if(u===1)stop();else animId=requestAnimationFrame(advance)}animId=requestAnimationFrame(advance)};
$('traceCsv').onclick=()=>saveCsv('T03.03-'+pick.value,'ms,adc_equiv_mV,amp,coil_mArms,phase,peak_mm\n'+current.data.map((r,i)=>[i,...r].join(',')).join('\n'));
$('badJump').onclick=()=>select('unknown');new ResizeObserver(drawJoint).observe(canvas);select('sag');
})();
