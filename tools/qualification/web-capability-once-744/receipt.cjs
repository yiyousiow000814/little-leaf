'use strict';
// Offline-only candidate. No browser launch or repository mutation.
// A server-generated nonce on actual response headers correlates the independent
// browser NetLog observation to the case/server ledger; no guessed timestamps.
const crypto=require('node:crypto');
const ROUTES=['normal','threaded','fallback','reject','fault'];
const AUDIO=/^\/(?:threaded-)?index\.audio(?:\.position)?\.worklet\.js$/;
const TOKEN=/^[a-f0-9]{32}$/;
const HEADER='x-ll-worklet-receipt';
const fail=reason=>({ok:false,reason});
const expected=route=>['normal','threaded','fallback'].includes(route)?['.audio.worklet.js','.audio.position.worklet.js'].map(n=>(route==='threaded'?'/threaded-index':'/index')+n):[];
const token=()=>crypto.randomBytes(16).toString('hex');
function safeHeaders(lines){
 if(!Array.isArray(lines)||lines.length<2||lines.length>64||lines.some(x=>typeof x!=='string'||x.length>4096||/[\r\n]/.test(x)))return null;
 if(!/^HTTP\/1\.[01] 200(?: [^\r\n]*)?$/.test(lines[0]))return null;
 const m=new Map();
 for(const line of lines.slice(1)){
  const p=line.indexOf(':');if(p<1)return null;
  const k=line.slice(0,p).toLowerCase(),v=line.slice(p+1).trim();
  if(!/^[a-z0-9-]+$/.test(k)||m.has(k))return null;
  m.set(k,v);
 }
 if(!TOKEN.test(m.get(HEADER)||'')||!/^text\/javascript(?:;\s*charset=utf-8)?$/i.test(m.get('content-type')||'')||
 m.get('cross-origin-resource-policy')!=='same-origin'||m.get('cache-control')!=='no-store'||
 m.get('x-content-type-options')!=='nosniff'||m.has('access-control-allow-origin')||m.has('set-cookie')||
 m.has('location')||m.has('content-encoding')||!/^\d+$/.test(m.get('content-length')||''))return null;
 return {receipt:m.get(HEADER),status:200,type:m.get('content-type'),corp:m.get('cross-origin-resource-policy'),coep:m.get('cross-origin-embedder-policy')??null,bytes:Number(m.get('content-length'))};
}
function verifyNetLog(log,origin,ledger,attemptedRoutes){
 // No raw log is persisted by this verifier; output is an allowlisted receipt.
 // Exact source ids + nonce are required. A partial log does not qualify.
 if(typeof origin!=='string'||!/^http:\/\/127\.0\.0\.1:[1-9][0-9]{0,4}$/.test(origin))return fail('origin');
 let u;try{u=new URL(origin)}catch(_){return fail('origin')};if(u.origin!==origin)return fail('origin');
 if(!Array.isArray(attemptedRoutes)||attemptedRoutes.length!==ROUTES.length||attemptedRoutes.some((x,i)=>x!==ROUTES[i]))return fail('case_coverage');
 if(!Array.isArray(ledger)||ledger.length!==6)return fail('ledger_count');
 const tokens=new Map(); const sizes={'.audio.worklet.js':7298,'.audio.position.worklet.js':2973};
 for(const row of ledger){
  if(!row||!attemptedRoutes.includes(row.route)||!expected(row.route).includes(row.resource)||
     row.status!==200||row.method!=='GET'||row.finished!==true||!TOKEN.test(row.receipt||'')||tokens.has(row.receipt)||
     row.bytes!==sizes[Object.keys(sizes).find(k=>row.resource.endsWith(k))])return fail('ledger_row');
  tokens.set(row.receipt,row);
 }
 for(const r of ROUTES)if(expected(r).some(n=>ledger.filter(x=>x.route===r&&x.resource===n).length!==1))return fail('ledger_route');
 const constants=log?.constants,events=log?.events;
 const types=constants?.logEventTypes,phases=constants?.logEventPhase,sources=constants?.logSourceType;
 if(constants?.logCaptureMode!=='Default')return fail('capture_mode');
 if(!Array.isArray(events)||events.length===0||events.length>250000||!types||!phases||!sources)return fail('log_shape');
 const start=types.URL_REQUEST_START_JOB,headers=types.HTTP_TRANSACTION_READ_RESPONSE_HEADERS,redirect=types.URL_REQUEST_REDIRECTED,begin=phases.PHASE_BEGIN,end=phases.PHASE_END,none=phases.PHASE_NONE,urlType=sources.URL_REQUEST;
 if([start,headers,redirect,begin,end,none,urlType].some(x=>!Number.isInteger(x))||new Set([start,headers,redirect]).size!==3||new Set([begin,end,none]).size!==3)return fail('log_constants');
 const states=new Map(),seen=new Set(),rows=[],localStarts=[];let unrelated=0;
 for(const e of events){
  if(!e||!Number.isInteger(e.type)||!Number.isInteger(e.phase)||!Number.isSafeInteger(e.source?.id)||!Number.isInteger(e.source?.type))return fail('event_shape');
  if(e.source.type!==urlType)continue;
  const id=e.source.id;
  if(e.type===start&&e.phase===begin){
   const url=e.params?.url,method=e.params?.method;
   if(typeof url!=='string'||typeof method!=='string')return fail('request_shape');
   let q;try{q=new URL(url)}catch(_){return fail('request_url')}
   const audio=AUDIO.test(q.pathname);
   if(q.origin!==origin){
    if(audio)return fail('foreign_worklet');
    unrelated++;continue;
   }
   if(url!==origin+q.pathname||!['GET','HEAD'].includes(method)||localStarts.length>=200)return fail('local_request_scope');
   localStarts.push({resource:q.pathname,method});
   if(!audio)continue;
   if(url!==origin+q.pathname||method!=='GET'||states.has(id))return fail('request_identity');
   states.set(id,{resource:q.pathname,header:null,ended:false});
  }else if(states.has(id)){
   const state=states.get(id);
   if(e.type===redirect)return fail('redirect');
   if(e.type===headers){
    if(e.phase!==none||state.ended||state.header!==null)return fail('duplicate_or_late_response');
    const h=safeHeaders(e.params?.headers);
    if(!h)return fail('response_headers');
    const row=tokens.get(h.receipt);
    if(!row||seen.has(h.receipt)||row.resource!==state.resource||h.bytes!==row.bytes||
       h.coep!==(row.route==='threaded'?'require-corp':null))return fail('response_binding');
    seen.add(h.receipt);state.header=h;rows.push({route:row.route,resource:row.resource,sourceId:id,...h});
   }else if(e.type===start&&e.phase===end){
    if(state.ended||state.header===null||e.params?.net_error!==undefined&&e.params.net_error!==0)return fail('request_end');
    state.ended=true;
   }
  }else if(e.type===headers&&Array.isArray(e.params?.headers)&&e.params.headers.some(x=>typeof x==='string'&&x.toLowerCase().startsWith(HEADER+':'))){
   return fail('orphan_receipt');
  }
 }
 if(states.size!==6||seen.size!==6||[...states.values()].some(s=>!s.ended))return fail('missing_or_unfinished_worklet');
 return {ok:true,scope:'browser-network worklet header observations only',rows,localStarts,unrelatedUrlStarts:unrelated};
}
module.exports={verifyNetLog,token,HEADER};
