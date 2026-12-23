'use strict';
// An enabled launcher uses two immutable source witnesses, exact #715 blank.cjs and this file.
// No standalone CLI parameters, user profile, account, external domain, GPU performance or FPS.
const fs=require('node:fs'),{spawn}=require('node:child_process'),{once}=require('node:events');
const {ORIGIN,start,goodURL}=require('./loopback.cjs');
const stock=require('./blank.cjs'),VER='Chrome/154.0.8037.97',BIN='/opt/google/chrome/chrome';
const Capture=(()=>{const PREFIX='LL723C1:',ORIGIN='http://127.0.0.1:9271',GAME=ORIGIN+'/game.html';
const relevant=s=>typeof s==='string'&&/^LL(?:715A2|723C1)(?:_|:)/.test(s);
class Capture{
 constructor(){this.phase='NEW';this.first=null;this.seen=0;this.line=null;this.frame=null;this.loader=null;this.context=null}
 bad(where){if(this.first===null)this.first=where;this.phase='HOLD';throw Error(this.first)}
 need(x,where){if(!x||this.phase==='HOLD')this.bad(where)}
 start(session,mainFrame,ms){
  this.need(this.phase==='NEW'&&typeof session==='string'&&session.length>0&&typeof mainFrame==='string'&&mainFrame.length>0&&Number.isFinite(ms),'B_ENTRY');
  this.session=session;this.frame=mainFrame;this.begin=ms;this.phase='CAP'
 }
 // Called only AFTER original isolated capability, pixel, process and route gates have passed.
 arm(){this.need(this.phase==='CAP','B_NAV');this.phase='NAV'}
 committed(session,frame,loader,url,isTop){
  if(session!==this.session||!isTop)return;
  this.need(this.phase==='NAV'&&frame===this.frame&&url===GAME&&typeof loader==='string'&&loader.length>0,'B_NAV');
  this.loader=loader;this.phase='DOCUMENT'
 }
 // Bind the Page.navigate result to the main-frame/loader which actually committed.
 navigateResult(session,frame,loader){this.need(session===this.session&&!this.navigation&&frame===this.frame&&typeof loader==='string'&&loader.length>0&&['NAV','DOCUMENT','CONTEXT'].includes(this.phase),'B_NAV');this.navigation=loader}
 contextCreated(session,id,unique,origin,defaultWorld,frame){
  if(session!==this.session||frame!==this.frame||!defaultWorld)return;
  // Old/capability contexts never arm this capture. Ignore pre-commit contexts, not their receipts.
  if(!['DOCUMENT','CONTEXT','SEEN'].includes(this.phase))return;
  this.need(this.phase==='DOCUMENT'&&origin===ORIGIN&&Number.isSafeInteger(id)&&id>0&&typeof unique==='string'&&unique.length>0,'B_WAIT');
  this.context=id;this.unique=unique;this.phase='CONTEXT'
 }
 contextLost(session,id){if(session===this.session&&this.context!==null&&(id===null||id===this.context))this.bad('B_WAIT')}
 event(session,id,type,args,ms){
  if(session!==this.session)return; // Existing CDP consumer only observes its own attached target.
  if(!Array.isArray(args))return;
  const hits=args.filter(a=>a&&a.type==='string'&&relevant(a.value));if(!hits.length)return;
  this.need(this.phase==='CONTEXT'&&id===this.context&&this.loader===this.navigation&&type==='log'&&args.length===1&&hits.length===1,'B_WAIT');
  const line=hits[0].value;
  this.need(line.startsWith(PREFIX)&&Buffer.byteLength(line,'utf8')<=8192&&line.length>PREFIX.length&&/^[\x20-\x7e]+$/.test(line)&&Number.isFinite(ms)&&ms>=this.begin&&ms-this.begin<36500,'B_WAIT');
  this.seen++;this.need(this.seen===1,'B_WAIT');this.line=line;this.phase='SEEN'
 }
 // Actual controller must repeat original process/asset/route/time checks BEFORE invoking.
 // Returns unparsed text, not a trusted receipt or an assertion of Web execution.
 finish(ms){this.need(this.phase==='SEEN'&&this.first===null&&this.seen===1&&this.loader===this.navigation&&Number.isFinite(ms)&&ms>=this.begin&&ms-this.begin<36500,'B_FINAL');this.phase='CLOSED';return this.line}
}
;return Capture})()
function need(x){if(!x)throw Error('qualification refused')}
function confinement(pid){const s=fs.readFileSync('/proc/'+pid+'/status','utf8'),f=k=>s.match(new RegExp('^'+k+':\\s*(.*)$','m'))?.[1]?.trim();return /^0+$/.test(f('CapEff'))&&f('NoNewPrivs')==='1'&&f('Seccomp')==='2'&&f('Uid').split(/\s+/).every(x=>Number(x)>0)}
// Only a nonzero exit may carry this failure frame. No exception text, URL or receipt is logged.
const BROWSER_STAGES=new Set(['B_ENTRY','B_LOOP','B_SPAWN','B_ID','B_SESSION','B_CAP','B_PROCS','B_NAV','B_WAIT','B_FINAL']);
function sayFailure(stage,cleanup){
 const code=stage==='NONE'||BROWSER_STAGES.has(stage)?stage:'B_ENTRY';
 return 'LLC1HOLD1:'+code+':'+cleanup+'\n';
}
async function proof(){
 let at='B_ENTRY',first=null,cleanup=0,local,c,closing=false,value;
 function remember(){if(!closing&&first===null)first=at}
 // Failure-only provenance is captured before cleanup; still attempt all owned releases.
 try{
 need(process.argv.length===2&&process.getuid()>0&&confinement('self')&&fs.readdirSync('/sys/class/net').sort().join()==='lo'&&!fs.existsSync('/tmp/profile'));
 need(Object.keys(process.env).every(k=>['HOME','PATH','DISPLAY','XAUTHORITY','LANG','TMPDIR'].includes(k))&&process.env.DISPLAY===':98');
 at='B_LOOP';local=await start();at='B_SPAWN';c=spawn(BIN,stock.flags,{env:process.env,stdio:['ignore','ignore','ignore','pipe','pipe']});
 const capture=new Capture();const startMs=performance.now();let id=0,buf=Buffer.alloc(0),failure=false,session,watch=false;const q=new Map();
 function abort(){if(!closing)remember();failure=true;for(const {no} of q.values())no(Error('pipe'));q.clear()}
 function call(method,params={},sessionId){return new Promise((ok,no)=>{if(failure){no(Error('closed'));return}const n=++id;q.set(n,{ok,no});c.stdio[3].write(JSON.stringify({id:n,method,params,sessionId})+'\0')})}
 c.on('error',abort);c.on('exit',abort);
 c.stdio[4].on('data',bytes=>{try{buf=Buffer.concat([buf,bytes]);need(buf.length<1024*1024);let at;
  while((at=buf.indexOf(0))>=0){const m=JSON.parse(buf.subarray(0,at));buf=buf.subarray(at+1);
   if(m.id&&q.has(m.id)){const a=q.get(m.id);q.delete(m.id);m.error?a.no(Error('CDP refused')):a.ok(m.result);continue}
   if(!session||m.sessionId!==session)continue;
   if(m.method==='Network.requestWillBeSent')need(goodURL(m.params.request.url));
   if(m.method==='Runtime.exceptionThrown'||m.method==='Inspector.targetCrashed')throw Error('renderer');
   if(m.method==='Runtime.consoleAPICalled')capture.event(session,m.params.executionContextId,m.params.type,m.params.args,performance.now());
   if(watch){
    const p=m.params;
    if(m.method==='Page.frameNavigated')capture.committed(session,p.frame.id,p.frame.loaderId,p.frame.url,!p.frame.parentId);
    if(m.method==='Runtime.executionContextCreated'){const t=p.context,a=t.auxData||{};capture.contextCreated(session,t.id,t.uniqueId,t.origin,a.isDefault===true,a.frameId)}
    if(m.method==='Runtime.executionContextDestroyed')capture.contextLost(session,p.executionContextId);
    if(m.method==='Runtime.executionContextsCleared')capture.contextLost(session,null);
   }
  }}catch{abort();try{c.kill('SIGKILL')}catch{cleanup|=1}}});
 const until=startMs+36500;const sleep=ms=>new Promise(r=>setTimeout(r,ms));
 async function evaluate(expression){const z=await call('Runtime.evaluate',{expression,returnByValue:true},session);need(!z.exceptionDetails);return z.result.value}
 async function procs(){need((await call('SystemInfo.getInfo')).gpu?.auxAttributes?.sandboxed===true);const list=(await call('SystemInfo.getProcessInfo')).processInfo;for(const role of ['renderer','gpu']){const xs=list.filter(x=>x.type.toLowerCase()===role);need(xs.length&&xs.every(x=>Number.isInteger(x.id)&&x.id>0&&confinement(x.id)))}}
 async function load(url){const r=await call('Page.navigate',{url},session);need(!r.errorText);if(watch)capture.navigateResult(session,r.frameId,r.loaderId);for(;;){need(!failure&&performance.now()<until);try{if(await evaluate('location.href')===url)return}catch{}await sleep(20)}}
  await once(c,'spawn');at='B_ID';need(fs.readlinkSync('/proc/'+c.pid+'/exe')===BIN&&stock.execOK(fs.readFileSync('/proc/'+c.pid+'/cmdline')));
  need((await call('Browser.getVersion')).product===VER&&stock.effectiveOK((await call('Browser.getBrowserCommandLine')).arguments));
  at='B_SESSION';const t=await call('Target.createTarget',{url:'about:blank'});session=(await call('Target.attachToTarget',{targetId:t.targetId,flatten:true})).sessionId;
  await call('Network.enable',{},session);await call('Runtime.enable',{},session);await call('Page.enable',{},session);
  at='B_CAP';await load(ORIGIN+'/cap');const f=await evaluate(`(()=>{try{let b=new WebAssembly.Memory({initial:1,maximum:1,shared:true}).buffer;const c=document.createElement('canvas');c.width=c.height=1;const g=c.getContext('webgl2');if(!g)return null;const x=g.getExtension('WEBGL_debug_renderer_info');g.clearColor(1,0,1,1);g.clear(g.COLOR_BUFFER_BIT);const a=new Uint8Array(4);g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,a);return {isolated:window.crossOriginIsolated===true,secure:isSecureContext,shared:b instanceof SharedArrayBuffer,worker:typeof Worker==='function',gl:{v:g.getParameter(g.VERSION),r:x&&g.getParameter(x.UNMASKED_RENDERER_WEBGL),p:[...a],active:!g.isContextLost(),err:g.getError()}}}catch{return null}})()`);
  need(f?.isolated&&f.secure&&f.shared&&f.worker&&stock.glOK(f.gl)&&local.seen.has('cap')&&!local.bad());at='B_PROCS';await procs();
  at='B_NAV';const frame=(await call('Page.getFrameTree',{},session)).frameTree.frame;need(!frame.parentId&&frame.url===ORIGIN+'/cap');capture.start(session,frame.id,startMs);capture.arm();watch=true;local.unlock();await load(ORIGIN+'/game.html');at='B_WAIT';while(capture.phase!=='SEEN'){need(!failure&&!local.bad()&&performance.now()<until);await sleep(20)}
  at='B_FINAL';await procs();need(!failure&&!local.bad()&&performance.now()<until&&['/game.js','/game.wasm','/game.pck'].every(x=>local.seen.has(x)));
  value={schema:'LL723C1-isolated-result-v1',browser:VER,software:f.gl.r,capability:true,receiptLine:capture.finish(performance.now())};
 }catch{remember()}finally{
  closing=true;
  if(c){try{if(c.kill('SIGKILL')===false&&c.exitCode===null&&c.signalCode===null)cleanup|=1}catch{cleanup|=1}}
  if(local){
   try{local.server.closeAllConnections()}catch{cleanup|=2}
   try{await new Promise((ok,no)=>local.server.close(error=>error?no(error):ok()))}catch{cleanup|=4}
  }
 }
 if(first!==null||cleanup)throw sayFailure(first===null?'NONE':first,cleanup);
 return value;
}
module.exports={};
if(require.main===module)proof().then(v=>process.stdout.write(JSON.stringify(v))).catch(e=>{
 // Exit 2 is mandatory for a diagnostic. Never forward arbitrary thrown content.
 const match=typeof e==='string'&&e.match(/^LLC1HOLD1:(NONE|B_[A-Z]+):([0-7])\n$/);
 const exact=match&&e===sayFailure(match[1],Number(match[2]))&&(match[1]!=='NONE'||match[2]!=='0');
 process.exitCode=2;process.stdout.write(exact?e:sayFailure('B_ENTRY',0),()=>process.exit(2));
});
