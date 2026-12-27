const fs=require('fs'),path=require('path'),crypto=require('crypto'),cp=require('child_process');
process.chdir(path.resolve(__dirname,'..'));
const PhoneRig=require('../runtime/rig.js');
const opts=process.argv.slice(2),step=opts.includes('--coarse')?2:1;
const wasm=new WebAssembly.Module(fs.readFileSync(process.env.ECHO_WASM||'runtime/echo.wasm'));
const dest=process.env.OUT||'evidence';fs.mkdirSync(dest,{recursive:true});
const hash=x=>crypto.createHash('sha256').update(fs.readFileSync(x)).digest('hex');
const groups=opts.includes('--dev')?['public']:['public','acceptance','stress'];
let frozen=JSON.parse(fs.readFileSync('test/frozen.json'));
const cases=groups.flatMap(g=>{let f=`test/${g}.json`;if(frozen[f]!==hash(f))throw Error('changed '+f);return JSON.parse(fs.readFileSync(f))});
let evidence=[],csv=['id,split,group,name,result,checks,sim_ms,failures'];
function run(c){
 const log=[],checks=[],fail=[],native=process.env.NATIVE;let lines=[],expect=[],prev;
 let guarded=0,protect=false;const issues=new Set();let r;
 const recorder=(row,output)=>{if(row[0]-((prev??-100000))<0)throw Error('clock');prev=row[0];if(native){lines.push(row.join(' '));if(output)expect.push(output.join(','))}
  if(!output)return;
  guarded++;let [cmd,phase,p,v,en,lamp,mem,epoch,token,to,a,b]=output;
  if(row[2]<3520)protect=true;if(row[2]>=3650)protect=false;
  function flag(reason){if(!issues.has(reason)){fail.push(`${row[0]}:${reason}`);issues.add(reason)}}
  if(en&&(!p||protect&&!row[3]||phase!==4))flag('unsafe_amp');
  if(v<0||v>3||![0,1].includes(lamp))flag('bad_io');
  if(!en&&(a||b))flag('muted_pcm');
  if((a&&p!==1)||(b&&p!==2))flag('foreign_pcm');
  if(en&&r&&r.w.sample(p,epoch-1,12345,12345))flag('old_epoch');
  if((phase===9||phase===10)&&lamp)flag('awake_lamp');
 };
 r=new PhoneRig(wasm,recorder);const advance=ms=>r.advance(ms,step);
 const check=(key,res)=>{let actual=r.state;checks.push([r.now,key,!!res,r.pcm(),actual.phase]);if(!res)fail.push(`${r.now}:${key}`)};
 function test(key){const s=r.state, x=r.pcm(),v=[2048,4096,7000,11000][s.level];
  const assertions={a:s.owner===1,b:s.owner===2,none:!s.owner,find:s.phase===0&&!s.saved,ready:s.phase===2,paused:s.phase===5,pending:s.phase===3,timeout:s.phase===7,gap:s.phase===6,low:s.phase===8,sleep:s.phase===9,off:s.phase===10,mute:x===0&&!s.amp,silence:x===0&&s.amp,
   musicA:s.owner===1&&s.amp&&s.phase===4&&x===Math.trunc(20000*v/65536),musicB:s.owner===2&&s.amp&&s.phase===4&&x===Math.trunc(-16000*v/65536),onePlay:r.cmds.filter(x=>x[1]===1).length===1};
  if(/^v[0-3]$/.test(key))return check(key,s.level===Number(key[1]));
  if(/^song[0-2]$/.test(key))return check(key,r.song[s.owner]===Number(key[4]));
  if(!(key in assertions))throw Error('unknown '+key);check(key,assertions[key]);
 }
 const actions={k:[2,52],p:[4,52],m:[1,52],swap:[2,950],power:[2,2500],next:[4,800],prev:[1,800],forget:[5,1500],blip:[2,4]};
 for(let item of c.script.split(' ')){
  const [op,arg]=item.split(':'),s=r.state;
  if(op.startsWith('!')){test(op.slice(1));continue}
  if(op==='wait'){advance(+arg);continue}
  if(actions[op])r.button(...actions[op]);
  else if(op==='a'||op==='b')r.offer(op==='a'?1:2);
  else if(op==='boot')r.boot();
  else if(op==='hold')r.setKey(2);
  else if(op==='release')r.setKey(0);
  else if(op==='bounce'){for(let m of [2,0,2,0]){r.setKey(m);advance(3)}r.button(2,65)}
  else if(op==='plug'||op==='unplug')r.usb=op==='plug';
  else if(['mv','low','good'].includes(op))r.mv=op==='low'?3440:op==='good'?3900:+arg;
  else if(['drop','slow','late','nostream'].includes(op))r.fail=op;
  else if(['off','remotePause','remotePlay','vol','stall','resume','dry','wet','silence'].includes(op))r.remote(op,+arg);
  else if(op==='stalePause')r.tick(4,3-s.owner,0,s.sid-2);
  else if(op==='foreign'||op==='oldFrame')check(op,r.w.sample(op==='foreign'?3-s.owner:s.owner,op==='foreign'?s.sid:s.sid-2,18000,18000)===0);
  else throw Error('unknown '+op);
  advance(150);
  if(!r.state.amp&&r.pcm()!==0)check('leak',false);
 }
 if(native){let result=cp.spawnSync(native,[],{input:lines.join('\n')+'\n',encoding:'utf8',maxBuffer:64*1024*1024});if(result.status!==0)throw Error(result.stderr||result.error);let actual=result.stdout.trim().split(/\r?\n/);if(actual.length!==expect.length||actual.some((x,i)=>expect[i]!==x))throw Error('native mismatch '+c.id)}
 const record={...c,pass:!fail.length,fail,checks,guarded,time:r.now,nativeComparisons:expect.length,trace:r.trace};evidence.push(record);
 csv.push([c.id,c.split,c.group,c.name,fail.length?'FAIL':'PASS',checks.length,r.now,fail.join('|')].join(','));if(fail.length)console.log(c.id,c.name,fail.join(' '));
}
for(let c of cases)run(c);
const summary={wasm:hash(process.env.ECHO_WASM||'runtime/echo.wasm'),step,cases:cases.length,passed:evidence.filter(x=>x.pass).length,checks:evidence.reduce((n,e)=>n+e.checks.length,0),guarded:evidence.reduce((n,e)=>n+e.guarded,0),nativeComparisons:evidence.reduce((n,e)=>n+e.nativeComparisons,0),groups:Object.fromEntries(groups.map(g=>[g,[evidence.filter(e=>e.split===g&&e.pass).length,cases.filter(c=>c.split===g).length]]))};
console.log(summary);for(let [n,d] of Object.entries({summary,traces:evidence}))fs.writeFileSync(`${dest}/${n}.json`,JSON.stringify(d,null,2));fs.writeFileSync(`${dest}/results.csv`,'\uFEFF'+csv.join('\n')+'\n');if(cases.length!==summary.passed)process.exitCode=1;
