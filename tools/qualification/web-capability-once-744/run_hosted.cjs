'use strict';
// No browser execution unless invoked explicitly after independent review.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const C=require('./contract.js'),S=require('./server.cjs');
function validateHeaders(h,route){
 const iso=route==='threaded';
 return h['cross-origin-opener-policy']===(iso?'same-origin':undefined)&&h['cross-origin-embedder-policy']===(iso?'require-corp':undefined)&&
  h['cross-origin-resource-policy']==='same-origin'&&h['x-content-type-options']==='nosniff'&&h['cache-control']==='no-store'&&
  (h['content-type']||'').startsWith('text/html')&&!Object.hasOwn(h,'access-control-allow-origin');
}
function validateCase({route,result,events,headers,workers,pageErrors,blockedExternal,rejected,overflow,observed}){
 if(!C.verifyFinal(result,route)||!validateHeaders(headers,route)||pageErrors!==0||blockedExternal!==0||rejected!==0||overflow||
    !workers||workers.foreign!==0||workers.total>32||!Array.isArray(events)||!Array.isArray(observed))return false;
 const get=n=>events.filter(e=>e.resource===n&&e.method==='GET');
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
 env.GITHUB_RUN_ID===admission.run&&env.GITHUB_SHA===admission.source&&env.GITHUB_HEAD_REF==='moon/web-capability-once-744'&&
 env.PLAY_LOCKED_PROVISION==='true'&&admission.status==='admitted_once_scope'&&admission.mode==='ordinary_play_marker_only';
}
async function one(browser,origin,server,route){
 const before=server.observations();
 let blockedExternal=0,pageErrors=0,workers={total:0,foreign:0},pending=[],phase='context_setup';
 const responses=[];
 const context=await browser.newContext({viewport:{width:640,height:480},acceptDownloads:false,serviceWorkers:'block',permissions:[]});
 try{
  await context.route('**/*',r=>{
   let u;try{u=new URL(r.request().url())}catch(_){blockedExternal++;return r.abort();}
   if(u.origin!==origin||u.search||u.hash||!S.allowedPath(u.pathname)){blockedExternal++;return r.abort();}
   return r.continue();
  });
  const page=await context.newPage();
  page.on('pageerror',()=>pageErrors++);
  page.on('worker',w=>{
    workers.total++;
    try{const u=new URL(w.url());if(u.origin!==origin||!((u.protocol==='blob:')||S.allowedPath(u.pathname)))workers.foreign++;}
    catch(_){workers.foreign++;}
  });
  context.on('response',r=>{
   if(pending.length>=200){blockedExternal++;return;}
   let u;try{u=new URL(r.url())}catch(_){blockedExternal++;return;}
   if(u.origin!==origin||!S.allowedPath(u.pathname)){blockedExternal++;return;}
   pending.push(r.allHeaders().then(h=>responses.push({resource:u.pathname,status:r.status(),
      type:h['content-type']??null,corp:h['cross-origin-resource-policy']??null,coep:h['cross-origin-embedder-policy']??null})).catch(()=>{}));
  });
  phase='navigate_local_document';
  const nav=await page.goto(origin+'/'+route+'.html',{waitUntil:'domcontentloaded',timeout:10000});
  assert(nav&&nav.status()===200&&new URL(page.url()).origin===origin);
  phase='observe_document_headers';
  const headers=await nav.allHeaders();
  phase='await_terminal_fixture_receipt';
  await page.waitForFunction(()=>document.getElementById('result')?.dataset.terminal==='true',null,{timeout:30000});
  phase='read_terminal_fixture_receipt';
  const text=await page.locator('#result').textContent({timeout:2000});
  if(!text||text.length>16384)throw Error('Invalid private DOM receipt size');
  const result=JSON.parse(text);
  phase='observe_resource_headers';
  await Promise.all(pending);
  const after=server.observations();
  const evidence={route,result,headers:{'cross-origin-opener-policy':headers['cross-origin-opener-policy'],
    'cross-origin-embedder-policy':headers['cross-origin-embedder-policy'],'cross-origin-resource-policy':headers['cross-origin-resource-policy'],
    'x-content-type-options':headers['x-content-type-options'],'cache-control':headers['cache-control'],'content-type':headers['content-type'],
    ...(Object.hasOwn(headers,'access-control-allow-origin')?{'access-control-allow-origin':headers['access-control-allow-origin']}:{})},
    workers,pageErrors,blockedExternal,rejected:after.rejected-before.rejected,overflow:after.overflow,
    events:after.events.slice(before.events.length),observed:responses};
  if(!validateCase(evidence))return {ok:false,...evidence};
  return {ok:true,...evidence};
 }catch(_){
  const after=server.observations();
  return {ok:false,route,phase,reason:'phase_not_qualified',workers,pageErrors,blockedExternal,
    rejected:after.rejected-before.rejected,overflow:after.overflow,events:after.events.slice(before.events.length)};
 }finally{await context.close();}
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
 let browser=null,started=false,closing=false,hard,phase='local_server_start',rows=[];
 async function close(){
  if(closing)return;closing=true;clearTimeout(hard);
  if(browser)await browser.close().catch(()=>{});
  if(started)await server.close().catch(()=>{});
 }
 function hardStop(){
  // Even if browser.close stalls, the caller must also impose an external
  // process-group timeout. A timed-out arm is never reported as success.
  process.exitCode=2;setTimeout(()=>process.exit(2),5000).unref();
  close().then(()=>process.exit(2));
 }
 process.once('SIGTERM',hardStop);process.once('SIGINT',hardStop);
 hard=setTimeout(hardStop,155000);
 try{
  const origin=await server.start();started=true;
  // Do not disable browser sandbox, cross-origin security, or route via remote
  // browser. No automatic installation/fallback.
  phase='browser_launch';
  browser=await chromium.launch({executablePath:real,headless:false,chromiumSandbox:true,
   args:['--disable-background-networking'],timeout:15000});
  if(browser.version()!==bundle.reference.chrome.browser)throw Error('Hosted Chrome version changed');
  phase='browser_cases';
  for(const route of ['normal','threaded','fallback','reject','fault']){
   const row=await one(browser,origin,server,route);rows.push(row);
   if(!row.ok){
    console.log(JSON.stringify({status:'HOLD',scope:'private actual capability test, no FPS',browserVersion:browser.version(),bundleSha:digest,rows},null,2));
    process.exitCode=2;return;
   }
  }
  console.log(JSON.stringify({status:'minimal_private_browser_capability_verified',browserVersion:browser.version(),bundleSha:digest,
    scope:'same exact 1.774MB synthetic real-resource PCK, browser feature/draw/worker only; not production gameplay/GPU/display FPS',rows},null,2));
 }catch(e){
  // Preserve only a fixed failure category, not URLs, account data or arbitrary stacks.
  console.log(JSON.stringify({status:'HOLD',scope:'private browser capability, no FPS',reason:'browser_or_local_runtime_not_qualified',phase,browserOpened:browser!==null,bundleSha:digest,rows}));
  process.exitCode=2;
 }finally{await close();}
}
module.exports={validateCase,validateHeaders,browserPath,hostContext};
if(require.main===module)run(process.argv.slice(2)).catch(e=>{console.error('HOLD: approved hosted browser prerequisites unavailable');process.exitCode=2});
