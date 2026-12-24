'use strict';
// No browser execution unless invoked explicitly after independent review.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const C=require('./contract.js'),S=require('./server.cjs'),G=require('./gate.cjs'),N=require('./netlog-file.cjs');
const AUDIO_WORKLET=/\.audio(?:\.position)?\.worklet\.js$/;
const LIMITS=Object.freeze({contextCloseMs:4000,responseDrainMs:2000,browserCloseMs:5000,serverCloseMs:2000});
const eventTurn=()=>new Promise(resolve=>setImmediate(resolve));
function bounded(promise,ms){
 if(!Number.isInteger(ms)||ms<1||ms>LIMITS.browserCloseMs)throw Error('Invalid bounded cleanup limit');
 let timer;
 return Promise.race([Promise.resolve(promise),new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('Bounded cleanup deadline')),ms)})])
  .finally(()=>clearTimeout(timer));
}
async function drainResponses(pending,ms){
 // Bounded across the ENTIRE drain, not a fresh deadline for each response.
 // A newly delivered response increments pending, so drain that generation too.
 if(!Number.isInteger(ms)||ms<1||ms>LIMITS.responseDrainMs)throw Error('Invalid response drain limit');
 const deadline=performance.now()+ms;
 function remaining(){const n=Math.ceil(deadline-performance.now());if(n<1)throw Error('Response drain deadline');return n;}
 for(;;){
  const count=pending.length;
  if(count>200)throw Error('Response count limit');
  await bounded(Promise.all(pending.slice(0,count)),remaining());
  await bounded(eventTurn(),remaining());
  if(pending.length===count)return count;
 }
}
function caseLimits(options={}){
 const out={contextCloseMs:options.contextCloseMs??LIMITS.contextCloseMs,responseDrainMs:options.responseDrainMs??LIMITS.responseDrainMs};
 for(const [k,v] of Object.entries(out))if(!Number.isInteger(v)||v<1||v>LIMITS[k])throw Error('Invalid case cleanup limits');
 return out;
}
async function closeOwned(browser,server,started,options={}){
 const browserCloseMs=options.browserCloseMs??LIMITS.browserCloseMs,serverCloseMs=options.serverCloseMs??LIMITS.serverCloseMs;
 for(const [k,v] of Object.entries({browserCloseMs,serverCloseMs}))if(!Number.isInteger(v)||v<1||v>LIMITS[k])throw Error('Invalid owned cleanup limits');
 let browserClosed=browser===null,serverClosed=!started;
 if(browser!==null){
  try{await bounded(browser.close(),browserCloseMs);browserClosed=true;}catch(_){}
 }
 // Even if closing the owned browser fails or exceeds its deadline, always
 // close this test's own loopback listener. No next case can qualify.
 if(started){
  try{await bounded(server.close(),serverCloseMs);serverClosed=true;}catch(_){}
 }
 return {browserClosed,serverClosed};
}
function validateHeaders(h,route){
 const iso=route==='threaded';
 return !!h&&typeof h==='object'&&h['cross-origin-opener-policy']===(iso?'same-origin':undefined)&&h['cross-origin-embedder-policy']===(iso?'require-corp':undefined)&&
  h['cross-origin-resource-policy']==='same-origin'&&h['x-content-type-options']==='nosniff'&&h['cache-control']==='no-store'&&
  (h['content-type']||'').startsWith('text/html')&&!Object.hasOwn(h,'access-control-allow-origin');
}
function positive(route){return ['normal','threaded','fallback'].includes(route);}
function workletPolicy(events,route){
 if(!Array.isArray(events)||!C.modeNames.includes(route))return false;
 const audio=events.filter(e=>AUDIO_WORKLET.test(e?.resource));
 if(!positive(route))return audio.length===0;
 const stem=route==='threaded'?'/threaded-index':'/index';
 const exact=[stem+'.audio.position.worklet.js',stem+'.audio.worklet.js'].sort();
 return audio.length===2&&audio.every(e=>e.method==='GET'&&e.status===200)&&
    JSON.stringify(audio.map(e=>e.resource).sort())===JSON.stringify(exact);
}
function validateCase({route,result,events,headers,workers,pageErrors,blockedExternal,rejected,overflow,observed,contextClosed,observationsDrained,engineDiagnostics,gestureAttempted}){
 if(contextClosed!==true||observationsDrained!==true||!C.verifyFinal(result,route)||!C.verifyEngineDiagnostics(engineDiagnostics,route)||!validateHeaders(headers,route)||pageErrors!==0||blockedExternal!==0||rejected!==0||overflow||
    !workers||workers.foreign!==0||workers.total>32||!Array.isArray(events)||!Array.isArray(observed))return false;
 const get=n=>events.filter(e=>e.resource===n&&e.method==='GET');
 if(!workletPolicy(events,route)||typeof gestureAttempted!=='boolean')return false;
 if(positive(route)){if(gestureAttempted!==result.native.worklet_readiness.gesture_received)return false;}
 else if(gestureAttempted)return false;
 if(get('/'+route+'.html').length!==1||get('/'+route+'.html')[0].status!==200)return false;
 if(events.some(e=>!S.allowedPath(e.resource)||e.method==='other'||(e.status!==200&&e.status!==204&&!(route==='fault'&&e.resource==='/missing.pck'&&e.status===404))))return false;
 for(const n of ['/probe.js','/contract.js','/probe.css'])if(get(n).length!==1)return false;
 // Actual Chromium response headers must corroborate the exact served files.
 function observedExact(name, contentType, embed){
    return observed.some(x=>x.resource===name&&x.status===200&&x.corp==='same-origin'&&
      x.coep===embed&&typeof x.type==='string'&&x.type.startsWith(contentType));
 }
 const normal=['/index.js','/index.wasm','/index.audio.worklet.js','/index.audio.position.worklet.js'];
 const on=['/threaded-index.js','/threaded-index.wasm','/threaded-index.audio.worklet.js','/threaded-index.audio.position.worklet.js'];
 if(route==='reject')return [...normal,...on,'/index.pck','/missing.pck'].every(n=>get(n).length===0)&&workers.total===0;
 if(route==='fault')return get('/index.js').length===1&&get('/missing.pck').length>=1&&get('/missing.pck').length<=5&&get('/index.pck').length===0&&on.every(n=>get(n).length===0)&&observedExact('/index.js','text/javascript',null);
 const isON=route==='threaded',selected=isON?on:normal,other=isON?normal:on;
 return get(selected[0]).length>=1&&get(selected[1]).length>=1&&get('/index.pck').length===1&&get('/missing.pck').length===0&&
  other.every(n=>get(n).length===0)&&
  observedExact(selected[0],'text/javascript',isON?'require-corp':null)&&observedExact(selected[1],'application/wasm',isON?'require-corp':null)&&
  observedExact(selected[2],'text/javascript',isON?'require-corp':null)&&observedExact(selected[3],'text/javascript',isON?'require-corp':null)&&
  observedExact('/index.pck','application/octet-stream',null)&&(!isON||workers.total>0);
}
function browserPath(p,chromium){
 const real=fs.realpathSync('/opt/google/chrome/chrome');
 if(p!=='/opt/google/chrome/chrome'||real!==p||!fs.lstatSync(real).isFile())throw Error('Existing verified hosted Chrome ELF needed');
 fs.accessSync(real,fs.constants.X_OK);
 const fd=fs.openSync(real,'r');try{const b=Buffer.alloc(4);assert.equal(fs.readSync(fd,b,0,4,0),4);if(!b.equals(Buffer.from([0x7f,0x45,0x4c,0x46])))throw Error('Not a real hosted Chrome ELF');}finally{fs.closeSync(fd);}
 return real;
}
function hostContext(env,admission){
 return env.GITHUB_ACTIONS==='true'&&env.RUNNER_ENVIRONMENT==='github-hosted'&&env.RUNNER_OS==='Linux'&&
 env.GITHUB_EVENT_NAME==='pull_request'&&env.GITHUB_RUN_ATTEMPT==='1'&&env.GITHUB_REPOSITORY==='yiyousiow000814/little-leaf'&&
 env.GITHUB_RUN_ID===admission.run&&env.GITHUB_SHA===admission.source&&env.GITHUB_HEAD_REF==='moon/web-capability-once-754-netlog-receipt'&&
 env.PLAY_LOCKED_PROVISION==='true'&&admission.status==='admitted_once_scope'&&admission.mode==='ordinary_play_marker_only';
}
function errorCategory(err){
 const m=String(err?.message||'').slice(0,2048);
 if(/AudioWorkletNode|AudioContext|audioWorklet/i.test(m))return 'audio_initialization_or_teardown';
 if(/WebAssembly|wasm|RuntimeError/i.test(m))return 'wasm_runtime';
 if(/WebGL|GLctx|context lost/i.test(m))return 'webgl_runtime';
 if(/TypeError|null|undefined/i.test(m))return 'other_type_or_null';
 return 'other_page_error';
}
function globalAudit(rows,final,cleanup){
 // Source of truth is the server AFTER the browser and loopback server have
 // both closed. An event arriving between cases must not escape a case's
 // silence/security check. Every observed request must belong to a row.
 const actual=Array.isArray(final?.events)?final.events:[];
 const completeCoverage=Array.isArray(rows)&&Array.isArray(final?.events)&&
  JSON.stringify(rows.flatMap(r=>Array.isArray(r.events)?r.events:[]))===JSON.stringify(actual);
 const boundedWorkletPolicy=completeCoverage&&rows.every(r=>workletPolicy(r.events,r.route));
 const noRejections=final?.rejected===0&&final?.overflow===false&&actual.length<=200;
 const byteBound=Number.isInteger(final?.servedBytes)&&final.servedBytes>=0&&final.servedBytes<=200*1024*1024;
 const allCases=Array.isArray(rows)&&rows.length===C.modeNames.length&&
  rows.every((r,i)=>r.route===C.modeNames[i]&&r.playwrightOnlyQualified===true&&validateCase(r));
 const browserClosed=cleanup?.browserClosed===true,serverClosed=cleanup?.serverClosed===true;
 return {ok:browserClosed&&serverClosed&&completeCoverage&&boundedWorkletPolicy&&noRejections&&byteBound&&allCases,
  browserClosed,serverClosed,completeCoverage,boundedWorkletPolicy,noRejections,byteBound,allCases,
  eventCount:actual.length,rejected:Number.isInteger(final?.rejected)?final.rejected:null,overflow:final?.overflow===true,
  servedBytes:Number.isInteger(final?.servedBytes)?final.servedBytes:null};
}
async function one(browser,origin,server,route,options={}){
 const limits=caseLimits(options),before=server.observations();
 let blockedExternal=0,pageErrors=0,workers={total:0,foreign:0},pending=[],phase='context_setup';
 const responses=[],pageErrorCategories=[],engineDiagnostics=C.emptyEngineDiagnostics(),responseCallbacks=[],headerFailures=[];
 let context=null,result=null,headers=null,failure=null,contextClosed=false,preCloseHeadersDrained=false,drainedCount=-1,after=null,gestureAttempted=false;
 function fail(phase,reason){if(failure===null)failure={phase,reason};}
 try{
  context=await browser.newContext({viewport:{width:640,height:480},acceptDownloads:false,serviceWorkers:'block',permissions:[]});
  await context.route('**/*',r=>{
   let u;try{u=new URL(r.request().url())}catch(_){blockedExternal++;return r.abort();}
   if(u.origin!==origin||u.search||u.hash||!S.allowedPath(u.pathname)){blockedExternal++;return r.abort();}
   return r.continue();
  });
  const page=await context.newPage();
  page.on('pageerror',err=>{pageErrors++;if(pageErrorCategories.length<8)pageErrorCategories.push(errorCategory(err));});
  // Late sanitized events can invalidate an already read positive DOM result.
  // Do not retain or forward any other console text.
  page.on('console',msg=>{C.observeEngineDiagnostic(engineDiagnostics,msg.text());});
  page.on('worker',w=>{
    workers.total++;
    try{const u=new URL(w.url());if(u.origin!==origin||!((u.protocol==='blob:')||S.allowedPath(u.pathname)))workers.foreign++;}
    catch(_){workers.foreign++;}
  });
  context.on('response',r=>{
   if(pending.length>=200){blockedExternal++;return;}
   let u;try{u=new URL(r.url())}catch(_){blockedExternal++;return;}
   if(u.origin!==origin||!S.allowedPath(u.pathname)){blockedExternal++;return;}
   responseCallbacks.push(u.pathname);
   pending.push(Promise.resolve().then(()=>r.allHeaders()).then(h=>responses.push({resource:u.pathname,status:r.status(),
      type:h['content-type']??null,corp:h['cross-origin-resource-policy']??null,coep:h['cross-origin-embedder-policy']??null})).catch(()=>headerFailures.push(u.pathname)));
  });
  phase='navigate_local_document';
  const nav=await page.goto(origin+'/'+route+'.html',{waitUntil:'domcontentloaded',timeout:10000});
  assert(nav&&nav.status()===200&&new URL(page.url()).origin===origin);
  phase='observe_document_headers';
  const h=await nav.allHeaders();
  headers={'cross-origin-opener-policy':h['cross-origin-opener-policy'],
   'cross-origin-embedder-policy':h['cross-origin-embedder-policy'],'cross-origin-resource-policy':h['cross-origin-resource-policy'],
   'x-content-type-options':h['x-content-type-options'],'cache-control':h['cache-control'],'content-type':h['content-type'],
   ...(Object.hasOwn(h,'access-control-allow-origin')?{'access-control-allow-origin':h['access-control-allow-origin']}:{})};
  phase='await_terminal_fixture_receipt';
  // One original host wait envelope for the entire pending-readiness/gesture
  // sequence. Page 25s and native 10s hard deadlines are unchanged.
  const waitDeadline=performance.now()+30000;
  const remaining=()=>{const n=Math.ceil(waitDeadline-performance.now());if(n<1)throw Error('Terminal fixture deadline');return n;};
  if(positive(route)){
   await page.waitForFunction(()=>{const d=document.getElementById('result')?.dataset;return d?.terminal==='true'||d?.workletAwait==='true';},null,{timeout:remaining()});
   // Pending was published by actual native code after data/draw proof.
   // Only if still pending, make at most one actual deliberate input;
   // never dispatch a fake event, modify browser API or disable autoplay.
   const state=await page.locator('#result').evaluate(el=>({terminal:el.dataset.terminal==='true',pending:el.dataset.workletAwait==='true'}),null,{timeout:Math.min(remaining(),2000)});
   if(state.pending&&!state.terminal){
    phase='actual_canvas_activation';
    gestureAttempted=true;
    await page.locator('#canvas').click({timeout:Math.min(remaining(),2000)});
   }
  }
  phase='await_terminal_fixture_receipt';
  await page.waitForFunction(()=>document.getElementById('result')?.dataset.terminal==='true',null,{timeout:remaining()});
  phase='read_terminal_fixture_receipt';
  const text=await page.locator('#result').textContent({timeout:2000});
  if(!text||text.length>16384)throw Error('Invalid private DOM receipt size');
  result=JSON.parse(text);
  // Allow real response headers to resolve while the context still exists.
  phase='observe_resource_headers';
  // This early drain is only opportunistic: a header promise may settle
  // when the context closes. Final bounded drain and actual required
  // header verification are mandatory; never accept an incomplete final.
  try{drainedCount=await drainResponses(pending,limits.responseDrainMs);preCloseHeadersDrained=true;}
  catch(_){drainedCount=-1;}
 }catch(_){fail(phase,'phase_not_qualified');}
 finally{
  if(context!==null){
   try{await bounded(context.close(),limits.contextCloseMs);contextClosed=true;}
   catch(_){fail('context_cleanup','context_cleanup_not_qualified');}
  }
  // The evidence boundary is context closure, not the earlier terminal DOM.
  // Observe any queued response/pageerror callbacks and all late server rows.
  try{drainedCount=await drainResponses(pending,limits.responseDrainMs);}
  catch(_){fail('post_close_observations','response_drain_not_qualified');}
  after=server.observations();
 }
 function snapshot(){
  const evidence={route,result,headers,workers:{...workers},pageErrors,pageErrorCategories:[...pageErrorCategories],engineDiagnostics:{events:engineDiagnostics.events.map(e=>JSON.parse(JSON.stringify(e))),invalid:engineDiagnostics.invalid,overflow:engineDiagnostics.overflow},
   blockedExternal,gestureAttempted,rejected:after.rejected-before.rejected,overflow:after.overflow,
   events:after.events.slice(before.events.length),observed:responses.map(r=>({...r})),
   contextClosed,preCloseHeadersDrained,observationsDrained:drainedCount===pending.length,responseCallbacks:[...responseCallbacks],headerFailures:[...headerFailures]};
  const row={...evidence,...(failure??{})};return {...row,playwrightOnlyQualified:failure===null&&validateCase(row),provisionalStatus:G.classify(row)};
 }
 async function finalize(){
  // The runner calls this AGAIN only after browser and server closure. The
  // mutable pageerror/worker/etc counters remain live until final output.
  // A prior timeout/failure cannot be erased by eventually closing.
  try{drainedCount=await drainResponses(pending,limits.responseDrainMs);}
  catch(_){fail('final_observations','response_drain_not_qualified');}
 }
 return {snapshot,finalize};
}
async function run(args){
 const [flag,dir,digest,exe]=args;
 if(args.length!==4||flag!=='--run-approved-hosted'||!dir||!digest||!exe)throw Error('Explicit separately authorized hosted invocation, bundle digest and verified existing executable required');
 // Confirm real executable and exact bundle before opening server or browser.
 const bundle=S.readBundle(dir,digest);
 if(!hostContext(process.env,bundle.reference.admission))throw Error('Denied hosted capability context');
 // Consume this exact, freshly staged invocation before trying any browser.
 const ticket=fs.openSync(path.join(path.dirname(path.resolve(dir)),'consumed.json'),'wx',0o600);
 try{fs.writeFileSync(ticket,JSON.stringify({scope:'one hosted capability attempt',bundleSha:digest,run:bundle.reference.admission.run})+'\n');}
 finally{fs.closeSync(ticket);}

 const modulePath=path.join(process.env.RUNNER_TEMP||'', 'inbox-browser-tools/node_modules/playwright');
 if(process.env.PLAYWRIGHT_MODULE!==modulePath||!path.isAbsolute(modulePath)||fs.realpathSync(modulePath)!==modulePath)throw Error('Expected already provisioned exact Playwright');
 const playwrightPkg=JSON.parse(fs.readFileSync(path.join(modulePath,'package.json'),'utf8'));
 if(playwrightPkg.version!=='1.63.0')throw Error('Playwright version changed');
 const {chromium}=require(modulePath);
 const real=browserPath(exe,chromium);
 const server=S.createServer(bundle,{maxMs:165000});
 let browser=null,started=false,closePromise=null,hard,phase='local_server_start',sessions=[],aborting=false;
 function close(){
  if(closePromise!==null)return closePromise;
  closePromise=closeOwned(browser,server,started);
  return closePromise;
 }
 function hardStop(){
  // The existing outer process-group deadline still applies. A failed or
  // stalled cleanup cannot qualify, and cannot hold the runner indefinitely.
  if(aborting)return;
  aborting=true;process.exitCode=2;setTimeout(()=>process.exit(2),8000).unref();
  close().then(()=>process.exit(2),()=>process.exit(2));
 }
 process.once('SIGTERM',hardStop);process.once('SIGINT',hardStop);
 hard=setTimeout(hardStop,155000);
 let browserVersion=null,caughtPhase=null,output,capture=null,origin=null;
 try{
  origin=await server.start();started=true;
  capture=N.allocate(path.dirname(path.resolve(dir)));
  // Do not disable browser sandbox, cross-origin security, or route via remote
  // browser. No automatic installation/fallback.
  phase='browser_launch';
  browser=await chromium.launch({executablePath:real,headless:false,chromiumSandbox:true,
   env:{...process.env,TMPDIR:capture.dir},args:['--disable-background-networking',...capture.args],timeout:15000});
  browserVersion=browser.version();
  if(browserVersion!==bundle.reference.chrome.browser)throw Error('Hosted Chrome version changed');
  phase='browser_cases';
  for(const route of C.modeNames){
   if(!server.beginCase(route))throw Error('case epoch not qualified');
   const session=await one(browser,origin,server,route);sessions.push(session);
   const row=session.snapshot();
   if(!server.endCase(route,{contextClosed:row.contextClosed,drained:row.observationsDrained})||row.provisionalStatus==='HOLD')break;
  }
 }catch(_){caughtPhase=phase;}
 try{
  phase='final_owned_cleanup';
  const cleanup=await close();
  // A successful close means no owned browser context/process or HTTP
  // listener remains. Drain delivered events after closure, then take
  // the *only* final snapshots used for a positive result.
  await eventTurn();
  await Promise.all(sessions.map(session=>session.finalize()));
  await eventTurn();
  const rows=sessions.map(session=>session.snapshot());
  const ledger=server.finishLedger();
  const netlog=capture?N.readAndRemove(capture,cleanup.browserClosed):{ok:false,reason:'capture_missing'};
  const final=netlog.ok?G.finalize(rows,ledger,netlog.log,origin,cleanup,server.observations()):{ok:false,reason:netlog.reason};
  if(caughtPhase!==null||!final.ok||aborting){
   output={status:'HOLD',scope:'private actual capability test, no FPS',
    reason:caughtPhase!==null?'browser_or_local_runtime_not_qualified':'final_observations_not_qualified',
    phase:caughtPhase??phase,browserOpened:browser!==null,browserVersion,bundleSha:digest,rows,final};
   process.exitCode=2;
  }else output={status:'minimal_private_browser_capability_verified',browserVersion,bundleSha:digest,
    scope:'same exact new 1776056-byte synthetic real-resource PCK, idle stock Worklet readiness and browser feature/draw/worker only; not production gameplay/GPU/display FPS',rows,final};
 }catch(_){
  output={status:'HOLD',scope:'private actual capability test, no FPS',
   reason:'final_observations_not_qualified',phase,browserOpened:browser!==null,browserVersion,bundleSha:digest,
   rows:sessions.map(session=>session.snapshot())};process.exitCode=2;
 }finally{
  const cleanup=await close();
  // Keep the independent hard deadline active if cleanup was not confirmed.
  // The unchanged outer provider process-group timeout is the final bound
  // on this failed private run; failure is never reported as successful.
  if(cleanup.browserClosed&&cleanup.serverClosed)clearTimeout(hard);
 }
 console.log(JSON.stringify(output,null,2));
}
module.exports={validateCase,validateHeaders,browserPath,hostContext,errorCategory,one,globalAudit,bounded,drainResponses,closeOwned};
if(require.main===module){run(process.argv.slice(2)).catch(()=>{console.error('HOLD: exact separately authorized hosted admission or runtime unavailable');process.exitCode=2;});}
