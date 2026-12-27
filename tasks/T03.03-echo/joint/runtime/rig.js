// Phone and power fixture only. No access to the Engine's private state.
class PhoneRig {
 constructor(wasm,record){
  this.w=new WebAssembly.Instance(wasm,{}).exports;this.record=record;
  this.now=0;this.mv=3900;this.usb=false;this.key=0;this.online=[false,false,false];this.song=[0,0,0];this.log=[];this.trace=[];this.cmds=[];this.fail='';this.boot(0);
 }
 get state(){let w=this.w.readout;return {phase:w(0),owner:w(1),level:w(2),amp:w(3),lamp:w(4),saved:w(5),sid:w(6),token:w(7)}}
 boot(saved=this.w.readout(5)){
  this.w.reset(saved,this.now);this.record?.([this.now,0,0,0,-1,0,saved,0,0]);this.queue=[];this.key=0;this.fail='';this.feed=null;this.note('BOOT');this.tick();
 }
 note(msg){this.log.unshift([this.now,msg]);this.log.length=Math.min(this.log.length,80)}
 later(delay,f){this.queue.push({at:this.now+delay,f});this.queue.sort((a,b)=>a.at-b.at)}
 tick(ev=0,src=0,arg=0,sid=this.w.readout(6),id=0){
  const t=this.now,w=this.w;const input=[t,this.key,this.mv,+this.usb,ev,src,arg,sid,id];
  const cmd=w.tick(...input);if(this.record)this.record(input,[cmd,...Array.from({length:9},(_,i)=>w.readout(i)),w.sample(1,sid,14000,6000),w.sample(2,sid,-12000,-4000)]);
  const s=this.state;
  if(this.prev!==s.phase||this.lastKey!==this.key||cmd||ev&&ev!==7){
   this.trace.push({t,ev,src,key:this.key,mv:this.mv,usb:this.usb,cmd,...s});if(!this.record&&this.trace.length>600)this.trace.shift();this.prev=s.phase;this.lastKey=this.key;
  }
  if(cmd){const to=w.readout(8);this.cmds.push([t,cmd,to]);this.note(['','PLAY','PAUSE','NEXT','PREV','RECALL','RELEASE','REJECT','FORGET'][cmd]+' → '+(['—','A','B'][to]));
   if(cmd===1){const fail=this.fail;this.fail='';if(fail==='drop')return;
    this.later(fail==='late'?2700:fail==='slow'?1100:100,()=>{
     this.tick(3,to,0,s.sid,s.token);
     if(fail!=='nostream')this.begin(to,s.sid,s.token);
    });
   }else if(cmd===2||cmd===6||cmd===8){this.feed=null}
   else if(cmd===3||cmd===4)this.song[to]=(this.song[to]+(cmd===3?1:2))%3;
   else if(cmd===5&&this.online[to])this.later(60,()=>{if(this.online[to])this.offer(to)});
  }
 }
 begin(p,epoch,ack=0){this.tick(5,p,0,epoch,ack);const s=this.state;
  if(s.sid===epoch&&p===s.owner&&(!ack||ack===s.token)){this.feed={p,epoch,dry:false,silent:false};this.tick(7,p,0,epoch)}
 }
 offer(p){this.online[p]=true;this.note('LINK '+(p===1?'A':'B'));this.tick(1,p)}
 remote(op,value){const {owner:p,sid}=this.state;if(!p)return;
  if(op==='off'){this.tick(2,p);this.feed=null}
  if(op==='remotePause'){this.tick(4,p);this.tick(6,p);this.feed=null}
  if(op==='stall'){this.tick(6,p);this.feed=null}
  if(op==='remotePlay'){this.tick(3,p);this.begin(p,sid)}
  if(op==='resume')this.begin(p,sid);
  if(op==='vol')this.tick(8,p,value);
  if(this.feed&&['dry','silence','wet'].includes(op)){this.feed.dry=op==='dry';this.feed.silent=op==='silence'}
  this.note(op);
 }
 advance(ms,stride=1){const end=this.now+ms;
  while(this.now<end){this.now=Math.min(this.now+stride,end);
   while(this.queue.length&&this.queue[0].at<=this.now)this.queue.shift().f();
   const f=this.feed;if(f&&!f.dry&&this.now%10===0)this.tick(7,f.p,0,f.epoch);else this.tick();
  }
 }
 setKey(mask){this.key=mask;this.tick()}
 button(mask,duration=52){this.setKey(mask);this.advance(duration);this.setKey(0);this.advance(20)}
 pcm(){let f=this.feed;if(!f||f.dry)return 0;let l=f.silent?0:f.p===1?14000:-12000,r=f.silent?0:f.p===1?6000:-4000;return this.w.sample(f.p,f.epoch,l,r)}
}
if(typeof module!=='undefined'&&module.exports)module.exports=PhoneRig;
