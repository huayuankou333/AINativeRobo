const speaker=(()=>{
 const bytes=Uint8Array.from(atob('%%WASM%%'),c=>c.charCodeAt(0)),mod=new WebAssembly.Module(bytes);
 const label=['待连接','正在回连','已连接','等待确认','播放中','已暂停','音频中断','请求超时','低电保护','待机','已关机','等待交接'];
 const hints=['选择一部模拟手机建立连接，接着按音箱中间的橙色键播放。','正在尝试找回上次的手机。也可长按中键，交给另一位使用者。','已连接，音箱不会自动出声。按机身中键开始播放。','等待手机确认与音频数据。再按一次中键可取消。','手机暂停后，按机身中键即可续播。','按机身中键继续播放。重新连接和供电恢复不会自动播放。','正在等数据恢复。按中键可取消，避免恢复后突然出声。','没有收到有效音频，功放已关闭。按一次机身中键重试。','电量过低，已静音。接入 USB-C 或恢复电量后，手动播放。','已闲置 5 分钟。点中键唤醒，待连接后手动播放。','软件关机。点机身中键唤醒，恢复连接后再按一次播放。','原手机已退出。请在 15 秒内选择另一部手机。'];
 const ids=['—','A','B'],fmt=x=>`${Math.floor(x/60)}:${String(Math.floor(x)%60).padStart(2,'0')}`;
 const icon=p=>`<svg viewBox="0 0 24 24" width="26" height="26" fill="currentColor" aria-hidden="true"><path d="${p?'M5 4h5v16H5zM14 4h5v16h-5z':'M6 3.5v17l14-8.5z'}"/></svg>`;
 let rig,st,pos,ctx,node,analyser,last,signature='',tip='',until=0,held=null,frameTime=0,trackSeen,pcmPeak=0;
 const scope=$('signal').getContext('2d'),bins=new Uint8Array(512);
 function fresh(){rig=new PhoneRig(mod);rig.song[2]=1;st=rig.state;last=performance.now();pos=[0,0,0];trackSeen=rig.song.slice();tip='';held=null;signature='';pcmPeak=0;}
 fresh();
 function phone(){return st.owner||st.saved||1}
 function track(){return rig.song[phone()]}
 function unlock(){
  if(!ctx){ctx=new (window.AudioContext||window.webkitAudioContext)();analyser=ctx.createAnalyser();analyser.fftSize=1024;
   node=ctx.createScriptProcessor(1024,0,1);node.onaudioprocess=e=>{
    const out=e.outputBuffer.getChannelData(0),f=rig.feed;out.fill(0);pcmPeak=0;
    if(!f||f.dry)return;
    const src=music.render(ctx,rig.song[f.p]).getChannelData(0),w=rig.w,buf=new Int32Array(w.memory.buffer,w.block(),out.length);
    const rate=32000/ctx.sampleRate;let p=pos[f.p];
    for(let j=0;j<out.length;j++){buf[j]=f.silent?0:Math.round(src[Math.floor(p)%src.length]*32767);p=(p+rate)%src.length;}
    w.process(f.p,f.epoch,out.length);
    for(let j=0;j<out.length;j++){out[j]=buf[j]/32768;pcmPeak=Math.max(pcmPeak,Math.abs(buf[j]));}if(rig.w.readout(3))pos[f.p]=p;
   };node.connect(analyser);analyser.connect(ctx.destination);
  }if(ctx.state==='suspended')ctx.resume();
 }
 function sync(){const t=performance.now(),dt=Math.floor(t-last);if(dt>0){last+=dt;rig.advance(Math.min(dt,5000))}st=rig.state;}
 function say(t){tip=t;until=rig.now+2600;rig.note(t)}
 function update(){st=rig.state;for(let i of [1,2])if(trackSeen[i]!==rig.song[i]){pos[i]=0;trackSeen[i]=rig.song[i]}
  const key=[st.phase,st.owner,st.saved,st.level,rig.usb,rig.mv,rig.fail,rig.key,track(),rig.log[0]?.join(),rig.now<until?tip:'',rig.feed?.dry].join('|');
  if(key!==signature){signature=key;render();window.draw?.()}
  if($('btglow').classList.contains('lit')!==!!st.lamp){$('btglow').classList.toggle('lit',!!st.lamp);window.draw?.()}
 }
 function action(fn){unlock();sync();tip='';fn();last=performance.now();update()}
 function tap(mask,ms=52){if(held)return;action(()=>{rig.button(mask,ms);if(ms===52&&mask===2&&rig.state.phase===0)say('请先点「连接手机 A」或「连接手机 B」。')})}
 function physical(id,mask){const el=$(id);el.oncontextmenu=e=>e.preventDefault();
  el.onpointerdown=e=>{if(held||e.button!==0)return;e.preventDefault();el.setPointerCapture(e.pointerId);action(()=>{held={mask,at:rig.now,id,pointer:e.pointerId};rig.setKey(mask)})};
  el.onpointerup=e=>{if(held?.id!==id||held.pointer!==e.pointerId)return;action(()=>{const elapsed=rig.now-held.at;if(elapsed<48)rig.advance(48-elapsed);rig.setKey(0);rig.advance(16);held=null;if(rig.state.phase===0&&mask===2)say('请先点「连接手机 A」或「连接手机 B」。')})};
  el.onpointercancel=()=>{if(held?.id===id){held=null;rig.setKey(0);update()}};
  el.onclick=e=>{if(e.detail===0)tap(mask)};
 }
 for(const [name,i] of [['less',0],['toggle',1],['more',2],['h0',0],['h1',1],['h2',2]])physical(name,1<<i);
 const bind=(id,fn)=>$(id).onclick=()=>{if(!held)action(fn)};
 for(let i of [1,2])bind('phone'+ids[i],()=>{rig.offer(i);if(rig.state.owner!==i)say(st.phase===11?'原手机不能在交接窗口内抢回连接。':'未切换。请先点「交接手机」，再选另一部手机。')});
 bind('swap',()=>rig.button(2,950));bind('remote',()=>{
  if(st.amp)rig.remote('remotePause');else{
   rig.remote('remotePlay');
   if(!rig.state.amp)say('机身已取消播放授权。请先按音箱中键，再使用手机控制。');
  }
 });
 bind('stall',()=>rig.remote(st.phase===6?'resume':'stall'));
 bind('low',()=>{rig.mv=rig.mv<3520?3900:3440;rig.tick()});
 bind('plug',()=>{rig.usb=!rig.usb;rig.tick()});$('h3').onclick=$('plug').onclick;
 bind('fail',()=>{rig.fail=rig.fail?'':'drop';if(rig.fail)say('下一次播放请求将被丢弃。等待超时后按中键重试。')});
 bind('boot',()=>rig.boot());bind('offLink',()=>rig.remote('off'));bind('offUnit',()=>rig.button(2,2500));
 bind('sleep',()=>rig.advance(301000,10));bind('forget',()=>rig.button(5,1400));bind('resetLive',()=>{fresh();choose(5)});
 $('mini').onclick=()=>tap(2);$('home').onclick=$('backDeck').onclick=()=>choose(5);
 music.songs.forEach(([n],j)=>$('songs').add(new Option(n,j)));
 $('songs').onchange=e=>{const k=+e.target.value;action(()=>{rig.song[phone()]=k;pos[phone()]=0;rig.note('选曲 · '+music.songs[k][0])})};
 $('seek').oninput=()=>{pos[phone()]=Number($('seek').value)/1000*music.duration(track())*32000;progress()};
 for(let i=0;i<4;i++){let b=document.createElement('button');b.setAttribute('aria-label','手机音量 '+(i+1)+' 档');b.onclick=()=>action(()=>rig.remote('vol',i));$('levels').append(b)}
 document.addEventListener('keydown',e=>{if(e.altKey||e.metaKey||e.ctrlKey||e.target.closest('input,button,select,summary,a')||e.repeat)return;let m={' ':2,'-':1,'=':4,'+':4}[e.key];if(m){e.preventDefault();tap(m)}});
 function progress(){const x=pos[phone()]/32000;$('elapsed').textContent=fmt(x);$('seek').value=Math.floor(x/music.duration(track())*1000)}
 function render(){const {phase:q,amp:on,owner:p,level:v}=st,busy=[3,4,6].includes(q),dead=q===9||q===10;
  $('state').textContent=label[q];$('state').className=on?'active':[6,7,8].includes(q)?'alert':'';
  $('hint').textContent=tip&&rig.now<until?tip:hints[q];$('toggle').innerHTML=icon(busy);$('toggle').setAttribute('aria-label',busy?'暂停或取消':dead?'唤醒':'播放');
  $('plug').textContent=rig.usb?'拔出 USB-C':'接入 USB-C';$('plug').classList.toggle('plugged',rig.usb);
  for(let i of [1,2]){const b=$('phone'+ids[i]);b.classList.toggle('on',p===i);b.textContent=(p===i?'手机 '+ids[i]+' 已连接':'连接手机 '+ids[i]);b.setAttribute('aria-pressed',String(p===i));b.disabled=dead}
  $('btLamp').textContent=p?'手机 '+ids[p]+' 已连接':'未连接';$('btLamp').classList.toggle('lit',!!p);
  $('powerLamp').textContent=rig.usb?'USB-C 供电':q===8?'低电保护':'电池供电';$('powerLamp').className=rig.usb||q===8?'amber':'';
  $('swap').disabled=!st.saved||dead||q===8||q===11;$('remote').disabled=!on&&q!==5;$('remote').textContent=on?'手机暂停':'手机续播';
  $('stall').textContent=q===6?'恢复数据':'模拟卡顿';$('stall').disabled=!on&&q!==6;$('fail').textContent=rig.fail?'撤销无响应':'下次播放无响应';$('fail').classList.toggle('on',!!rig.fail);
  $('offLink').disabled=!p;$('offUnit').disabled=dead||q===8;$('forget').disabled=!st.saved||dead||q===8;$('sleep').disabled=!!on||dead||busy;
  $('low').textContent=rig.mv<3520?'恢复电量':'模拟低电';$('low').classList.toggle('on',rig.mv<3520);
  $('author').textContent=music.songs[track()][1];$('songs').selectedIndex=track();$('art').style.filter=`hue-rotate(${[0,116,306][track()]}deg)`;
  $('level').textContent=(v+1)+' / 4';$('length').textContent=fmt(music.duration(track()));
  Array.from($('levels').children).forEach((el,j)=>{el.classList.toggle('filled',j<=v);el.setAttribute('aria-pressed',String(j===v));el.disabled=!p||q===8});
  ['less','toggle','more'].forEach((id,i)=>$(id).classList.toggle('pressed',!!(rig.key&(1<<i))));
  $('hudText').textContent=label[q];$('hud').classList.toggle('live',!!on);[...$('meter').children].forEach((el,j)=>el.classList.toggle('lit',j<=v));
  $('readouts').textContent=`来源 ${ids[p]}　会话 ${st.sid}　USB ${+rig.usb}　VBAT ${(rig.mv/1000).toFixed(2)} V　AMP_EN ${on}`;
  $('pulses').classList.toggle('on',!!on&&(mode===5||mode===0));$('bar').hidden=mode===5;$('mini').textContent=busy?'暂停':'播放';$('now').textContent=music.songs[track()][0]+'  ·  '+label[q];
  $('guide').textContent=q===7?'点按重试':dead?'点按唤醒':'点按播放';$('btglow').classList.toggle('lit',!!st.lamp);$('usbglow').classList.toggle('lit',rig.usb);
  const translate=msg=>({BOOT:'音箱启动',remotePause:'手机暂停',remotePlay:'手机请求播放',stall:'媒体流中断',resume:'恢复媒体流',vol:'手机调整音量',off:'连接中断'}[msg]||msg.replace('PLAY →','请求播放 →').replace('PAUSE →','请求暂停 →').replace('RECALL →','尝试回连 →').replace('RELEASE →','交回连接 →').replace('REJECT →','拒绝连接 →').replace('FORGET → —','清除设备记忆').replace('LINK ','手机请求连接 · ').replace('NEXT →','下一首 →').replace('PREV →','上一首 →'));
  const events=$('events');events.replaceChildren();for(const [t,msg] of rig.log.slice(0,5)){let row=document.createElement('div'),time=document.createElement('time');time.textContent=(t/1000).toFixed(2)+' s';row.append(translate(msg),time);events.append(row)}progress();
 }
 %%PROJECTION%%
 function frame(t){requestAnimationFrame(frame);if(t-frameTime<28)return;frameTime=t;sync();update();progress();
  if(analyser)analyser.getByteFrequencyData(bins);if(!st.amp)bins.fill(0);
  scope.canvas.dataset.peak=String(pcmPeak);scope.canvas.dataset.epoch=String(st.sid);
  $('pulses').style.setProperty('--pulse',String(1+Math.min(.20,pcmPeak/28000)));
  scope.clearRect(0,0,640,96);for(let j=0;j<80;j++){let f=Math.floor(1+j*.55+Math.pow(155,j/80)),v=bins[f]/255,h=5+v*85;scope.fillStyle=v>.035?'#10796f':'#b9ceca';scope.fillRect(j*8+1,48-h/2,5,h)}
 }
 requestAnimationFrame(frame);return {render,project,color,shift};
})();
