'use strict';
// Offline-only bridge, intentionally not wired to any runner/admission.
// The old non-Worklet predicate is reproduced unchanged, with actual separate
// Worklet observations as the only injected predicate.
const C=require('./contract.js');
const S=require('./server.cjs');
const {verifyNetLog}=require('./receipt.cjs');
const {names,ROUTES,AUDIO}=require('./ledger.cjs');
const AUDIO_WORKLET=/\.audio(?:\.position)?\.worklet\.js$/;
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
function validateCase({route,result,events,headers,workers,pageErrors,blockedExternal,rejected,overflow,observed,contextClosed,observationsDrained,engineDiagnostics,gestureAttempted},workletObservation){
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
  workletObservation(selected[2],isON?'require-corp':null)&&workletObservation(selected[3],isON?'require-corp':null)&&
  observedExact('/index.pck','application/octet-stream',null)&&(!isON||workers.total>0);
}

function workletCheck(row,resource,coep){
 const entries=row.observed.filter(x=>x?.resource===resource);
 if(entries.length>1)return 'invalid';
 if(entries.length===0)return 'missing';
 const x=entries[0];
 return x.status===200&&x.corp==='same-origin'&&x.coep===coep&&typeof x.type==='string'&&x.type.startsWith('text/javascript')?'observed':'invalid';
}
function classify(row){
 if(!row||!Array.isArray(row.observed)||!Array.isArray(row.events))return 'HOLD';
 if(row.phase||row.reason&&row.reason!=='final_observations_not_qualified')return 'HOLD';
 const expected=names(row.route);
 if(row.observed.some(x=>AUDIO.test(x?.resource)&&!expected.includes(x.resource)))return 'HOLD';
 if(!validateCase(row,(resource,coep)=>workletCheck(row,resource,coep)!=='invalid'))return 'HOLD';
 // This is NOT PASS. Missing independent evidence is allowed to proceed to
 // the next case only, never to qualify the run.
 return expected.some(n=>workletCheck(row,n,row.route==='threaded'?'require-corp':null)==='missing')?'PROVISIONAL_MISSING_WORKLET':'READY_FOR_FINAL_AUDIT';
}
function finalize(rows,ledger,rawLog,origin,cleanup,serverFinal){
 const fail=reason=>({ok:false,reason});
 if(!Array.isArray(rows)||rows.length!==5||rows.some((r,i)=>r.route!==ROUTES[i]||classify(r)==='HOLD'))return fail('case_coverage');
 if(cleanup?.browserClosed!==true||cleanup?.serverClosed!==true||!ledger?.ok||ledger.invalid||!ledger.closed||
 !Array.isArray(ledger.events)||!Array.isArray(serverFinal?.events)||serverFinal.rejected!==0||serverFinal.overflow||
 !Number.isInteger(serverFinal.servedBytes)||serverFinal.servedBytes<0||serverFinal.servedBytes>200*1024*1024)return fail('cleanup_or_server');
 const expectedEvents=rows.flatMap(r=>r.events.map(e=>({route:r.route,resource:e.resource,method:e.method,status:e.status})));
 if(JSON.stringify(expectedEvents)!==JSON.stringify(ledger.events)||JSON.stringify(rows.flatMap(r=>r.events))!==JSON.stringify(serverFinal.events))return fail('event_coverage');
 const net=verifyNetLog(rawLog,origin,ledger.rows,ledger.attempted);
 if(!net.ok)return fail(net.reason);
 // Unrelated URL starts currently fail closed, including browser startup.
 // Their possible exact allowlist is a future real observation question.
 if(net.unrelatedUrlStarts!==0)return fail('unrelated_url_starts');
 // Chromium bounded logging may rotate or drop old records. Every real local
 // request, including the earliest document, must remain represented by a
 // local start event. Not a claim of lossless global browser startup capture.
 const keys=events=>events.map(e=>e.method+' '+e.resource).sort();
 if(JSON.stringify(keys(net.localStarts))!==JSON.stringify(keys(serverFinal.events)))return fail('local_start_coverage');
 for(const row of rows){
  const match=(resource,coep)=>{
   const hits=net.rows.filter(n=>n.route===row.route&&n.resource===resource);
   if(hits.length!==1||hits[0].coep!==coep)return false;
   const pw=workletCheck(row,resource,coep);
   return pw!=='invalid';
  };
  if(!validateCase(row,match))return fail('final_case');
 }
 return {ok:true,scope:'synthetic capability evidence, not game FPS',workletNetwork:net.rows};
}
module.exports={classify,finalize};
