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
const ready={driver:'AudioWorklet',gesture_received:false,intervals:[[1000,1005],[2000,2005],[3000,3005],[4000,4005]]};
const native=mode=>({worklet_readiness:JSON.parse(JSON.stringify(ready)),callbacks_before_release:3,completed_callbacks:4,compute_thread:mode==='worker'?'26':'1',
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
  routes.push(ev(exe+'.js'),ev(exe+'.wasm'),ev('/index.pck'),ev(exe+'.audio.position.worklet.js'),ev(exe+'.audio.worklet.js'));
  observed.push({resource:exe+'.js',status:200,corp:'same-origin',coep:worker?'require-corp':null,type:'text/javascript'},
    {resource:exe+'.wasm',status:200,corp:'same-origin',coep:worker?'require-corp':null,type:'application/wasm'},
    {resource:'/index.pck',status:200,corp:'same-origin',coep:null,type:'application/octet-stream'},
    {resource:exe+'.audio.position.worklet.js',status:200,corp:'same-origin',coep:worker?'require-corp':null,type:'text/javascript'},
    {resource:exe+'.audio.worklet.js',status:200,corp:'same-origin',coep:worker?'require-corp':null,type:'text/javascript'});
 }
 if(route==='fault'){routes.push(ev('/index.js'),ev('/missing.pck',404));observed.push({resource:'/index.js',status:200,corp:'same-origin',coep:null,type:'text/javascript'});}
 return {route,result:base(route),gestureAttempted:false,headers:headers(route),workers:{total:worker?2:0,foreign:0},pageErrors:0,blockedExternal:0,rejected:0,overflow:false,events:routes,observed,contextClosed:true,observationsDrained:true,engineDiagnostics:C.emptyEngineDiagnostics()};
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
 // A prefill, repeated timestamp, fallback driver or missing page module cannot pass.
 ok(C.verifyWorkletReadiness(ready));
 for(const bad of [null,{...ready,driver:'Dummy'},{...ready,driver:'ScriptProcessor'},{...ready,gesture_received:'yes'},{...ready,intervals:[]},{...ready,intervals:ready.intervals.slice(0,3)},
   {...ready,intervals:[[0,1],[1000,1001],[2000,2001],[3000,3001]]},{...ready,intervals:[[1000,1010],[1005,1011],[2000,2010],[3000,3010]]},
   {...ready,intervals:[[1000,1010],[2000,2010],[3000,3010],[10002000,10002010]]},{...ready,intervals:[[1000,1005],[2000,1990],[3000,3005],[4000,4005]]},
   {...ready,intervals:[[1000,1005],[2000,2005],[3000,3005],[Infinity,Infinity]]},{...ready,secret:'forbidden'}])no(C.verifyWorkletReadiness(bad));
 for(const route of ['normal','threaded','fallback']){
  const good=envelope(route);const stem=route==='threaded'?'/threaded-index':'/index';
  for(const suffix of ['.audio.worklet.js','.audio.position.worklet.js']){
   let x=copy(good);x.events=x.events.filter(v=>v.resource!==stem+suffix);no(R.validateCase(x));
   x=copy(good);x.observed=x.observed.filter(v=>v.resource!==stem+suffix);no(R.validateCase(x));
  }
  let x=copy(good);x.gestureAttempted=true;no(R.validateCase(x));
  x.result.native.worklet_readiness.gesture_received=true;ok(R.validateCase(x));
  x=copy(good);x.result.native.worklet_readiness.gesture_received=true;no(R.validateCase(x));
 }
 const log=e=>C.engineDiagnosticPrefix+JSON.stringify(e);
 const event=[1,1,'error','after_native',true,['engine','other_engine']];
 let diagnostic=C.emptyEngineDiagnostics();C.observeEngineDiagnostic(diagnostic,'not private ERROR: secrets');
 eq(diagnostic.events.length,0);ok(C.verifyEngineDiagnostics(diagnostic,'threaded'));
 C.observeEngineDiagnostic(diagnostic,log(event));eq(diagnostic.events,[event]);no(C.verifyEngineDiagnostics(diagnostic,'threaded'));
 // Retain the existing negative missing-pack semantics for valid error events.
 ok(C.verifyEngineDiagnostics(diagnostic,'fault'));
 for(const bad of [null,[1,1,'error','after_native',true,['engine','private URL']], [1,9,'error','after_native',true,['engine','other_engine']], [1,1,'site','before_native',false,[0,'arbitrary.cpp','secret',12]], [1,1,'exit','after_exit',true,0]]){
  diagnostic=C.emptyEngineDiagnostics();C.observeEngineDiagnostic(diagnostic,log(bad));ok(diagnostic.invalid);no(C.verifyEngineDiagnostics(diagnostic,'fault'));eq(diagnostic.events,[]);
 }
 diagnostic=C.emptyEngineDiagnostics();C.observeEngineDiagnostic(diagnostic,C.engineDiagnosticPrefix+'['+'s'.repeat(600));
 ok(diagnostic.invalid);eq(diagnostic.events,[]);
 diagnostic=C.emptyEngineDiagnostics();
 for(let i=1;i<=C.diagnosticLimit;i++)C.observeEngineDiagnostic(diagnostic,log([1,i,'error','after_native',true,['engine','other_engine']]));
 C.observeEngineDiagnostic(diagnostic,log([1,C.diagnosticLimit+1,'overflow','after_native',true,null]));
 eq(diagnostic.events.length,C.diagnosticLimit);ok(diagnostic.overflow);no(C.verifyEngineDiagnostics(diagnostic,'fault'));
 eq(C.diagnosticSite('   at: secret_function (/build/root/core/os/thread.cpp:777)'),['thread.cpp',null,777]);
 eq(C.diagnosticSite('   at: secret_function (/private/file.cs:1)'),null);
 // Official 4.6.3 source wording, not an observed #751 raw message.
 eq(C.classifyEngineDiagnostic('ERROR: Attempt of waiting to finish on a thread that was never started.'),'thread_lifecycle');
 eq(C.diagnosticSite('   at: wait_to_finish (core/os/thread.cpp:78)'),['thread.cpp','wait_to_finish',78]);
 diagnostic=C.emptyEngineDiagnostics();C.observeEngineDiagnostic(diagnostic,log(event));
 C.observeEngineDiagnostic(diagnostic,log([1,2,'site','after_native',true,[1,'thread.cpp','wait_to_finish',78]]));
 C.observeEngineDiagnostic(diagnostic,log([1,3,'site','after_native',true,[1,'thread.cpp','wait_to_finish',78]]));
 ok(diagnostic.invalid);
 for(const contradictory of [[1,2,'error','before_native',true,['engine','other_engine']],[1,2,'error','after_native',false,['engine','other_engine']]]){
  diagnostic=C.emptyEngineDiagnostics();C.observeEngineDiagnostic(diagnostic,log(event));C.observeEngineDiagnostic(diagnostic,log(contradictory));ok(diagnostic.invalid);
 }
 diagnostic=C.emptyEngineDiagnostics();C.observeEngineDiagnostic(diagnostic,log(event));C.observeEngineDiagnostic(diagnostic,log([1,2,'exit','after_exit',true,0]));C.observeEngineDiagnostic(diagnostic,log([1,3,'exit','after_exit',true,0]));ok(diagnostic.invalid);
 let e=envelope('normal');e.engineDiagnostics=C.emptyEngineDiagnostics();C.observeEngineDiagnostic(e.engineDiagnostics,log(event));no(R.validateCase(e));

}
async function shell(route,fault='good',iso=route==='threaded'){
 const script=fs.readFileSync(__dirname+'/probe.js','utf8');
 let configs=[],loads=[],starts=0,resultText='',terminal=false,workletAwait=false,engineDiagnostics=C.emptyEngineDiagnostics();
 const win={isSecureContext:true,crossOriginIsolated:iso,SharedArrayBuffer:iso?SharedArrayBuffer:undefined,fetch,Response,LLPrivateCapability:C};
 win.top=win.self=win;
 const doc={
  body:{dataset:{route}},getElementById(n){if(n==='canvas')return {};if(n==='result')return {
   get textContent(){return resultText},set textContent(v){resultText=v},dataset:{set terminal(v){terminal=v==='true'},set workletAwait(v){workletAwait=v==='true'}}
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
       if(fault==='engine-error-before-native-pending'){this.c.onPrintError('ERROR: initializing engine');return new Promise(()=>{});}
       if(route==='fault'){
        if(fault==='expected-error-stderr')this.c.onPrintError('ERROR: mock missing pack');
        return fault==='wrong-fault-success'?Promise.resolve():Promise.reject(new Error('mock missing pack'));
       }
       const r=native(this.c.executable==='threaded-index'?'worker':'serial');
       if(fault==='bad-data')r.data=[];
       if(fault==='bad-worker')r.compute_thread=r.main_thread;
       if(fault==='no-draw')r.draws=0;
       if(fault==='bad-worklet')r.worklet_readiness.driver='Dummy';
       if(fault==='repeated-mix')r.worklet_readiness.intervals[1]=r.worklet_readiness.intervals[0];
       if(fault==='only-prefill'){this.c.onPrint('LL_PRIVATE_WEB_WORKLET_AWAIT');return Promise.resolve();}
       if(fault==='duplicate-wait'){this.c.onPrint('LL_PRIVATE_WEB_WORKLET_AWAIT');this.c.onPrint('LL_PRIVATE_WEB_WORKLET_AWAIT');return Promise.resolve();}
       if(fault==='valid-wait')this.c.onPrint('LL_PRIVATE_WEB_WORKLET_AWAIT');
       const emit=()=>{
         if(['engine-error','engine-error-no-exit'].includes(fault))this.c.onPrintError('SCRIPT ERROR: mock private string must not persist');
         this.c.onPrint('LL_PRIVATE_WEB_CAPABILITY:'+JSON.stringify(r));
         // Exact known stock emitted JS failure may still resolve close().
         if(fault==='audio-error-clean-exit')this.c.onPrintError('Error closing AudioContext',new Error('unretained private string'));
         if(fault==='js-type-error-clean-exit')this.c.onPrintError(new TypeError('AudioWorkletNode received null'));
         if(fault==='benign-warning')this.c.onPrintError('Blocking on the main thread is very dangerous');
         if(fault==='engine-error-after-native'){
          this.c.onPrintError("ERROR: Thread object was not finished with wait_to_finish()");
          this.c.onPrintError("   at: wait_to_finish (core/os/thread.cpp:78)");
         }
         if(!['no-exit','engine-error-no-exit'].includes(fault))this.c.onExit(fault==='bad-exit'?2:0);
         if(fault==='late-engine-error')setImmediate(()=>{
          this.c.onPrintError('ERROR: WorkerThreadPool is already terminated (not raw output)');
          this.c.onPrintError('ERROR: unclassified secret https://private.invalid/token');
          this.c.onPrintError('   at: arbitrary_private_function (/home/name/file-secret.cpp:12)');
         });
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
 vm.runInNewContext(script,{window:win,document:doc,location:{protocol:'http:',hostname:'127.0.0.1'},setTimeout:(f,n)=>setTimeout(f,n===25000?40:n),clearTimeout,console:{warn:text=>C.observeEngineDiagnostic(engineDiagnostics,text)}});
 await new Promise(r=>setTimeout(r,70));
 ok(terminal);const r=JSON.parse(resultText);
 if(configs.length){
  const c=configs[0];eq(c.persistentPaths.length,0);eq(Array.from(c.args),['--audio-driver','AudioWorklet']);eq(c.gdextensionLibs.length,0);eq(c.serviceWorker,'');
  eq(c.mainPack,route==='fault'?'missing.pck':'index.pck');eq(c.fileSizes[c.mainPack],C.bytes['index.pck']);
 }
 return {r,loads,starts,engineDiagnostics,workletAwait};
}
async function shellTests(){
 for(const route of C.modeNames){
  const x=await shell(route);
  ok(C.verifyFinal(x.r,route));eq(x.starts,route==='reject'?0:1);
  eq(x.loads,route==='reject'?[]:[route==='threaded'?'/threaded-index.js':'/index.js']);
 }
 const before=await shell('threaded','before-fulfilled');ok(C.verifyFinal(before.r,'threaded'));
 const waited=await shell('threaded','valid-wait');ok(C.verifyFinal(waited.r,'threaded'));no(waited.workletAwait);
 for(const fault of ['bad-worklet','only-prefill','repeated-mix','duplicate-wait']){
  const x=await shell('threaded',fault);no(C.verifyFinal(x.r,'threaded'));eq(x.r.status,'failed');no(x.workletAwait);
 }
 for(const fault of ['script-error','no-feature','no-heap','wrong-heap','bad-data','bad-worker','no-draw','engine-error','bad-exit','pending','sync-throw','no-exit','no-print','no-fulfilled']){
  const x=await shell('threaded',fault);no(C.verifyFinal(x.r,'threaded'));eq(x.r.status,'failed');
 }
 const beforeError=await shell('threaded','engine-error');
 eq(beforeError.r.status,'failed');eq(beforeError.r.reason,'engine_error');eq(beforeError.r.exitCode,0);
 ok(beforeError.r.native!==null);eq(beforeError.r.engineErrors,1);
 eq(beforeError.engineDiagnostics.events.map(e=>e[2]),['error','exit']);eq(beforeError.engineDiagnostics.events[0][3],'before_native');
 eq(beforeError.engineDiagnostics.events[1][5],0);
 no(C.verifyFinal(beforeError.r,'threaded'));no(C.verifyEngineDiagnostics(beforeError.engineDiagnostics,'threaded'));
 ok(!JSON.stringify(beforeError.engineDiagnostics).includes('private string'));
 const missingExit=await shell('threaded','engine-error-no-exit');
 eq(missingExit.r.reason,'engine_error');eq(missingExit.r.exitCode,null);
 ok(missingExit.r.native!==null);no(C.verifyFinal(missingExit.r,'threaded'));
 eq(missingExit.engineDiagnostics.events.map(e=>e[2]),['error']);no(C.verifyEngineDiagnostics(missingExit.engineDiagnostics,'threaded'));
 const beforeNoNative=await shell('threaded','engine-error-before-native-pending');
 eq(beforeNoNative.r.reason,'engine_error');eq(beforeNoNative.r.exitCode,null);eq(beforeNoNative.r.native,null);
 eq(beforeNoNative.r.startFulfilled,false);eq(beforeNoNative.engineDiagnostics.events.length,1);
 no(C.verifyFinal(beforeNoNative.r,'threaded'));
 const expected=await shell('fault','expected-error-stderr');
 ok(C.verifyFinal(expected.r,'fault'));ok(C.verifyEngineDiagnostics(expected.engineDiagnostics,'fault'));
 for(const fault of ['audio-error-clean-exit','js-type-error-clean-exit']){
  const x=await shell('threaded',fault);eq(x.r.exitCode,0);eq(x.r.engineErrors,1);eq(x.r.reason,'engine_error');no(C.verifyFinal(x.r,'threaded'));
  eq(x.engineDiagnostics.events[0][5],['engine','audio']);no(JSON.stringify(x.engineDiagnostics).includes('unretained'));
 }
 const warning=await shell('threaded','benign-warning');ok(C.verifyFinal(warning.r,'threaded'));eq(warning.r.engineErrors,0);
 const after=await shell('threaded','engine-error-after-native');
 eq(after.r.reason,'engine_error');eq(after.r.exitCode,0);ok(after.r.native!==null);
 eq(after.engineDiagnostics.events.map(e=>e[2]),['error','site','exit']);
 eq(after.engineDiagnostics.events[0][3],'after_native');eq(after.engineDiagnostics.events[0][5],['engine','thread_lifecycle']);
 eq(after.engineDiagnostics.events[1][5],[1,'thread.cpp','wait_to_finish',78]);no(C.verifyFinal(after.r,'threaded'));
 const late=await shell('threaded','late-engine-error');
 eq(late.r.status,'failed');eq(late.r.reason,'engine_error');eq(late.r.exitCode,0);eq(late.r.engineErrors,2);
 eq(late.engineDiagnostics.events.map(e=>e[2]),['error','error']);eq(late.engineDiagnostics.events.map(e=>e[3]),['after_exit','after_exit']);
 ok(!JSON.stringify(late.engineDiagnostics).includes('secret'));ok(!JSON.stringify(late.engineDiagnostics).includes('private.invalid'));
 no(C.verifyFinal(late.r,'threaded'));no(C.verifyEngineDiagnostics(late.engineDiagnostics,'threaded'));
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
 const env={GITHUB_ACTIONS:'true',RUNNER_ENVIRONMENT:'github-hosted',RUNNER_OS:'Linux',GITHUB_EVENT_NAME:'pull_request',GITHUB_RUN_ATTEMPT:'1',GITHUB_REPOSITORY:'yiyousiow000814/little-leaf',GITHUB_RUN_ID:'123',GITHUB_SHA:adm.source,GITHUB_HEAD_REF:'moon/web-capability-once-754-netlog-receipt',PLAY_LOCKED_PROVISION:'true'};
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
 const rows=C.modeNames.map(route=>({...envelope(route),playwrightOnlyQualified:true}));
 const final={events:rows.flatMap(x=>x.events),rejected:0,overflow:false,servedBytes:1000};
 const closed={browserClosed:true,serverClosed:true};
 let audit=R.globalAudit(rows,final,closed);
 ok(audit.ok);ok(audit.completeCoverage);ok(audit.boundedWorkletPolicy);ok(audit.allCases);
 for(const audio of ['/index.audio.worklet.js','/index.audio.position.worklet.js','/threaded-index.audio.worklet.js','/threaded-index.audio.position.worklet.js']){
  // Late server requests after the last case's terminal/close receipt.
  const f=copy(final);f.events.push({resource:audio,status:200,method:'GET'});
  audit=R.globalAudit(rows,f,closed);
  no(audit.ok);no(audit.completeCoverage);no(audit.boundedWorkletPolicy);
 }
 // Even a nonaudio request in a gap between case snapshots is unaccounted.
 const gap=copy(final);gap.events.splice(rows[0].events.length,0,{resource:'/favicon.ico',status:204,method:'GET'});
 audit=R.globalAudit(rows,gap,closed);no(audit.ok);no(audit.completeCoverage);no(audit.boundedWorkletPolicy);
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
 let closeCalls=0,routeInstalled=false,resolveHeader=null,clicks=0;
 function addResponse(x){
  contextHandlers.response({
   url:()=>origin+x.resource,status:()=>x.status,
   allHeaders:()=>{
    const value={'content-type':x.type,'cross-origin-resource-policy':x.corp,
     'cross-origin-embedder-policy':x.coep};
    if(x.resource.endsWith('.audio.worklet.js')&&kind==='audio-header-reject')return Promise.reject(Error('synthetic header retrieval rejection'));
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
   for(const response of e.observed){if(kind==='no-audio-callback'&&response.resource.endsWith('.audio.worklet.js'))continue;addResponse(response);}
   for(let i=0;i<e.workers.total;i++)handlers.worker({url:()=>origin+'/threaded-index.js'});
   return {status:()=>200,allHeaders:async()=>e.headers};
  },
  url:()=>origin+'/'+route+'.html',
  async waitForFunction(){},
  locator(selector){return {textContent:async()=>JSON.stringify(e.result),evaluate:async()=>{
    assert.equal(selector,'#result');
    if(kind==='needs-gesture'||kind==='gesture-fails'||kind==='gesture-unacknowledged')return {terminal:false,pending:true};
    return {terminal:true,pending:false};
   },click:async()=>{
    assert.equal(selector,'#canvas');clicks++;
    if(kind==='gesture-fails')throw Error('synthetic no activation');
    if(kind==='needs-gesture')e.result.native.worklet_readiness.gesture_received=true;
   }}}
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
   if(kind==='late-engine-error')setImmediate(()=>handlers.console({text:()=>C.engineDiagnosticPrefix+JSON.stringify([1,1,'error','after_exit',true,['engine','thread_lifecycle']])}));
   if(kind==='headers-on-close'){
    assert.equal(typeof resolveHeader,'function');resolveHeader();
   }
   return Promise.resolve();
  }
 };
 const browser={async newContext(opts){assert.equal(opts.serviceWorkers,'block');return context;}};
 const server={observations:()=>({events:events.map(x=>({...x})),rejected:0,overflow:false,servedBytes:1000})};
 return {browser,server,origin,closeCalls:()=>closeCalls,clicks:()=>clicks,lateError:()=>handlers.pageerror(new Error('synthetic late error')),
  gapAudio:()=>events.push({resource:'/index.audio.worklet.js',status:200,method:'GET'}),
  lateEngineError:(i=1)=>handlers.console({text:()=>C.engineDiagnosticPrefix+JSON.stringify([1,i,'error','after_exit',true,['engine','thread_lifecycle']])})};
}
async function finalLifecycleTests(){
 // Exact same five native receipt/headers/worker route contracts after close.
 const sessions=[];
 for(const route of C.modeNames){
  const f=caseFixture(route);
  const s=await R.one(f.browser,f.origin,f.server,route,{contextCloseMs:500,responseDrainMs:500});
  eq(f.closeCalls(),1);eq(f.clicks(),0);ok(s.snapshot().contextClosed);ok(s.snapshot().observationsDrained);ok(s.snapshot().playwrightOnlyQualified);
  await s.finalize();ok(s.snapshot().playwrightOnlyQualified);sessions.push(s.snapshot());
 }
 const final={events:sessions.flatMap(r=>r.events),servedBytes:5000,rejected:0,overflow:false};
 ok(R.globalAudit(sessions,final,{browserClosed:true,serverClosed:true}).ok);
 for(const kind of ['needs-gesture','gesture-fails','gesture-unacknowledged']){
  const g=caseFixture('normal',kind);const session=await R.one(g.browser,g.origin,g.server,'normal',{contextCloseMs:500,responseDrainMs:500});
  eq(g.clicks(),1);eq(g.closeCalls(),1);eq(session.snapshot().gestureAttempted,true);
  eq(session.snapshot().playwrightOnlyQualified,kind==='needs-gesture');
 }
 let f=caseFixture('normal','late-audio');
 let session=await R.one(f.browser,f.origin,f.server,'normal',{contextCloseMs:500,responseDrainMs:500});
 let snap=session.snapshot();
 ok(snap.contextClosed);no(snap.playwrightOnlyQualified);
 ok(snap.events.some(x=>x.resource==='/index.audio.position.worklet.js'));
 f=caseFixture('normal','late-error');
 session=await R.one(f.browser,f.origin,f.server,'normal',{contextCloseMs:500,responseDrainMs:500});
 snap=session.snapshot();ok(snap.contextClosed);eq(snap.pageErrors,1);no(snap.playwrightOnlyQualified);
 eq(snap.pageErrorCategories,['audio_initialization_or_teardown']);
 // The new provisional path must preserve missing-callback vs failed-header
 // distinctions and may never itself qualify a final browser run.
 for(const kind of ['audio-header-reject','no-audio-callback']){
  const a=caseFixture('normal',kind);
  const z=await R.one(a.browser,a.origin,a.server,'normal',{contextCloseMs:500,responseDrainMs:500});
  const q=z.snapshot();
  no(q.playwrightOnlyQualified);eq(q.provisionalStatus,'PROVISIONAL_MISSING_WORKLET');
  eq(q.responseCallbacks.includes('/index.audio.worklet.js'),kind==='audio-header-reject');
  eq(q.headerFailures.includes('/index.audio.worklet.js'),kind==='audio-header-reject');
  eq(q.observed.some(r=>r.resource==='/index.audio.worklet.js'),false);
 }
 // A response's allHeaders() can be pending at DOM terminal. If closure
 // completes it, the final bounded receipt has the actual required header.
 f=caseFixture('normal','headers-on-close');
 session=await R.one(f.browser,f.origin,f.server,'normal',{contextCloseMs:500,responseDrainMs:100});
 snap=session.snapshot();no(snap.preCloseHeadersDrained);ok(snap.observationsDrained);ok(snap.playwrightOnlyQualified);
 // Late error from a retired context after its first snapshot must remain
 // a failed row when browser-wide final snapshots are taken.
 f=caseFixture('normal');
 session=await R.one(f.browser,f.origin,f.server,'normal',{contextCloseMs:500,responseDrainMs:500});
 ok(session.snapshot().playwrightOnlyQualified);f.lateError();await session.finalize();
 eq(session.snapshot().pageErrors,1);no(session.snapshot().playwrightOnlyQualified);
 // A genuine late engine stderr diagnostic is independent of pageerror
 // and a sampled positive DOM. Final observed verdict must still HOLD.
 f=caseFixture('threaded','late-engine-error');
 session=await R.one(f.browser,f.origin,f.server,'threaded',{contextCloseMs:500,responseDrainMs:500});
 snap=session.snapshot();ok(C.verifyFinal(snap.result,'threaded'));eq(snap.pageErrors,0);no(snap.playwrightOnlyQualified);
 eq(snap.engineDiagnostics.events.map(e=>e[2]),['error']);
 f=caseFixture('normal');
 session=await R.one(f.browser,f.origin,f.server,'normal',{contextCloseMs:500,responseDrainMs:500});
 ok(session.snapshot().playwrightOnlyQualified);f.lateEngineError();await session.finalize();no(session.snapshot().playwrightOnlyQualified);f.lateEngineError(2);await session.finalize();eq(session.snapshot().engineDiagnostics.events.length,2);no(session.snapshot().playwrightOnlyQualified);
 // Server event created after even a successful close snapshot. Global
 // coverage sees it, rather than losing it between consecutive cases.
 f=caseFixture('normal');
 session=await R.one(f.browser,f.origin,f.server,'normal',{contextCloseMs:500,responseDrainMs:500});
 ok(session.snapshot().playwrightOnlyQualified);const captured=session.snapshot().events.length;f.gapAudio();
 const delta=f.server.observations().events.slice(captured);
 eq(delta,[{resource:'/index.audio.worklet.js',status:200,method:'GET'}]);
 const late={...final,events:[...final.events,...delta]};
 no(R.globalAudit(sessions,late,{browserClosed:true,serverClosed:true}).ok);
 // Timeout/rejection of cleanup cannot yield a positive receipt or allow the
 // caller to consider the context closed. The mock has no actual resources.
 for(const reason of ['close-hang','close-reject']){
  f=caseFixture('normal',reason);
  session=await R.one(f.browser,f.origin,f.server,'normal',{contextCloseMs:30,responseDrainMs:500});
  snap=session.snapshot();eq(f.closeCalls(),1);no(snap.contextClosed);no(snap.playwrightOnlyQualified);
  eq(snap.reason,'context_cleanup_not_qualified');await session.finalize();no(session.snapshot().playwrightOnlyQualified);
 }
 f=caseFixture('normal','headers-hang');
 session=await R.one(f.browser,f.origin,f.server,'normal',{contextCloseMs:500,responseDrainMs:100});
 snap=session.snapshot();ok(snap.contextClosed);no(snap.observationsDrained);no(snap.playwrightOnlyQualified);
 eq(snap.reason,'response_drain_not_qualified');
 await session.finalize();no(session.snapshot().playwrightOnlyQualified);
 // No hidden unlimited response generation or extended test-supplied cap.
 await assert.rejects(R.bounded(new Promise(()=>{}),10));checks++;
 await assert.rejects(R.one(null,'',null,'normal',{contextCloseMs:4001}));checks++;
 await assert.rejects(R.one(null,'',null,'normal',{responseDrainMs:2001}));checks++;
 const pending=[Promise.resolve()];setImmediate(()=>pending.push(Promise.resolve()));
 eq(await R.drainResponses(pending,500),2);
}

(async()=>{coreTests();finalAuditTests();await ownedCleanupTests();await shellTests();await finalLifecycleTests();await socketTests();console.log(JSON.stringify({checks,scope:'offline gate, simulated bounded context/late-observation protocol and actual loopback HTTP headers with synthetic tiny bodies; no actual browser or official ON binary',browser_executed:false},null,2));})().catch(e=>{console.error(e);process.exitCode=1});
