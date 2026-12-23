'use strict';
// An enabled launcher uses two immutable source witnesses, exact #715 blank.cjs and this file.
// No standalone CLI parameters, user profile, account, external domain, GPU performance or FPS.
const fs=require('node:fs'),{spawn}=require('node:child_process'),{once}=require('node:events');
const {ORIGIN,start,goodURL}=require('./loopback.cjs');
const stock=require('./blank.cjs'),VER='Chrome/154.0.8037.97',BIN='/opt/google/chrome/chrome',P='LL715A2:';
function need(x){if(!x)throw Error('qualification refused')}
function confinement(pid){const s=fs.readFileSync('/proc/'+pid+'/status','utf8'),f=k=>s.match(new RegExp('^'+k+':\\s*(.*)$','m'))?.[1]?.trim();return /^0+$/.test(f('CapEff'))&&f('NoNewPrivs')==='1'&&f('Seccomp')==='2'&&f('Uid').split(/\s+/).every(x=>Number(x)>0)}
function message(args){if(!Array.isArray(args))return null;const found=args.filter(a=>a.type==='string'&&typeof a.value==='string'&&a.value.startsWith(P));if(!found.length)return null;need(found.length===1&&found[0].value.length<=8192);return JSON.parse(found[0].value.slice(P.length))}
async function proof(){need(process.argv.length===2&&process.getuid()>0&&confinement('self')&&fs.readdirSync('/sys/class/net').sort().join()==='lo'&&!fs.existsSync('/tmp/profile'));
 need(Object.keys(process.env).every(k=>['HOME','PATH','DISPLAY','XAUTHORITY','LANG','TMPDIR'].includes(k))&&process.env.DISPLAY===':98');
 const local=await start(),c=spawn(BIN,stock.flags,{env:process.env,stdio:['ignore','ignore','ignore','pipe','pipe']});
 let id=0,buf=Buffer.alloc(0),failure=false,session,rec=null,count=0;const q=new Map();
 function abort(){failure=true;for(const {no} of q.values())no(Error('pipe'));q.clear()}
 function call(method,params={},sessionId){return new Promise((ok,no)=>{if(failure){no(Error('closed'));return}const n=++id;q.set(n,{ok,no});c.stdio[3].write(JSON.stringify({id:n,method,params,sessionId})+'\0')})}
 c.on('error',abort);c.on('exit',abort);
 c.stdio[4].on('data',bytes=>{try{buf=Buffer.concat([buf,bytes]);need(buf.length<1024*1024);let at;
  while((at=buf.indexOf(0))>=0){const m=JSON.parse(buf.subarray(0,at));buf=buf.subarray(at+1);
   if(m.id&&q.has(m.id)){const a=q.get(m.id);q.delete(m.id);m.error?a.no(Error('CDP refused')):a.ok(m.result);continue}
   if(!session||m.sessionId!==session)continue;
   if(m.method==='Network.requestWillBeSent')need(goodURL(m.params.request.url));
   if(m.method==='Runtime.exceptionThrown'||m.method==='Inspector.targetCrashed')throw Error('renderer');
   if(m.method==='Runtime.consoleAPICalled'){const hit=message(m.params.args);if(hit!==null){need(++count===1&&m.params.type==='log');rec=hit}}
  }}catch{abort();c.kill('SIGKILL')}});
 const until=Date.now()+36500;const sleep=ms=>new Promise(r=>setTimeout(r,ms));
 async function evaluate(expression){const z=await call('Runtime.evaluate',{expression,returnByValue:true},session);need(!z.exceptionDetails);return z.result.value}
 async function procs(){need((await call('SystemInfo.getInfo')).gpu?.auxAttributes?.sandboxed===true);const list=(await call('SystemInfo.getProcessInfo')).processInfo;for(const role of ['renderer','gpu']){const xs=list.filter(x=>x.type.toLowerCase()===role);need(xs.length&&xs.every(x=>Number.isInteger(x.id)&&x.id>0&&confinement(x.id)))}}
 async function load(url){const r=await call('Page.navigate',{url},session);need(!r.errorText);for(;;){need(!failure&&Date.now()<until);try{if(await evaluate('location.href')===url)return}catch{}await sleep(20)}}
 try{
  await once(c,'spawn');need(fs.readlinkSync('/proc/'+c.pid+'/exe')===BIN&&stock.execOK(fs.readFileSync('/proc/'+c.pid+'/cmdline')));
  need((await call('Browser.getVersion')).product===VER&&stock.effectiveOK((await call('Browser.getBrowserCommandLine')).arguments));
  const t=await call('Target.createTarget',{url:'about:blank'});session=(await call('Target.attachToTarget',{targetId:t.targetId,flatten:true})).sessionId;
  await call('Network.enable',{},session);await call('Runtime.enable',{},session);await call('Page.enable',{},session);
  await load(ORIGIN+'/cap');const f=await evaluate(`(()=>{try{let b=new WebAssembly.Memory({initial:1,maximum:1,shared:true}).buffer;const c=document.createElement('canvas');c.width=c.height=1;const g=c.getContext('webgl2');if(!g)return null;const x=g.getExtension('WEBGL_debug_renderer_info');g.clearColor(1,0,1,1);g.clear(g.COLOR_BUFFER_BIT);const a=new Uint8Array(4);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,a);return {isolated:window.crossOriginIsolated===true,secure:isSecureContext,shared:b instanceof SharedArrayBuffer,worker:typeof Worker==='function',gl:{v:g.getParameter(g.VERSION),r:x&&g.getParameter(x.UNMASKED_RENDERER_WEBGL),p:[...a],active:!g.isContextLost(),err:g.getError()}}}catch{return null}})()`);
  need(f?.isolated&&f.secure&&f.shared&&f.worker&&stock.glOK(f.gl)&&local.seen.has('cap')&&!local.bad());await procs();
  local.unlock();await load(ORIGIN+'/game.html');while(rec===null){need(!failure&&!local.bad()&&Date.now()<until);await sleep(20)}
  await procs();need(!failure&&!local.bad()&&count===1&&Date.now()<until&&['/game.js','/game.wasm','/game.pck'].every(x=>local.seen.has(x)));
  return {schema:'LL715A2-container',browser:VER,software:f.gl.r,capability:true,receipt:rec,gameplayFPS:null};
 }finally{c.kill('SIGKILL');local.server.closeAllConnections();local.server.close()}
}
module.exports={message};
if(require.main===module)proof().then(v=>process.stdout.write(JSON.stringify(v))).catch(()=>{console.error('Isolated synthetic receipt unavailable');process.exit(2)});
