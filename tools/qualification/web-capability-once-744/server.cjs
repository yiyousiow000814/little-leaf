'use strict';
// A private exact-only static loopback server. Not an external preview/proxy.
const fs=require('node:fs'),path=require('node:path'),http=require('node:http'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const {createLedger,AUDIO}=require('./ledger.cjs');
const HERE=__dirname;
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const PIN={
 'index.pck':[1776056,'48e13a7f24aea72d8d6c098a32302c7f8c72df3fffd09075de08937a0add80d4'],
 'index.js':[320572,'d2cfafbb7cd83a7fe09a103b598d02ad0b8edbf1c54626dcdf97a57df213f48b'],
 'index.wasm':[37700666,'26b61ce95247012ab3dca3ff51e96d1cdbff44ee91a8c20a83e150afca83f1b6'],
 'index.audio.worklet.js':[7298,'5b476a9c9ce642c0ee4256436d1bc31d9c38f868aca0f9a8e2a57c18d2dec2a3'],
 'index.audio.position.worklet.js':[2973,'be33985bc7160d6bf9646f259cd86b259cd67b02ccb297ee5c44f8ac84327bc8'],
 'threaded-index.js':[358439,'20ef12b0ebc98733e9a8c66d6429d4372f6a36623c0b08e6cd8fdeb40bc3b967'],
 'threaded-index.wasm':[37024354,'e1196d01376a0bf8cff0fe96c9304c19ecdfd98269dae06c99f5d043914e4a07'],
 'threaded-index.audio.worklet.js':[7298,'5b476a9c9ce642c0ee4256436d1bc31d9c38f868aca0f9a8e2a57c18d2dec2a3'],
 'threaded-index.audio.position.worklet.js':[2973,'be33985bc7160d6bf9646f259cd86b259cd67b02ccb297ee5c44f8ac84327bc8']
};
const ROUTES=['normal','threaded','fallback','reject','fault'];
function requireOK(a,msg){if(!a)throw Error(msg);}
function fixedLocalFile(p,cap){
 const st=fs.lstatSync(p);requireOK(st.isFile()&&st.size>0&&st.size<=cap,'Unsafe private served file');
 const b=fs.readFileSync(p);requireOK(b.length===st.size,'File changed while reading');return b;
}
function readBundle(dir,expectedManifest){
 requireOK(/^[a-f0-9]{64}$/.test(expectedManifest),'Explicit reviewed bundle digest required');
 const full=path.resolve(dir);
 requireOK(path.dirname(full)===HERE&&fs.realpathSync(full)===full&&fs.lstatSync(full).isDirectory(),'Only fresh private local bundle directory allowed');
 const expectedNames=[...Object.keys(PIN),'bundle.json'].sort();
 requireOK(JSON.stringify(fs.readdirSync(full).sort())===JSON.stringify(expectedNames),'Unexpected bundle files');
 const manifestBytes=fixedLocalFile(path.join(full,'bundle.json'),64*1024);
 requireOK(sha(manifestBytes)===expectedManifest,'Reviewed bundle manifest mismatch');
 const m=JSON.parse(manifestBytes.toString('utf8'));
 requireOK(m.schema==='LL-hosted-capability-bundle-v1'&&m.admission?.status==='admitted_once_scope'&&m.admission?.attempt==='1'&&m.admission?.mode==='ordinary_play_marker_only'&&
  /^[a-f0-9]{40}$/.test(m.admission.source)&&/^[a-f0-9]{40}$/.test(m.admission.base)&&/^[a-f0-9]{40}$/.test(m.admission.head)&&
  /^[1-9][0-9]*$/.test(m.admission.run)&&m.normal_qualification?.source_commit===m.admission.source&&
  m.normal_qualification?.workflow_run===m.admission.run&&m.normal_qualification?.workflow_attempt==='1'&&m.normal_qualification?.successor_checks===53&&
  m.threaded_qualification?.producer?.identity?.source_commit===m.admission.source&&
  m.threaded_qualification?.producer?.identity?.workflow_run===m.admission.run&&m.threaded_qualification?.producer?.identity?.workflow_attempt==='1'&&
  m.threaded_qualification?.producer?.threaded?.sha256==='1541239534dea19428f7c65bf94e89b2c95e45bdcde92989fd36f46ba85d3bcd'&&
  m.threaded_qualification?.normal_release_manifest_sha256===m.normal_qualification.manifest_sha256&&
  m.chrome_canary?.driver==='1.63.0'&&m.chrome_canary?.browser==='154.0.8037.97'&&m.chrome_canary?.chromiumSandbox===true&&m.chrome_canary?.domVerified===true,
  'Unexpected hosted source/admission/runtime provenance');
 requireOK(JSON.stringify(Object.keys(m.files).sort())===JSON.stringify(Object.keys(PIN).sort()),'Unexpected identity member set');
 const blobs=new Map();
 for(const [n,[size,digest]] of Object.entries(PIN)){
  const b=fixedLocalFile(path.join(full,n),size??(8<<20));
  requireOK((size===null||b.length===size)&&sha(b)===digest&&m.files[n].bytes===b.length&&m.files[n].sha256===digest,'Exact runtime or PCK bytes changed');
  blobs.set('/'+n,b);
 }
 return {blobs,manifestSha:expectedManifest,reference:{normal:m.normal_qualification,threaded:m.threaded_qualification,admission:m.admission,chrome:m.chrome_canary}};
}
const baseHeaders={
 'Cache-Control':'no-store',
 'X-Content-Type-Options':'nosniff',
 'Cross-Origin-Resource-Policy':'same-origin',
 'Referrer-Policy':'no-referrer',
 'Content-Security-Policy':"default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; style-src 'self'; img-src 'self' data: blob:; connect-src 'self'; worker-src 'self' blob:; media-src 'self' blob:; base-uri 'none'; object-src 'none'; frame-ancestors 'none'; form-action 'none'",
 'Permissions-Policy':'cross-origin-isolated=(self), camera=(), microphone=(), geolocation=()'
};
function document(route){
 assert(ROUTES.includes(route));
 return Buffer.from('<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Private Godot capability fixture</title><link rel="stylesheet" href="/probe.css"><script defer src="/contract.js"></script><script defer src="/probe.js"></script></head><body data-route="'+route+'"><main><h1>Private '+route+' capability test</h1><canvas id="canvas" width="320" height="200" aria-label="Private fixture"></canvas><pre id="result" aria-live="polite">waiting</pre></main></body></html>');
}
const mime=n=>n.endsWith('.wasm')?'application/wasm':n.endsWith('.js')?'text/javascript; charset=utf-8':n.endsWith('.css')?'text/css; charset=utf-8':n.endsWith('.pck')?'application/octet-stream':'text/plain; charset=utf-8';
function response(pathname,bundle,staticBodies){
 const headers={...baseHeaders};
 const route=ROUTES.find(r=>pathname==='/'+r+'.html');
 if(route){
  headers['Content-Type']='text/html; charset=utf-8';headers['X-Frame-Options']='DENY';
  if(route==='threaded'){headers['Cross-Origin-Opener-Policy']='same-origin';headers['Cross-Origin-Embedder-Policy']='require-corp';}
  return {status:200,headers,body:document(route),resource:pathname};
 }
 if(pathname==='/favicon.ico')return {status:204,headers,body:Buffer.alloc(0),resource:pathname};
 if(pathname==='/missing.pck')return {status:404,headers,body:Buffer.from('Absent private negative-control package'),resource:pathname};
 const body=staticBodies.get(pathname)||bundle.blobs.get(pathname);
 if(body){
  headers['Content-Type']=mime(pathname);
  // PThread worker scripts are same-origin resources with embedding policy.
  // Normal documents remain unisolated; we never apply isolation to all documents.
  if(pathname.startsWith('/threaded-index.'))headers['Cross-Origin-Embedder-Policy']='require-corp';
  return {status:200,headers,body,resource:pathname};
 }
 return {status:404,headers,body:Buffer.from('Unknown private route'),resource:'unknown'};
}
function createServer(bundle, options={}){
 const staticBodies=new Map(['/contract.js','/probe.js','/probe.css'].map(n=>[n,fixedLocalFile(path.join(HERE,n.slice(1)),65536)]));
 const cap=options.maxServedBytes??200*1024*1024;requireOK(Number.isInteger(cap)&&cap>0&&cap<=200*1024*1024,'Invalid loopback data cap');
 const events=[];let rejected=0,overflow=false,servedBytes=0;
 const netLedger=createLedger();
 const server=http.createServer((req,res)=>{
   const bound=server.address();
   const expectedHost=bound&&'127.0.0.1:'+bound.port;
   const method=req.method,p=req.url;
   const remote=req.socket.remoteAddress;
   let row;
   if(remote!=='127.0.0.1'||req.headers.host!==expectedHost||
      (req.headers.origin!==undefined&&req.headers.origin!=='http://'+expectedHost)||
      req.headers['sec-fetch-site']==='cross-site'||req.headers.range!==undefined||
      !['GET','HEAD'].includes(method)||typeof p!=='string'||p.length>128||!/^(\/)[A-Za-z0-9_.-]+$/.test(p)){
     rejected++;row={status:403,headers:{...baseHeaders},body:Buffer.from('Rejected private request'),resource:'rejected'};
   }else if(events.length>=200){
     overflow=true;row={status:429,headers:{...baseHeaders},body:Buffer.from('Private request envelope exceeded'),resource:'bounded'};
   }else row=response(p,bundle,staticBodies);
   const payload=method==='HEAD'||row.status===204?0:row.body.length;
   if(servedBytes+payload>cap){overflow=true;row={status:429,headers:{...baseHeaders},body:Buffer.alloc(0),resource:'bounded'};}
   else servedBytes+=payload;
   let receipt=null;
   if(AUDIO.test(row.resource)){
    receipt=netLedger.issue(row.resource,method,row.status,row.body.length);
    if(!receipt){rejected++;row={status:403,headers:{...baseHeaders},body:Buffer.from('Rejected worklet ledger request'),resource:'rejected'};}
    else{row.headers[receipt.header]=receipt.value;res.once('finish',()=>receipt.finish());res.once('close',()=>{if(!res.writableFinished)receipt.abort();});}
   }
   if(events.length<200){
    const e={resource:row.resource,status:row.status,method:['GET','HEAD'].includes(method)?method:'other'};
    events.push(e);netLedger.record(e);
   }
   row.headers['Content-Length']=String(row.body.length);
   res.writeHead(row.status,row.headers);
   res.end(method==='HEAD'||row.status===204?undefined:row.body);
 });
 server.requestTimeout=10000;server.headersTimeout=5000;server.keepAliveTimeout=1000;
 const max=options.maxMs??180000;requireOK(Number.isInteger(max)&&max>=1000&&max<=180000,'Invalid local lifetime');
 let timer;
 async function start(){
  await new Promise((resolve,reject)=>{server.once('error',reject);server.listen(0,'127.0.0.1',()=>{server.off('error',reject);resolve()})});
  timer=setTimeout(()=>{server.closeAllConnections?.();server.close();},max);timer.unref();
  return 'http://127.0.0.1:'+server.address().port;
 }
 async function close(){
  clearTimeout(timer);server.closeAllConnections?.();
  if(server.listening)await new Promise(resolve=>server.close(()=>resolve()));
 }
 return {start,close,beginCase:route=>netLedger.begin(route),endCase:(route,proof)=>netLedger.end(route,proof),finishLedger:()=>netLedger.close(),observations(){return {events:events.map(x=>({...x})),rejected,overflow,servedBytes}},server};
}
function allowedPath(p){return ROUTES.some(r=>p==='/'+r+'.html')||Object.hasOwn(PIN,p.slice(1))||['/probe.js','/contract.js','/probe.css','/missing.pck','/favicon.ico'].includes(p)}
module.exports={PIN,ROUTES,readBundle,response,createServer,allowedPath};
if(require.main===module){throw Error('No standalone hosted server entry');}
