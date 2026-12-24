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
 return {route,result:base(route),headers:headers(route),workers:{total:worker?2:0,foreign:0},pageErrors:0,blockedExternal:0,rejected:0,overflow:false,events:routes,observed};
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
  e=>{e.observed[1].coep=null},e=>{e.pageErrors=1},e=>{e.blockedExternal=1},e=>{e.rejected=1},e=>{e.overflow=true}
 ]){let e=copy(envelope('threaded'));mutate(e);no(R.validateCase(e));}
 const r=envelope('reject');r.events.push({resource:'/threaded-index.js',status:200,method:'GET'});no(R.validateCase(r));
 const f=envelope('fault');f.events.push({resource:'/index.pck',status:200,method:'GET'});no(R.validateCase(f));
 const n=envelope('fallback');n.headers['cross-origin-embedder-policy']='require-corp';no(R.validateCase(n));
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
  const c=configs[0];eq(c.persistentPaths.length,0);eq(c.args.length,0);eq(c.gdextensionLibs.length,0);eq(c.serviceWorker,'');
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
 const env={GITHUB_ACTIONS:'true',RUNNER_ENVIRONMENT:'github-hosted',RUNNER_OS:'Linux',GITHUB_EVENT_NAME:'pull_request',GITHUB_RUN_ATTEMPT:'1',GITHUB_REPOSITORY:'yiyousiow000814/little-leaf',GITHUB_RUN_ID:'123',GITHUB_SHA:adm.source,GITHUB_HEAD_REF:'moon/web-capability-once-744',PLAY_LOCKED_PROVISION:'true'};
 ok(R.hostContext(env,adm));
 for(const [k,v] of Object.entries(env)){no(R.hostContext({...env,[k]:'wrong'},adm));}
 assert.throws(()=>S.createServer(b,{maxServedBytes:200*1024*1024+1}));checks++;
 const capped=S.createServer({blobs:new Map([['/index.pck',Buffer.alloc(8)]])},{maxMs:2000,maxServedBytes:12});
 const local=await capped.start();
 try{eq((await request(local,'/index.pck')).status,200);eq((await request(local,'/index.pck')).status,429);eq(capped.observations().servedBytes,8);ok(capped.observations().overflow);}
 finally{await capped.close();}
}
(async()=>{coreTests();await shellTests();await socketTests();console.log(JSON.stringify({checks,scope:'offline pure gate and simulated page protocol; actual loopback HTTP headers with synthetic tiny bodies; no actual browser or official ON binary',browser_executed:false},null,2));})().catch(e=>{console.error(e);process.exitCode=1});
