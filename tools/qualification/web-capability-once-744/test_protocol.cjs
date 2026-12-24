'use strict';
// Offline contract tests; narrow host simulation and real loopback headers,
// never a browser launch, Godot Web engine or official threaded binary.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),http=require('node:http');
const C=require('./contract.js'),S=require('./server.cjs'),R=require('./run_hosted.cjs');
let checks=0;
const ok=(v)=>{assert(v);checks++};
const eq=(a,b)=>{assert.deepEqual(a,b);checks++};
const no=v=>ok(!v);
const cap=(iso=false)=>({secure:true,top:true,isolated:iso,sab:iso,fetch:true,loopback:true});
const native=mode=>({callbacks_before_release:3,completed_callbacks:4,compute_thread:mode==='worker'?'26':'1',
 data:C.data,draws:1,headless:false,main_thread:'1',mode,ok:true,schema:1,terminal_joins:mode==='worker'?1:0,
 texture_rgba_sha:C.texture,threads:mode==='worker',unfinished_joins:0,web:true});
const base=(route)=>{const c=cap(route==='threaded'),s=C.select(route,c);
 const r={schema:1,route,status:'ready',reason:s.reason,capabilities:c,runtimeLoaded:true,engineFeatureCheck:true,heap:s.mode==='worker'?'shared':'unshared',startFulfilled:true,exitCode:0,native:native(s.mode),engineErrors:0};
 if(route==='reject')Object.assign(r,{status:'blocked',runtimeLoaded:false,engineFeatureCheck:false,heap:'unavailable',startFulfilled:false,exitCode:null,native:null});
 if(route==='fault')Object.assign(r,{status:'expected_failure',reason:'pack_start_rejected',heap:'unavailable',startFulfilled:false,exitCode:null,native:null});
 return r;};
const headers=route=>({'cross-origin-resource-policy':'same-origin','cache-control':'no-store','x-content-type-options':'nosniff','content-type':'text/html; charset=utf-8',
 ...(route==='threaded'?{'cross-origin-opener-policy':'same-origin','cross-origin-embedder-policy':'require-corp'}:{})});
function envelope(route){
 const ev=(resource,status=200)=>({resource,status,method:'GET'});
 const routes=['/'+route+'.html','/probe.js','/contract.js','/probe.css'].map(x=>ev(x));
 const worker=route==='threaded',exe=worker?'/threaded-index':'/index';
 const observed=[];
 if(route==='normal'||route==='threaded'||route==='fallback'){
  routes.push(ev(exe+'.js'),ev(exe+'.wasm'),ev('/index.pck'));
  observed.push({resource:exe+'.js',status:200,corp:'same-origin',coep:worker?'require-corp':null,type:'text/javascript'},
    {resource:exe+'.wasm',status:200,corp:'same-origin',coep:worker?'require-corp':null,type:'application/wasm'},
    {resource:'/index.pck',status:200,corp:'same-origin',coep:null,type:'application/octet-stream'});
 }
 if(route==='fault'){routes.push(ev('/index.js'),ev('/missing.pck',404));observed.push({resource:'/index.js',status:200,corp:'same-origin',coep:null,type:'text/javascript'});}
 return {route,result:base(route),headers:headers(route),workers:{total:worker?2:0,foreign:0},pageErrors:0,blockedExternal:0,rejected:0,overflow:false,events:routes,observed,contextClosed:true,observationsDrained:true};
}
function coreTests(){
 for(const route of C.modeNames){
  const s=C.select(route,cap(route==='threaded'));
  eq(s.kind,route==='reject'?'blocked':'start');
  if(route!=='reject')eq(s.mode,route==='threaded'?'worker':'serial');
  ok(C.verifyFinal(base(route),route));
  ok(R.validateCase(envelope(route)));
 }
 for(const k of ['secure','top','fetch','loopback']){
  eq(C.select('threaded',{...cap(true),[k]:false}).kind,'error');
  eq(C.select('normal',{...cap(false),[k]:false}).kind,'error');
 }
 eq(C.select('threaded',cap(false)).reason,'threaded_isolation_missing');
 eq(C.select('threaded',{...cap(true),sab:false}).kind,'error');
 eq(C.select('fallback',cap(true)).reason,'unexpected_isolation');
 eq(C.select('reject',cap(true)).reason,'unexpected_isolation');
 eq(C.select('unknown',cap(true)).kind,'error');
 eq(C.select('normal',{}).kind,'error');
 eq(C.select('normal',{...cap(false),sab:'true'}).kind,'error');
 eq(C.heapKind({HEAPU8:new Uint8Array(new SharedArrayBuffer(8))}),'shared');
 eq(C.heapKind({HEAPU8:new Uint8Array(8)}),'unshared');
 eq(C.heapKind({HEAPU8:{buffer:new SharedArrayBuffer(8)}}),'unavailable');
 eq(C.heapKind(null),'unavailable');
 for(const mode of ['worker','serial']){
  ok(C.verifyNative(native(mode),mode));
  for(const [k,v] of [
    ['web',false],['headless',true],['ok',false],['threads',mode!=='worker'],['draws',0],['draws',1.2],['draws',10000],['callbacks_before_release',2],
    ['completed_callbacks',2],['unfinished_joins',1],['terminal_joins',mode==='worker'?0:1],['compute_thread',mode==='worker'?'1':'26'],
    ['main_thread',''],['texture_rgba_sha','bad'],['data',[]],['schema',2],['unexpected',true]
  ])no(C.verifyNative({...native(mode),[k]:v},mode));
 }
 const copy=x=>JSON.parse(JSON.stringify(x));
 for(const mutate of [
  e=>{delete e.headers['cross-origin-opener-policy']},e=>{e.headers['cross-origin-embedder-policy']='credentialless'},e=>{e.headers['cross-origin-resource-policy']='cross-origin'},
  e=>{e.headers['access-control-allow-origin']='*'},e=>{e.result.heap='unshared'},e=>{e.result.native.unfinished_joins=1},e=>{e.result.native.thread='fake'},
  e=>{e.result.native.compute_thread='1'},e=>{e.result.exitCode=1},e=>{e.result.native.draws=0},e=>{e.workers.total=0},e=>{e.workers.foreign=1},
  e=>{e.events.push({resource:'/index.js',status:200,method:'GET'})},e=>{e.events.push({resource:'/index.pck',status:200,method:'GET'})},
  e=>{e.events=e.events.filter(x=>x.resource!=='/index.pck')},e=>{e.observed=e.observed.filter(x=>x.resource!=='/threaded-index.wasm')},
  e=>{e.observed[1].coep=null},e=>{e.contextClosed=false},e=>{delete e.observationsDrained},e=>{e.pageErrors=1},e=>{e.blockedExternal=1},e=>{e.rejected=1},e=>{e.overflow=true}
 ]){let e=copy(envelope('threaded'));mutate(e);no(R.validateCase(e));}
 const r=envelope('reject');r.events.push({resource:'/threaded-index.js',status:200,method:'GET'});no(R.validateCase(r));
 const f=envelope('fault');f.events.push({resource:'/index.pck',status:200,method:'GET'});no(R.validateCase(f));
 const n=envelope('fallback');n.headers['cross-origin-embedder-policy']='require-corp';no(R.validateCase(n));
 for(const route of C.modeNames){for(const resource of ['/index.audio.worklet.js','/index.audio.position.worklet.js','/threaded-index.audio.worklet.js','/threaded-index.audio.position.worklet.js']){const e=envelope(route);e.events.push({resource,status:200,method:'GET'});no(R.validateCase(e));}}
 eq(R.errorCategory(new TypeError('AudioWorkletNode received null AudioContext')),'audio_initialization_or_teardown');
 eq(R.errorCategory(new Error('RuntimeError: wasm trap')),'wasm_runtime');
 eq(R.errorCategory(new Error('WebGL context lost')),'webgl_runtime');
 eq(R.errorCategory(new Error('opaque secret not retained')),'other_page_error');
}
async function shell(route,fault='good',iso=route==='threaded'){
 const script=fs.readFileSync(__dirname+'/probe.js','utf8');
 let configs=[],loads=[],starts=0,resultText='',terminal=false;
 const win={isSecureContext:true,crossOriginIsolated:iso,SharedArrayBuffer:iso?SharedArrayBuffer:undefined,fetch,Response,LLPrivateCapability:C};
 win.top=win.self=win;
 const doc={
  body:{dataset:{route}},getElementById(n){if(n==='canvas')return {};if(n==='result')return {
   get textContent(){return resultText},set textContent(v){resultText=v},dataset:{set terminal(v){terminal=v==='true'}}
  };throw Error('unknown mock element')},
  createElement(n){assert.equal(n,'script');return {};},
  head:{appendChild(tag){loads.push(tag.src);setImmediate(()=>{
    if(fault==='script-error'){tag.onerror();return;}
    win.Engine=class {
      static getMissingFeatures(){return fault==='no-feature'?['mock missing']:[];}
      constructor(config){configs.push(config);this.c=config;
       this.rtenv=fault==='no-heap'?{}:{HEAPU8:new Uint8Array(config.executable==='threaded-index'&&fault!=='wrong-heap'?new SharedArrayBuffer(8):new ArrayBuffer(8))};
      }
      startGame(){
       starts++;
       if(fault==='sync-throw')throw Error('mock setup error');
       if(fault==='pending')return new Promise(()=>{});
       if(route==='fault')return fault==='wrong-fault-success'?Promise.resolve():Promise.reject(new Error('mock missing pack'));
       const r=native(this.c.executable==='threaded-index'?'worker':'serial');
       if(fault==='bad-data')r.data=[];
       if(fault==='bad-worker')r.compute_thread=r.main_thread;
       if(fault==='no-draw')r.draws=0;
       const emit=()=>{
         if(fault==='engine-error')this.c.onPrintError('SCRIPT ERROR: mock');
         this.c.onPrint('LL_PRIVATE_WEB_CAPABILITY:'+JSON.stringify(r));
         if(fault!=='no-exit')this.c.onExit(fault==='bad-exit'?2:0);
       };
       if(fault==='before-fulfilled'){emit();return Promise.resolve();}
       if(fault==='no-print'){this.c.onExit(0);return Promise.resolve();}
       if(fault==='no-fulfilled'){emit();return new Promise(()=>{});}
       setImmediate(emit);return Promise.resolve();
      }
    };
    tag.onload();
   })}}
 };
 vm.runInNewContext(script,{window:win,document:doc,location:{protocol:'http:',hostname:'127.0.0.1'},setTimeout:(f,n)=>setTimeout(f,n===25000?40:n),clearTimeout});
 await new Promise(r=>setTimeout(r,70));
 ok(terminal);const r=JSON.parse(resultText);
 if(configs.length){
  const c=configs[0];eq(c.persistentPaths.length,0);eq(Array.from(c.args),['--audio-driver','Dummy']);eq(c.gdextensionLibs.length,0);eq(c.serviceWorker,'');
  eq(c.mainPack,route==='fault'?'missing.pck':'index.pck');eq(c.fileSizes[c.mainPack],1774088);
 }
 return {r,loads,starts};
}
async function shellTests(){
 for(const route of C.modeNames){
  const x=await shell(route);
  ok(C.verifyFinal(x.r,route));eq(x.starts,route==='reject'?0:1);
  eq(x.loads,route==='reject'?[]:[route==='threaded'?'/threaded-index.js':'/index.js']);
 }
 const before=await shell('threaded','before-fulfilled');ok(C.verifyFinal(before.r,'threaded'));
 for(const fault of ['script-error','no-feature','no-heap','wrong-heap','bad-data','bad-worker','no-draw','engine-error','bad-exit','pending','sync-throw','no-exit','no-print','no-fulfilled']){
  const x=await shell('threaded',fault);no(C.verifyFinal(x.r,'threaded'));eq(x.r.status,'failed');
 }
 const f=await shell('fault','wrong-fault-success');no(C.verifyFinal(f.r,'fault'));eq(f.r.status,'failed');
 const noIsolation=await shell('threaded','good',false);no(C.verifyFinal(noIsolation.r,'threaded'));eq(noIsolation.loads,[]);
 const surprise=await shell('reject','good',true);no(C.verifyFinal(surprise.r,'reject'));eq(surprise.loads,[]);
}
async function request(url,p,opts={}){
 return new Promise((resolve,reject)=>{
  const req=http.request(url+p,opts,res=>{const parts=[];res.on('data',b=>parts.push(b));res.on('end',()=>resolve({status:res.statusCode,headers:res.headers,body:Buffer.concat(parts)}));});
  req.on('error',reject);req.end();
 });
}
async function socketTests(){
 // Never serve real runtime bytes in this offline local HTTP control.
 const b={blobs:new Map(Object.keys(S.PIN).map(n=>['/'+n,Buffer.from('synthetic '+n)]))};
 const s=S.createServer(b,{maxMs:10000});const origin=await s.start();
 try{
  for(const route of C.modeNames){
   const r=await request(origin,'/'+route+'.html');eq(r.status,200);ok(R.validateHeaders(r.headers,route));
   ok(r.body.toString().includes('data-route="'+route+'"'));
   ok(r.headers['content-security-policy'].includes("worker-src 'self' blob:"));
  }
  for(const name of ['/index.pck','/index.js','/index.wasm','/threaded-index.js','/threaded-index.wasm']){
   const r=await request(origin,name);eq(r.status,200);eq(r.body,b.blobs.get(name));eq(r.headers['cross-origin-resource-policy'],'same-origin');
   eq(r.headers['cross-origin-embedder-policy'],name.startsWith('/threaded-index.')?'require-corp':undefined);
   if(name.endsWith('.wasm'))eq(r.headers['content-type'],'application/wasm');
   const h=await request(origin,name,{method:'HEAD'});eq(h.status,200);eq(h.body.length,0);eq(Number(h.headers['content-length']),r.body.length);
  }
  eq((await request(origin,'/missing.pck')).status,404);
  eq((await request(origin,'/favicon.ico')).status,204);
  for(const [p,opts] of [['/index.pck?x=1',{}],['/index.pck',{method:'POST'}],['/index.pck',{headers:{Host:'untrusted.invalid'}}],
    ['/index.pck',{headers:{Origin:'https://untrusted.invalid'}}],['/index.pck',{headers:{Range:'bytes=0-2'}}],
    ['/index.pck',{headers:{'Sec-Fetch-Site':'cross-site'}}],['/%2e%2e%2fprivate',{}]]){
   const r=await request(origin,p,opts);eq(r.status,403);no(r.body.toString().includes('synthetic'));
  }
  eq((await request(origin,'/unknown')).status,404);ok(s.observations().rejected===7);no(s.observations().overflow);
 }finally{await s.close();}
 assert.throws(()=>S.readBundle(__dirname+'/missing','0'.repeat(64)));checks++;
 assert.throws(()=>S.createServer(b,{maxMs:180001}));checks++;
 // No browser launch, not even the existing hosted binary.
 assert.throws(()=>R.browserPath('/not-hosted/chrome',{}));checks++;
 const adm={status:'admitted_once_scope',mode:'ordinary_play_marker_only',run:'123',source:'a'.repeat(40)};
 const env={GITHUB_ACTIONS:'true',RUNNER_ENVIRONMENT:'github-hosted',RUNNER_OS:'Linux',GITHUB_EVENT_NAME:'pull_request',GITHUB_RUN_ATTEMPT:'1',GITHUB_REPOSITORY:'yiyousiow000814/little-leaf',GITHUB_RUN_ID:'123',GITHUB_SHA:adm.source,GITHUB_HEAD_REF:'moon/web-capability-once-749-silent',PLAY_LOCKED_PROVISION:'true'};
 ok(R.hostContext(env,adm));
 for(const [k,v] of Object.entries(env)){no(R.hostContext({...env,[k]:'wrong'},adm));}
 assert.throws(()=>S.createServer(b,{maxServedBytes:200*1024*1024+1}));checks++;
 const capped=S.createServer({blobs:new Map([['/index.pck',Buffer.alloc(8)]])},{maxMs:2000,maxServedBytes:12});
 const local=await capped.start();
 try{eq((await request(local,'/index.pck')).status,200);eq((await request(local,'/index.pck')).status,429);eq(capped.observations().servedBytes,8);ok(capped.observations().overflow);}
 finally{await capped.close();}
}

function finalAuditTests(){
 const copy=x=>JSON.parse(JSON.stringify(x));
 const rows=C.modeNames.map(route=>({...envelope(route),ok:true}));
 const final={events:rows.flatMap(x=>x.events),rejected:0,overflow:false,servedBytes:1000};
 const closed={browserClosed:true,serverClosed:true};
 let audit=R.globalAudit(rows,final,closed);
 ok(audit.ok);ok(audit.completeCoverage);ok(audit.silent);ok(audit.allCases);
 for(const audio of ['/index.audio.worklet.js','/index.audio.position.worklet.js','/threaded-index.audio.worklet.js','/threaded-index.audio.position.worklet.js']){
  // Late server requests after the last case's terminal/close receipt.
  const f=copy(final);f.events.push({resource:audio,status:200,method:'GET'});
  audit=R.globalAudit(rows,f,closed);
  no(audit.ok);no(audit.completeCoverage);no(audit.silent);
 }
 // Even a nonaudio request in a gap between case snapshots is unaccounted.
 const gap=copy(final);gap.events.splice(rows[0].events.length,0,{resource:'/favicon.ico',status:204,method:'GET'});
 audit=R.globalAudit(rows,gap,closed);no(audit.ok);no(audit.completeCoverage);ok(audit.silent);
 for(const [k,v] of [['rejected',1],['overflow',true],['servedBytes',200*1024*1024+1],['servedBytes',-1]]){
  no(R.globalAudit(rows,{...final,[k]:v},closed).ok);
 }
 no(R.globalAudit(rows,final,{...closed,browserClosed:false}).ok);
 no(R.globalAudit(rows,final,{...closed,serverClosed:false}).ok);
 no(R.globalAudit(rows.slice(0,4),final,closed).ok);
 no(R.globalAudit([...rows].reverse(),final,closed).ok);
 for(const mutation of [
  row=>{row.pageErrors++},row=>{row.blockedExternal++},row=>{row.workers.foreign++},
  row=>{row.contextClosed=false},row=>{row.observationsDrained=false},
  row=>{row.result.exitCode=null},row=>{row.result.native.draws=0},
 ]){
  const rr=copy(rows);mutation(rr[1]);no(R.globalAudit(rr,final,closed).ok);
 }
}
async function ownedCleanupTests(){
 // Pure substitutes: confirmed closure needs both owned close operations.
 // A hanging/rejecting browser cannot skip server close, nor can unexplained
 // cleanup success be manufactured by a later result snapshot.
 for(const bmode of ['ok','reject','hang'])for(const smode of ['ok','reject','hang']){
  const calls=[];
  const fake=(name,mode)=>({close(){calls.push(name);
   if(mode==='hang')return new Promise(()=>{});
   if(mode==='reject')return Promise.reject(Error('synthetic cleanup rejection'));
   return Promise.resolve();
  }});
  const cleanup=await R.closeOwned(fake('browser',bmode),fake('server',smode),true,{browserCloseMs:30,serverCloseMs:30});
  eq(calls,['browser','server']);
  eq(cleanup,{browserClosed:bmode==='ok',serverClosed:smode==='ok'});
 }
 const calls=[];
 eq(await R.closeOwned(null,{close(){calls.push('server');return Promise.resolve();}},false),
    {browserClosed:true,serverClosed:true});
 eq(calls,[]);
 await assert.rejects(R.closeOwned(null,null,false,{browserCloseMs:5001}));checks++;
 await assert.rejects(R.closeOwned(null,null,false,{serverCloseMs:2001}));checks++;
}
// Actual one() lifecycle invoked with a PRIVATE in-memory Playwright protocol
// substitute. No browser, engine or page navigation occurs.
function caseFixture(route,kind='normal'){
 const origin='http://127.0.0.1:43123',e=envelope(route),events=[],handlers={},contextHandlers={};
 let closeCalls=0,routeInstalled=false,resolveHeader=null;
 function addResponse(x){
  contextHandlers.response({
   url:()=>origin+x.resource,status:()=>x.status,
   allHeaders:()=>{
    const value={'content-type':x.type,'cross-origin-resource-policy':x.corp,
     'cross-origin-embedder-policy':x.coep};
    if(x.resource==='/index.js'&&kind==='headers-on-close')return new Promise(r=>{resolveHeader=()=>r(value);});
    if(x.resource==='/index.js'&&kind==='headers-hang')return new Promise(()=>{});
    return Promise.resolve(value);
   }
  });
 }
 const page={
  on(name,fn){handlers[name]=fn;},
  async goto(url){
   assert.equal(url,origin+'/'+route+'.html');assert(routeInstalled);
   events.push(...e.events.map(x=>({...x})));
   for(const response of e.observed)addResponse(response);
   for(let i=0;i<e.workers.total;i++)handlers.worker({url:()=>origin+'/threaded-index.js'});
   return {status:()=>200,allHeaders:async()=>e.headers};
  },
  url:()=>origin+'/'+route+'.html',
  async waitForFunction(){},
  locator(){return {textContent:async()=>JSON.stringify(e.result)}}
 };
 const context={
  async route(pattern,fn){assert.equal(pattern,'**/*');assert.equal(typeof fn,'function');routeInstalled=true;},
  async newPage(){return page;},
  on(name,fn){contextHandlers[name]=fn;},
  close(){
   closeCalls++;
   if(kind==='close-hang')return new Promise(()=>{});
   if(kind==='close-reject')return Promise.reject(Error('synthetic close rejection'));
   if(kind==='late-audio')events.push({resource:'/index.audio.position.worklet.js',status:200,method:'GET'});
   if(kind==='late-error')setImmediate(()=>handlers.pageerror(new TypeError('AudioWorkletNode received null')));
   if(kind==='headers-on-close'){
    assert.equal(typeof resolveHeader,'function');resolveHeader();
   }
   return Promise.resolve();
  }
 };
 const browser={async newContext(opts){assert.equal(opts.serviceWorkers,'block');return context;}};
 const server={observations:()=>({events:events.map(x=>({...x})),rejected:0,overflow:false,servedBytes:1000})};
 return {browser,server,origin,closeCalls:()=>closeCalls,lateError:()=>handlers.pageerror(new Error('synthetic late error')),
  gapAudio:()=>events.push({resource:'/index.audio.worklet.js',status:200,method:'GET'})};
}
async function finalLifecycleTests(){
 // Exact same five native receipt/headers/worker route contracts after close.
 const sessions=[];
 for(const route of C.modeNames){
  const f=caseFixture(route);
  const s=await R.one(f.browser,f.origin,f.server,route,{contextCloseMs:500,responseDrainMs:500});
  eq(f.closeCalls(),1);ok(s.snapshot().contextClosed);ok(s.snapshot().observationsDrained);ok(s.snapshot().ok);
  await s.finalize();ok(s.snapshot().ok);sessions.push(s.snapshot());
 }
 const final={events:sessions.flatMap(r=>r.events),servedBytes:5000,rejected:0,overflow:false};
 ok(R.globalAudit(sessions,final,{browserClosed:true,serverClosed:true}).ok);
 let f=caseFixture('normal','late-audio');
 let session=await R.one(f.browser,f.origin,f.server,'normal',{contextCloseMs:500,responseDrainMs:500});
 let snap=session.snapshot();
 ok(snap.contextClosed);no(snap.ok);
 ok(snap.events.some(x=>x.resource==='/index.audio.position.worklet.js'));
 f=caseFixture('normal','late-error');
 session=await R.one(f.browser,f.origin,f.server,'normal',{contextCloseMs:500,responseDrainMs:500});
 snap=session.snapshot();ok(snap.contextClosed);eq(snap.pageErrors,1);no(snap.ok);
 eq(snap.pageErrorCategories,['audio_initialization_or_teardown']);
 // A response's allHeaders() can be pending at DOM terminal. If closure
 // completes it, the final bounded receipt has the actual required header.
 f=caseFixture('normal','headers-on-close');
 session=await R.one(f.browser,f.origin,f.server,'normal',{contextCloseMs:500,responseDrainMs:100});
 snap=session.snapshot();no(snap.preCloseHeadersDrained);ok(snap.observationsDrained);ok(snap.ok);
 // Late error from a retired context after its first snapshot must remain
 // a failed row when browser-wide final snapshots are taken.
 f=caseFixture('normal');
 session=await R.one(f.browser,f.origin,f.server,'normal',{contextCloseMs:500,responseDrainMs:500});
 ok(session.snapshot().ok);f.lateError();await session.finalize();
 eq(session.snapshot().pageErrors,1);no(session.snapshot().ok);
 // Server event created after even a successful close snapshot. Global
 // coverage sees it, rather than losing it between consecutive cases.
 f=caseFixture('normal');
 session=await R.one(f.browser,f.origin,f.server,'normal',{contextCloseMs:500,responseDrainMs:500});
 ok(session.snapshot().ok);const captured=session.snapshot().events.length;f.gapAudio();
 const delta=f.server.observations().events.slice(captured);
 eq(delta,[{resource:'/index.audio.worklet.js',status:200,method:'GET'}]);
 const late={...final,events:[...final.events,...delta]};
 no(R.globalAudit(sessions,late,{browserClosed:true,serverClosed:true}).ok);
 // Timeout/rejection of cleanup cannot yield a positive receipt or allow the
 // caller to consider the context closed. The mock has no actual resources.
 for(const reason of ['close-hang','close-reject']){
  f=caseFixture('normal',reason);
  session=await R.one(f.browser,f.origin,f.server,'normal',{contextCloseMs:30,responseDrainMs:500});
  snap=session.snapshot();eq(f.closeCalls(),1);no(snap.contextClosed);no(snap.ok);
  eq(snap.reason,'context_cleanup_not_qualified');await session.finalize();no(session.snapshot().ok);
 }
 f=caseFixture('normal','headers-hang');
 session=await R.one(f.browser,f.origin,f.server,'normal',{contextCloseMs:500,responseDrainMs:100});
 snap=session.snapshot();ok(snap.contextClosed);no(snap.observationsDrained);no(snap.ok);
 eq(snap.reason,'response_drain_not_qualified');
 await session.finalize();no(session.snapshot().ok);
 // No hidden unlimited response generation or extended test-supplied cap.
 await assert.rejects(R.bounded(new Promise(()=>{}),10));checks++;
 await assert.rejects(R.one(null,'',null,'normal',{contextCloseMs:4001}));checks++;
 await assert.rejects(R.one(null,'',null,'normal',{responseDrainMs:2001}));checks++;
 const pending=[Promise.resolve()];setImmediate(()=>pending.push(Promise.resolve()));
 eq(await R.drainResponses(pending,500),2);
}

(async()=>{coreTests();finalAuditTests();await ownedCleanupTests();await shellTests();await finalLifecycleTests();await socketTests();console.log(JSON.stringify({checks,scope:'offline gate, simulated bounded context/late-observation protocol and actual loopback HTTP headers with synthetic tiny bodies; no actual browser or official ON binary',browser_executed:false},null,2));})().catch(e=>{console.error(e);process.exitCode=1});
