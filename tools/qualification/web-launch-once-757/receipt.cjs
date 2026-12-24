'use strict';
// Independent launch-only receipt. No fixture, audio, user data or gameplay.
const HEADER='x-ll-launch-receipt';
const ROUTE='/launch-canary';
const BODY=Buffer.from('<!doctype html><meta charset=utf-8><link rel=icon href="data:,"><title>LL isolated launch canary</title><p id="proof">isolated launch canary</p>');
const REQUIRED={'content-type':'text/html; charset=utf-8','cache-control':'no-store','cross-origin-resource-policy':'same-origin','cross-origin-embedder-policy':'require-corp','cross-origin-opener-policy':'same-origin','x-content-type-options':'nosniff','content-length':String(BODY.length)};
const fail=reason=>({ok:false,reason});
function validOrigin(s){try{const u=new URL(s);return /^http:\/\/127\.0\.0\.1:[1-9]\d{0,4}$/.test(s)&&u.origin===s;}catch(_){return false;}}
function parseHeaders(lines,nonce){
 if(!Array.isArray(lines)||lines.length<2||lines.length>64||lines.some(s=>typeof s!=='string'||s.length>4096||/[\r\n]/.test(s))||!/^HTTP\/1\.[01] 200(?: [^\r\n]*)?$/.test(lines[0]))return false;
 const map=new Map();
 for(const l of lines.slice(1)){const i=l.indexOf(':');if(i<1)return false;const k=l.slice(0,i).toLowerCase();if(!/^[a-z0-9-]+$/.test(k)||map.has(k))return false;map.set(k,l.slice(i+1).trim());}
 return map.get(HEADER)===nonce && Object.entries(REQUIRED).every(([k,v])=>map.get(k)===v) && !['set-cookie','location','content-encoding','access-control-allow-origin'].some(k=>map.has(k));
}
function verify(log,origin,server){
 if(!validOrigin(origin)||!server||!Array.isArray(server.rows)||server.rows.length!==1||server.rejected!==0||server.closed!==true)return fail('server_scope');
 const row=server.rows[0];
 if(!row||row.route!==ROUTE||row.method!=='GET'||row.status!==200||row.finished!==true||row.bytes!==BODY.length||!/^[a-f0-9]{32}$/.test(row.nonce))return fail('server_row');
 const c=log?.constants, e=log?.events;
 if(c?.logCaptureMode!=='Default'||!Array.isArray(e)||e.length<3||e.length>250000)return fail('log_shape');
 const t=c.logEventTypes,p=c.logEventPhase,s=c.logSourceType;
 const start=t?.URL_REQUEST_START_JOB,h=t?.HTTP_TRANSACTION_READ_RESPONSE_HEADERS,red=t?.URL_REQUEST_REDIRECTED,b=p?.PHASE_BEGIN,end=p?.PHASE_END,none=p?.PHASE_NONE,url=s?.URL_REQUEST;
 if([start,h,red,b,end,none,url].some(v=>!Number.isInteger(v))||new Set([start,h,red]).size!==3||new Set([b,end,none]).size!==3)return fail('log_constants');
 let id=null,header=false,ended=false,foreign=0;
 for(const x of e){
  if(!x||!Number.isInteger(x.type)||!Number.isInteger(x.phase)||!Number.isSafeInteger(x.source?.id)||!Number.isInteger(x.source?.type))return fail('event_shape');
  if(x.source.type!==url)continue;
  if(x.type===start&&x.phase===b){
   if(typeof x.params?.url!=='string'||typeof x.params?.method!=='string')return fail('request_shape');
   let q;try{q=new URL(x.params.url);}catch(_){return fail('request_url');}
   if(q.origin!==origin){foreign++;continue;}
   if(id!==null||x.params.url!==origin+ROUTE||x.params.method!=='GET')return fail('local_request_scope');
   id=x.source.id;
  }else if(id!==null&&x.source.id===id){
   if(x.type===red)return fail('redirect');
   if(x.type===h){if(header||ended||x.phase!==none||!parseHeaders(x.params?.headers,row.nonce))return fail('header_binding');header=true;}
   if(x.type===start&&x.phase===end){if(ended||!header||(x.params?.net_error!==undefined&&x.params.net_error!==0))return fail('request_end');ended=true;}
  }else if(x.type===h&&Array.isArray(x.params?.headers)&&x.params.headers.some(l=>typeof l==='string'&&l.toLowerCase().startsWith(HEADER+':')))return fail('orphan_receipt');
 }
 if(!ended||!header||id===null)return fail('missing_local_receipt');
 // Report only bounded counts and phase; no foreign URL or raw log.
 if(foreign!==0)return {ok:false,reason:'foreign_request_start',foreign};
 return {ok:true,scope:'single local document browser-network receipt',localStarts:1,foreign:0,bytes:BODY.length};
}
function final({browserOpened,browserVersion,contextClosed,browserClosed,scratchCleaned,netlogCleaned,documentVerified,pageErrors,blockedExternal,server,log,origin}){
 if(browserOpened!==true||browserVersion!=='154.0.8037.97'||contextClosed!==true||browserClosed!==true||scratchCleaned!==true||netlogCleaned!==true||documentVerified!==true||pageErrors!==0||blockedExternal!==0)return fail('launch_or_cleanup');
 return verify(log,origin,server);
}
module.exports={HEADER,ROUTE,BODY,REQUIRED,verify,final};
