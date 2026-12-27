// Supplementary indicator / edge probes. Not part of the frozen 50.
const fs=require('fs'), path=require('path'), assert=require('assert');process.chdir(path.resolve(__dirname,'..'));
const PhoneRig=require('../runtime/rig.js'), moduleW=new WebAssembly.Module(fs.readFileSync('runtime/echo.wasm'));
const probes={};function lamp(name,setup,phase,edges,minOn,maxOn){
 const r=new PhoneRig(moduleW);setup(r);let bits=[];
 for(let t=0;t<1600;t++){const s=r.state;assert.strictEqual(s.phase,phase,name);bits.push(s.lamp);r.advance(1)}
 const transitions=bits.filter((x,i)=>x!==bits[(i+1599)%1600]).length,lit=bits.reduce((a,b)=>a+b,0);
 assert(transitions===edges&&lit>=minOn&&lit<=maxOn,name);probes[name]={phase,lit_ms:lit,transitions,at_10ms:bits.filter((x,i)=>i%10===0).join('')};
}
lamp('discover',r=>{},0,2,450,650);lamp('connected',r=>r.offer(1),2,0,1600,1600);
lamp('playing',r=>{r.offer(1);r.button(2);r.advance(200)},4,2,1400,1570);
lamp('handoff',r=>{r.offer(1);r.button(2,950)},11,8,750,850);
lamp('waiting',r=>{r.offer(1);r.fail='drop';r.button(2)},3,16,700,900);
lamp('timeout',r=>{r.offer(1);r.fail='drop';r.button(2);r.advance(2200)},7,4,200,300);
lamp('low',r=>{r.mv=3440;r.tick()},8,6,220,310);lamp('off',r=>r.button(2,2500),10,0,0,0);
const r=new PhoneRig(moduleW);r.offer(1);r.button(2);r.advance(300);assert(r.pcm());r.remote('dry');while(r.state.amp)r.advance(1);const lostAt=r.now;r.advance(3400);assert.strictEqual(r.state.phase,7);r.button(2);r.advance(200);assert(r.pcm());r.button(2,950);r.advance(14900);assert.strictEqual(r.state.phase,11);r.advance(1300);assert.strictEqual(r.state.owner,1);assert(!r.state.amp);probes.transfer_expired={reconnected:r.state.owner,amp:r.state.amp};
for(const ms of [1,4,8,11,12,13,14]){const x=new PhoneRig(moduleW);x.offer(1);x.button(2,ms);x.advance(150);assert.strictEqual(!!x.pcm(),ms>=12);probes['contact_'+ms]=x.state.amp;}
// Exercise every audio value in a 2048 sample block including full-scale limits.
let count=0;for(const p of [1,2])for(let level=0;level<4;level++){
 const x=new PhoneRig(moduleW);x.offer(p);x.button(2);x.advance(150);x.remote('vol',level);const a=new Int32Array(x.w.memory.buffer,x.w.block(),2048);
 const input=Array.from({length:2048},(_,i)=>Math.round(i*65535/2047)-32768);
 for(let [peer,epoch,legal] of [[p,x.state.sid,true],[3-p,x.state.sid,false],[p,x.state.sid-1,false]]){
  a.set(input);x.w.process(peer,epoch,2048);for(let i=0;i<2048;i++){assert(a[i]===(legal?Math.trunc(input[i]*[2048,4096,7000,11000][level]/32768):0));count++;}
 }
}
probes.audio_samples=count;fs.writeFileSync('evidence/probes.json',JSON.stringify(probes,null,2));console.log('PASS: 8 lamp profiles, handoff expired, 7 key widths,',count,'PCM samples');
