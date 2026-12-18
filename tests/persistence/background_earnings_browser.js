'use strict';
// Exact, disposable Web witness. No seeds, app hooks, guest injection, synthetic lifecycle events,
// profile reuse, browser clock/timer replacement, on-disk player stores, or remote requests.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const os=require('node:os');
const path=require('node:path');
const http=require('node:http');
const cp=require('node:child_process');
const crypto=require('node:crypto');
const {performance}=require('node:perf_hooks');
const ROOT=path.resolve(__dirname,'../..');
const BASE='0976db033150314165ef2f0bc714938556b0bd49';
const TREE='6cbc57f3bff0669318f6553d464d74ca67e644f7';
const BEFORE='e5d1319794971a962c1537c871b43de5f1b9103d';
const BEFORE_FIRST_PARENT='9ca988f94b30b1a119af3844c7e6bda2b4091654';
const VAULT_SHA='67a8a5c1bd9560e08b7e6eacf9dfe21c05a0738455da44fb2b55d57ea0c81fdc';
const HTML_SHA='7c733fc9fd457df03ee151424fd958c075c9e3588194187a64fddc2a4c62e117';
const TEMPLATE_SHA='1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9';
const GODOT_SHA='f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3';
const CHROME='154.0.8037.97', DRIVER='1.63.0';
const HIDDEN_CONTROL_MS=7800, HIDDEN_AWARD_MS=16500, MAX_RUNTIME_MS=360000;
const SHA=/^[0-9a-f]{64}$/, GIT=/^[0-9a-f]{40}$/, ACT=/^[1-9][0-9]*$/;
const FEAT='little_leaf.background_earnings.v1';
const STORE_DB='little-leaf.authoritative.v1';
const WAGE_RATES={chef:18,waiter:11,cleaner:10,cashier:11};
const CHANGED_PATHS=[
  '.github/workflows/build-web.yml','tests/persistence/background_earnings_browser.js',
  'tests/persistence/background_earnings_browser.test.js',
].sort();
const OUTPUT_FILES=['GODOT-AA-LICENSE.txt','index.apple-touch-icon.png','index.audio.position.worklet.js','index.audio.worklet.js',
  'index.html','index.icon.png','index.js','index.pck','index.png','index.wasm'].sort();
// Exact newer Main+patch native layout proof; the browser must independently read Skip text
// and verify actual signals. Geometry is not accepted as browser or finance evidence.
const VP={width:1360,height:880};
const OPEN=[691,145], PAUSE=[908,53];
const OPEN_CROP={x:650,y:122,width:83,height:48};
const PAUSE_ICON={x:897,y:41,width:22,height:25};
const WALLET_CROP={x:300,y:100,width:294,height:72};
const STAGES=['scope','artifact','browser-launch','loopback','transport','engine-ready','fresh-authority',
  'closed-control','open-input','insufficient-control','foreground-service','hide-positive','settle',
  'wallet-visual','same-tab','pausing','pause-control','cold-source','cold-reopen','complete'];
const CODES=['BAD_ARGS','SCOPE','TREE_MISMATCH','BUILD_BINDING','INVENTORY','SOURCE_HASH','FILE_HASH','HTML','BOOT_CONTRACT',
  'DRIVER','CHROME','LOOPBACK','TRANSPORT','ENGINE','PROFILE','AUTHORITY','FRESH','EXTERNAL',
  'PAGE_ERROR','LIFECYCLE','CLIP','SKIP_LABEL','WRONG_UI','LEASE','WAGE','LEDGER',
  'CLOCK','EARLY_WINDOW','FLOW_TIMEOUT','WRONG_GRANT','ORDER','ATOMIC','RECOVERY',
  'PAUSE_NOT_OBSERVED','UNEXPECTED','TIMEOUT','NO_WALLET_VISUAL','DUPLICATE','STALE','ABORTED'];
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const json=v=>JSON.stringify(v);
const same=(a,b)=>json(a)===json(b);
const nat=(x,max=1e9)=>Number.isSafeInteger(x)&&x>=0&&x<=max;
const req=(yes,code)=>{if(!yes)throw Object.assign(Error(code),{code});};
const git=(...a)=>cp.execFileSync('git',a,{cwd:ROOT,encoding:'utf8',timeout:10000}).trim();
const sleep=ms=>new Promise(resolve=>setTimeout(resolve,ms));
function gateEnv(env) {
  req(env.GITHUB_EVENT_NAME==='pull_request'&&env.GITHUB_REPOSITORY==='yiyousiow000814/little-leaf'&&
    env.GITHUB_RUN_ATTEMPT==='1'&&ACT.test(env.GITHUB_RUN_ID)&&ACT.test(env.WEB_ARTIFACT_ID)&&
    GIT.test(env.GITHUB_SHA)&&GIT.test(env.PROOF_HEAD)&&env.PROOF_BEFORE===BEFORE,'SCOPE');
}
function verifyScope(env) {
  gateEnv(env);
  const c=env.GITHUB_SHA, h=env.PROOF_HEAD, b=env.PROOF_BEFORE;
  req(git('rev-parse','HEAD')===c&&git('status','--porcelain','--untracked-files=no')===''&&
    git('rev-list','--parents','-n','1',c)===c+' '+BASE+' '+h&&
    git('rev-list','--parents','-n','1',h)===h+' '+b,'SCOPE');
  req(git('rev-parse',b+'^{tree}')===TREE&&
    git('rev-list','--parents','-n','1',b)===b+' '+BEFORE_FIRST_PARENT+' '+BASE&&
    git('rev-parse',h+'^{tree}')===git('rev-parse',c+'^{tree}'),'TREE_MISMATCH');
  req(same(git('diff','--name-only','--diff-filter=AM','--no-renames',b,h).split('\n').sort(),CHANGED_PATHS)&&
    same(git('diff','--name-only','--no-renames',b,h).split('\n').sort(),CHANGED_PATHS),'TREE_MISMATCH');
  return {source_commit:c,source_tree:git('rev-parse','HEAD^{tree}'),production_tree:TREE,ordinary_artifact:env.WEB_ARTIFACT_ID};
}
function safeRegular(root,n,sizeLimit,code='FILE_HASH') {
  req(typeof n==='string'&&/^(?:[A-Za-z0-9_.-]+\/)*[^\/\\]+$/.test(n)&&
    !n.split('/').some(x=>x==='..'||x==='.')&&!n.includes('\\'),'INVENTORY');
  const p=path.join(root,n), s=fs.lstatSync(p);
  req(s.isFile()&&!s.isSymbolicLink()&&s.size>0&&s.size<=sizeLimit,code);
  return fs.readFileSync(p);
}
function resource(name) {
  if(name.startsWith('game/'))return name.slice(5);
  if(name.startsWith('platform/web/'))return name.slice(9);
  return null;
}
function inventory(source) {
  const chosen={};
  for(const n of source) {
    const r=resource(n);
    if(!r||(!['project.godot','main.tscn','export_presets.cfg','cafe_planes.bin','steam.bin','terrain.bin','traffic.bin'].includes(r)&&
      !['assets','data','scripts','shaders','web'].includes(r.split('/')[0])))continue;
    req(!Object.hasOwn(chosen,r),'INVENTORY');
    chosen[r]=n;
  }
  return chosen;
}
function validateManifest(m,b,env) {
  req(m?.schema_version===1&&m.source_commit===b.source_commit&&m.source_tree===b.source_tree&&
    m.workflow_run===env.GITHUB_RUN_ID&&m.workflow_attempt==='1'&&m.tag===''&&
    m.version==='0.1.11-pre.'+b.source_commit.slice(0,8)&&m.godot==='4.6.3.stable.official.7d41c59c4'&&
    m.toolchain_verification==='checksum-pinned-official-archives'&&m.packed_smoke==='passed'&&
    m.browser_runtime==='not_covered_by_headless_ci'&&m.test_processes===164&&nat(m.engine_checks)&&m.engine_checks>0&&SHA.test(m.test_report_sha256),'BUILD_BINDING');
  const l=m.toolchain_receipt;
  req(m.web_template_sha256===TEMPLATE_SHA&&l?.templates?.member_sha256===TEMPLATE_SHA&&
    l.templates.member==='templates/web_nothreads_release.zip'&&
    l.templates.archive_sha256==='3fbe2c0e2dec9d537ab9ec97bcf8da91dcf23357fc51f67092dd068d839290a8'&&
    l.godot?.member_sha256===GODOT_SHA&&l.godot.archive_sha256==='d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3','BUILD_BINDING');
  req(Object.keys(m.projected_metadata_sha256??{}).sort().join(',')==='data/release_notes.json,project.godot'&&
    Object.values(m.projected_metadata_sha256).every(x=>SHA.test(x)),'BUILD_BINDING');
}
function exportCheck(web,b,env) {
  const raw=safeRegular(web,'release-manifest.json',524288);
  const m=JSON.parse(raw);
  validateManifest(m,b,env);
  req(same(fs.readdirSync(web).sort(),[...OUTPUT_FILES,'release-manifest.json'].sort())&&
    same(Object.keys(m.files??{}).sort(),OUTPUT_FILES),'INVENTORY');
  const inventorySource=inventory(cp.execFileSync('git',['ls-files','-z'],{cwd:ROOT,encoding:'utf8',timeout:10000}).split('\0'));
  req(same(Object.keys(m.production_sha256??{}).sort(),Object.keys(inventorySource).sort()),'INVENTORY');
  for(const [r,n] of Object.entries(inventorySource))req(SHA.test(m.production_sha256[r])&&
    m.production_sha256[r]===hash(safeRegular(ROOT,n,80000000,'SOURCE_HASH')),'SOURCE_HASH');
  req(m.production_sha256['web/little_leaf_shell.html']===HTML_SHA&&m.production_sha256['web/little_leaf_vault.js']===VAULT_SHA,'SOURCE_HASH');
  const data={};
  for(const n of OUTPUT_FILES) {
    const bytes=safeRegular(web,n,n==='index.pck'?256*1024*1024:n==='index.wasm'?64*1024*1024:2*1024*1024);
    req(nat(m.files[n]?.bytes)&&bytes.length===m.files[n].bytes&&hash(bytes)===m.files[n].sha256,'FILE_HASH');
    data[n]=bytes;
  }
  const html=data['index.html'], vault=safeRegular(ROOT,inventorySource['web/little_leaf_vault.js'],2097152);
  req(html.indexOf(vault)>=0&&html.indexOf(vault)===html.lastIndexOf(vault)&&
    !html.includes('crazygames-sdk')&&!html.includes('little_leaf_firebase_boot')&&
    data['index.wasm'].subarray(0,4).equals(Buffer.from([0,97,115,109]))&&data['index.pck'].subarray(0,4).toString()==='GDPC','HTML');
  const cookie={...b,manifest_sha256:hash(raw),file_hashes:Object.fromEntries(OUTPUT_FILES.map(n=>[n,m.files[n].sha256]))};
  return {data,cookie};
}
function reportWriter(dir) {
  const history=[], trace=[], facts={};
  const start=performance.now();
  let current='scope', terminal=false;
  const update=(status,code=null)=>{
    const pkg={schema:1,status,stage:current,code,elapsed_ms:Math.round(performance.now()-start),history,
      trace,facts,no_player_profile:true,no_fabricated_game_state:true,
      evaluated_candidate_browser:status==='passed'&&current==='complete'};
    const text=json(pkg)+'\n';
    req(Buffer.byteLength(text)<24000,'INVENTORY');
    const dest=path.join(dir,'browser-receipt.json');
    fs.writeFileSync(dest+'.tmp',text,{mode:0o600});fs.renameSync(dest+'.tmp',dest);
  };
  function stage(name) {
    if(terminal)return;
    req(STAGES.includes(name)&&history.length<26,'SCOPE');
    current=name;history.push([name,Math.round(performance.now()-start)]);
    update('running');
  }
  function event(kind,value) {
    if (trace.length>=32)return;
    req(['hidden','visible','pagehide'].includes(kind)&&nat(value),'LIFECYCLE');
    trace.push([kind,value]);update('running');
  }
  function abort(err) {
    if(terminal)return;
    terminal=true;
    const code=CODES.includes(err?.code)?err.code:err?.name==='TimeoutError'?'TIMEOUT':'UNEXPECTED';
    update('failed',code);
    console.error('BACKGROUND_WEB_FAILED '+current+' '+code);process.exitCode=1;
  }
  return {stage,event,facts,abort,preflightPass(){terminal=true;update('preflight-passed');},pass(){stage('complete');terminal=true;update('passed');
    console.log('BACKGROUND_WEB_PASSED '+facts.binding.source_commit);},status:()=>current};
}
function compactLedger(state) {
  return {revision:state.revision,coins:state.coins,earned:state.earned,served:state.served,
    payroll_paid:state.paid,payroll_due:state.due,payroll_accrued_ms:Math.round(state.accrued*1000),
    layout_sha256:state.layout,receipt_amount:state.receipt?.amount??null,receipt_sha256:state.receipt?hash(state.receipt.id):null};
}
function ledger(payload,revision) {
  const d=JSON.parse(payload);
  req(d?.schema==='little_leaf_reconstructed_cafe'&&[15,16,17].includes(d.version)&&
    nat(d.coins)&&nat(d.served)&&nat(d.total_earned)&&nat(d.total_wages_paid)&&nat(d.wages_due)&&
    Number.isFinite(d.payroll_accrued)&&d.payroll_accrued>=0&&d.payroll_accrued<=1000&&
    typeof d.operating_open==='boolean'&&Array.isArray(d.items)&&Array.isArray(d.dining_sets)&&
    d.duty_counts&&Object.keys(WAGE_RATES).every(x=>nat(d.duty_counts[x],30))&&
    ['active','skipped'].includes(d.tutorial?.status),'LEDGER');
  const receipt=d.background_earnings??null;
  req(!receipt||(Object.keys(receipt).sort().join(',')==='amount,format,id'&&receipt.format===FEAT&&
    /^[0-9a-f]{32}$/.test(receipt.id)&&nat(receipt.amount)&&receipt.amount>0),'LEDGER');
  const duties=Object.keys(WAGE_RATES).map(k=>d.duty_counts[k]);
  return {revision,coins:d.coins,served:d.served,earned:d.total_earned,paid:d.total_wages_paid,due:d.wages_due,
    accrued:d.payroll_accrued,open:d.operating_open,tutorial:d.tutorial.status,receipt,duties,
    wage:Object.keys(WAGE_RATES).reduce((acc,k)=>acc+d.duty_counts[k]*WAGE_RATES[k],0),
    layout:hash(json([d.items,d.dining_sets,d.owned_parcels,d.built_walls]))};
}
const totals=s=>s.paid+s.due+s.accrued;
function assertEconomy(s,initial) {
  req(s.layout===initial.layout&&same(s.duties,initial.duties)&&s.wage===50&&
    s.earned===s.served*200&&s.coins===initial.coins+s.earned-s.paid+(s.receipt?.amount??0),'LEDGER');
}
function timingBound(h,v) {
  req(h.kind==='hidden'&&v.kind==='visible'&&h.trusted===true&&v.trusted===true&&h.after>=h.before&&v.after>=v.before&&
    h.after-h.before<500&&v.after-v.before<500,'LIFECYCLE');
  const low=(v.before-h.after-20)/1000,high=(v.after-h.before+20)/1000;
  req(low>0&&high>=low&&high-low<1&&Math.abs((v.wall-h.wall)/1000-(low+high)/2)<2,'CLOCK');
  return [low,high];
}
function awardBound({elapsed,eligible,excluded,receipts,incurred}) {
  req(Number.isFinite(eligible)&&Number.isFinite(excluded)&&Number.isFinite(receipts)&&Number.isFinite(incurred)&&
    eligible-excluded>=60&&eligible<=300&&excluded>=0&&excluded<=3&&
    receipts>=200&&receipts%200===0&&incurred>=0&&receipts>incurred&&
    elapsed.length===2&&elapsed[0]>0&&elapsed[1]>=elapsed[0]&&elapsed[1]-elapsed[0]<1,'LEDGER');
  const rate=50/60;
  const low=Math.floor(elapsed[0]*(receipts-incurred)*.75/eligible);
  const high=Math.floor(elapsed[1]*(receipts-incurred+excluded*rate)*.75/(eligible-excluded));
  req(low>=1&&high>=low&&high-low<=2,'CLOCK');
  return {low,high};
}
function checkSettlement(previous, grant, companion, scope, range) {
  req(scope===true&&grant.revision===previous.revision+1&&grant.receipt&&
    grant.receipt.amount>=range.low&&grant.receipt.amount<=range.high,'WRONG_GRANT');
  req(companion&&companion.revision===grant.revision&&same(companion.receipt,grant.receipt),'ATOMIC');
  req(!previous.receipt&&grant.coins===previous.coins+grant.receipt.amount&&
    grant.served===previous.served&&grant.earned===previous.earned&&grant.paid===previous.paid&&grant.due===previous.due&&
    Math.abs(grant.accrued-previous.accrued)<=.00001&&grant.open===previous.open&&
    grant.layout===previous.layout&&same(grant.duties,previous.duties),'LEDGER');
}
function observeVisibility() {
  // Observe trusted delivery before and after GDScript's existing capture listener.
  // No visibility fields, page events, timing functions or game objects are changed.
  const events=[];let armed=false;
  function before(kind,event) {
    if(events.length<64)events.push({kind,trusted:event.isTrusted,before:performance.now(),wall:Date.now(),after:null});
  }
  const after=(kind)=>{
    const row=events.at(-1);
    if(row?.kind===kind&&row.after===null)row.after=performance.now();
  };
  document.addEventListener('visibilitychange',e=>before(document.visibilityState,e),true);
  window.addEventListener('pagehide',e=>before('pagehide',e),true);
  window.__backgroundWitnessObserve={
    get:()=>events.map(row=>({...row})),
    attachLate(){
      if(armed)return;
      armed=true;
      document.addEventListener('visibilitychange',()=>after(document.visibilityState),true);
      window.addEventListener('pagehide',()=>after('pagehide'),true);
    }
  };
}
async function readonlyAuthority() {
  const db=await new Promise((ok,bad)=>{
    const r=indexedDB.open('little-leaf.authoritative.v1');
    r.onupgradeneeded=()=>r.transaction.abort();r.onerror=()=>bad(r.error);r.onsuccess=()=>ok(r.result);
  });
  try {
    const all=await new Promise((ok,bad)=>{
      const tx=db.transaction('profiles','readonly');
      const store=tx.objectStore('profiles');
      const active=store.get('active'),identity=store.get('identity');
      let side=null;
      active.onsuccess=()=>{
        if(active.result?.profileId)side=store.get('background-earnings.v1/'+active.result.profileId);
      };
      tx.onabort=tx.onerror=()=>bad(tx.error);
      tx.oncomplete=()=>ok({active:active.result,identity:identity.result,side:side?.result??null});
    });
    await window.LittleLeafAuthorityCodec.verifyRecord(all.active);
    if(all.active.previous)await window.LittleLeafAuthorityCodec.verifyRecord(all.active.previous);
    return all;
  } finally { db.close(); }
}
function authRow(a) {
  const r=a.active;
  req(r&&a.identity?.profileId===r.profileId&&a.identity.createdAt===r.createdAt&&
    r.origin?.source==='fresh'&&!Object.keys(r.campaigns??{}).length&&nat(r.revision)&&r.revision>0&&
    typeof r.payload==='string'&&SHA.test(r.digest),'AUTHORITY');
  req(!a.side||(a.side.profileId===r.profileId&&a.side.format===FEAT&&nat(a.side.revision)&&a.side.revision<=r.revision),'AUTHORITY');
  return {...ledger(r.payload,r.revision),profile:r.profileId,digest:r.digest,previous:r.previous,side:a.side};
}
function flags(log) {
  const events=(log??[]).filter(x=>['controller','vault'].includes(x.layer)&&['read_accepted','save_requested','save_validated','save_queued','save_submitted','save_confirmed','save_accepted','save_skipped','save_failure'].includes(x.event));
  return events;
}
function acceptedOrder(events,revision) {
  if(events.some(x=>x.event==='save_failure'))return false;
  let order=-1;
  for(const [layer,event] of [['vault','save_requested'],['vault','save_submitted'],['vault','save_confirmed'],['controller','save_accepted']]){
    const row=events.find(x=>x.layer===layer&&x.event===event&&x.sequence>order&&
      x.revision===(event==='save_requested'?revision-1:revision));
    if(!row)return false;
    order=row.sequence;
  }
  return true;
}
function limits(start=performance.now(),scope=MAX_RUNTIME_MS) {
  return {elapsed:()=>performance.now()-start,end:(ms)=>Math.min(performance.now()+ms,start+scope),left(end=start+scope){
    const standard=Math.floor(Math.min(end,start+scope)-performance.now());
    req(standard>0,'FLOW_TIMEOUT');return standard;
  }};
}
function timed(p,ms,code='TIMEOUT') {
  let timer;
  return Promise.race([p,new Promise((_,reject)=>{timer=setTimeout(()=>reject(Object.assign(Error(code),{code})),ms);})]).finally(()=>clearTimeout(timer));
}
async function until(b,ms,fn,condition,code) {
  const end=b.end(ms);
  while(performance.now()<end) {
    const remaining=Math.min(4500,b.left(end));
    const x=await timed(fn(),remaining);
    if(condition(x))return x;
    await sleep(140);
  }
  req(false,code);
}
function tesseract(image,dir,known) {
  const f=path.join(dir,'ocr.png');fs.writeFileSync(f,image,{mode:0o600});
  try {
    return [['7'],['11','-c','thresholding_method=2']].some(m=>{
      const r=cp.spawnSync('/usr/bin/tesseract',[f,'stdout','-l','eng','--psm',...m],
        {encoding:'utf8',timeout:3300,env:{...process.env,OMP_THREAD_LIMIT:'1'},stdio:['ignore','pipe','ignore']});
      return r.status===0&&known(r.stdout.trim().toLowerCase().replace(/[\r\n]+/g,' ').replace(/\s+/g,' '));
    });
  } finally { fs.rmSync(f,{force:true}); }
}
// Keep the stock Playwright Chrome graphics/shared-memory defaults. Remove only
// flags that would prevent this witness from observing the real hidden-tab policy.
const REAL_BACKGROUND_ARGS=Object.freeze(['--disable-background-timer-throttling',
  '--disable-backgrounding-occluded-windows','--disable-renderer-backgrounding']);
function observeReadyBits() {
  const overlay=document.getElementById('status'), canvas=document.getElementById('canvas');
  const vault=window.__littleLeafVault;
  const size=[canvas?.width,canvas?.height].map(n=>Number.isInteger(n)&&n>=0&&n<=16384?n:null);
  const notice=(overlay?.dataset.mode==='notice');
  const text=notice?(document.getElementById('status-error')?.textContent??''):'';
  return {dom:document.readyState!=='loading',frame:!overlay,notice,
    webgl_notice:/\bwebgl\s*2\b/i.test(text),
    vault_ack:!!vault?.bootJson,guest:vault?.storageKind==='indexeddb-guest-v1',
    standalone:!window.LittleLeafCloudSettings&&!window.LittleLeafPlatform,
    lifecycle:!!window.__littleLeafLifecycleV1?.current,
    canvas:size,visible:document.visibilityState==='visible',focused:document.hasFocus()};
}
function readySummary(bits) {
  if(!bits)return {observed:false};
  const keys=['dom','frame','notice','webgl_notice','vault_ack','guest','standalone','lifecycle','visible','focused'];
  const flags=Object.fromEntries(keys.map(k=>[k,bits[k]===true]));
  const size=[0,1].map(i=>nat(bits.canvas?.[i],16384)?bits.canvas[i]:null);
  const required=['dom','frame','vault_ack','guest','standalone','lifecycle'];
  const missing=required.filter(k=>!flags[k]);
  if(size[0]!==VP.width||size[1]!==VP.height)missing.push('canvas');
  return {observed:true,flags,canvas:size,missing};
}
function qualifiedBoot(summary,errors) {
  return errors===0&&summary?.observed===true&&summary.flags.visible===true&&summary.missing.length===0;
}
function sameDocumentEpoch(original,current) {
  return Number.isFinite(original)&&original>0&&original===current;
}
function startupRequestTag(raw,method,origin,allow) {
  let u;
  try {u=new URL(raw);} catch {return {path:'other',method:'other',query:false};}
  const path=u.origin===origin?(allow.has(u.pathname)?u.pathname:'other'):'external';
  return {path,method:['GET','HEAD'].includes(method)?method:'other',query:!!u.search};
}
function recordStartupRequests(page,origin,allow) {
  const rows=[], seen=new WeakMap();let omitted=0;
  const listeners={
    request(req){
      if(rows.length>=16){omitted++;return;}
      const row=startupRequestTag(req.url(),req.method(),origin,allow);
      seen.set(req,row);rows.push(row);
    },
    response(res){const row=seen.get(res.request());if(row&&nat(res.status(),599)&&res.status()>=100)row.status=res.status();},
    requestfinished(req){const row=seen.get(req);if(row)row.finished=true;},
    requestfailed(req){const row=seen.get(req);if(row)row.failed=true;},
  };
  for(const [name,fn] of Object.entries(listeners))page.on(name,fn);
  return {finish(){for(const [name,fn] of Object.entries(listeners))page.off(name,fn);
    return {requests:rows,omitted:Math.min(omitted,10000)};}};
}
async function play(pkg,writer,work) {
  const b=limits(), root=work, cfg={errors:0}, mime={'.html':'text/html;charset=utf-8','.js':'text/javascript','.wasm':'application/wasm','.png':'image/png','.txt':'text/plain'};
  let browser,server,ctx;
  const data=pkg.data;
  const STOP=new Set(['/index.html','/blank','/favicon.ico',...Object.keys(data).map(n=>'/'+n)]);
  const timer=setTimeout(()=>{writer.abort({code:'FLOW_TIMEOUT'});process.exit(1);},MAX_RUNTIME_MS+7500);
  try {
    writer.stage('browser-launch');
    const driver=process.env.PLAYWRIGHT_MODULE;
    req(driver&&require(path.join(driver,'package.json')).version===DRIVER,'DRIVER');
    const {chromium}=require(driver);
    browser=await chromium.launch({headless:false,chromiumSandbox:true,channel:'chrome',timeout:15000,
      ignoreDefaultArgs:[...REAL_BACKGROUND_ARGS]});
    req(browser.version()===CHROME,'CHROME');
    writer.facts.browser={version:CHROME,driver:DRIVER,headed:true,sandboxed:true};
    writer.stage('loopback');
    server=http.createServer((q,res)=>{
      let target;
      try {target=new URL(q.url,'http://localhost').pathname;}
      catch {res.writeHead(400).end();return;}
      if(!['GET','HEAD'].includes(q.method)||!STOP.has(target)){res.writeHead(404).end();return;}
      if(target==='/blank'){res.writeHead(200,{'Content-Type':mime['.html']}).end('<!doctype html><title>Witness cover</title>');return;}
      if(target==='/favicon.ico'){res.writeHead(204).end();return;}
      const n=target.slice(1);
      res.writeHead(200,{'Content-Type':mime[path.extname(n)]||'application/octet-stream','Content-Length':data[n].length}).end(q.method==='GET'?data[n]:undefined);
    });
    await timed(new Promise((ok,fail)=>server.once('error',fail).listen(0,'127.0.0.1',ok)),3500,'LOOPBACK');
    const origin='http://127.0.0.1:'+server.address().port;
    ctx=await browser.newContext({viewport:VP,deviceScaleFactor:1,acceptDownloads:false});
    await ctx.route('**/*',route=>{
      const request=route.request(), u=new URL(request.url());
      if(u.origin===origin&&['GET','HEAD'].includes(request.method())&&STOP.has(u.pathname))return route.continue();
      cfg.errors++;return route.abort();
    });
    // The stock Play check boots in the same foreground page as its clean-origin check.
    // Do not create a second visible tab until the closed-shop negative control starts.
    let cover=null;
    const page=await ctx.newPage();
    await page.bringToFront();
    await page.goto(origin+'/blank',{timeout:5000});
    const blank=await page.evaluate(async()=>({db:(await indexedDB.databases()).length,local:localStorage.length,session:sessionStorage.length,secure:isSecureContext,locks:!!navigator.locks,visible:document.visibilityState==='visible'}));
    req(blank.db===0&&blank.local===0&&blank.session===0&&blank.secure&&blank.locks&&blank.visible,'PROFILE');
    const monitor=p=>{
      p.on('pageerror',()=>cfg.errors++);p.on('crash',()=>cfg.errors++);
      p.on('response',res=>{if(res.status()>=400)cfg.errors++;});
      p.on('console',message=>{if(/SCRIPT ERROR|^ERROR:/.test(message.text()))cfg.errors++;});
    };
    monitor(page);
    await page.addInitScript(observeVisibility);
    const started=async (p,arm)=>{
      const startup=recordStartupRequests(p,origin,STOP);
      let bits;
      try{
        const resp=await p.goto(origin+'/index.html',{waitUntil:'commit',timeout:15000});
        req(resp?.ok(),'TRANSPORT');
        if(arm==='initial')writer.stage('engine-ready');
        await p.waitForFunction(()=>document.readyState!=='loading'&&!document.getElementById('status')&&
          !!window.__littleLeafLifecycleV1?.current&&!!window.__littleLeafVault?.bootJson&&
          window.__littleLeafVault.storageKind==='indexeddb-guest-v1'&&!window.LittleLeafCloudSettings&&!window.LittleLeafPlatform&&
          document.visibilityState==='visible'&&document.getElementById('canvas')?.width===1360&&
          document.getElementById('canvas')?.height===880,null,{polling:100,timeout:60000});
      }finally{
        // Additional two seconds may describe a failed readiness gate; never extend it.
        try{bits=await timed(p.evaluate(observeReadyBits),1800);}catch{}
        const evidence={...startup.finish(),readiness:readySummary(bits)};
        writer.facts[arm==='initial'?'startup_initial':'startup_cold']=evidence;
      }
      req(qualifiedBoot(readySummary(bits),cfg.errors),'BOOT_CONTRACT');
    };
    writer.stage('transport');
    await started(page,'initial');
    const originalDocument=await timed(page.evaluate(()=>performance.timeOrigin),2000);
    async function assertOriginalDocument() {
      const timeOrigin=await timed(page.evaluate(()=>performance.timeOrigin),2000);
      req(sameDocumentEpoch(originalDocument,timeOrigin),'LIFECYCLE');
    }
    await assertOriginalDocument();
    await page.evaluate(()=>window.__backgroundWitnessObserve.attachLate());
    writer.stage('fresh-authority');
    req(cfg.errors===0,'PAGE_ERROR');
    let initial;
    const row=async(p=page)=>{req(cfg.errors===0,'PAGE_ERROR');return authRow(await timed(p.evaluate(readonlyAuthority),4500));};
    const log=async(p)=>flags(await timed(p.evaluate(()=>window.LittleLeafSaveLog.snapshot()),3500));
    const observed=async(p=page)=>timed(p.evaluate(()=>window.__backgroundWitnessObserve.get()),3500);
    const boot=await page.evaluate(()=>JSON.parse(window.__littleLeafVault.bootJson));
    req(boot.ok&&boot.source==='fresh'&&boot.revision===0&&boot.payload===null,'FRESH');
    initial=await until(b,18000,async()=>{
      const r=await timed(page.evaluate(readonlyAuthority),4500);
      return r.active.revision===0?null:authRow(r);
    },s=>!!s,'AUTHORITY');
    req(initial.profile===boot.profileId&&initial.tutorial==='active'&&!initial.open&&!initial.side&&!initial.receipt&&
      initial.coins===1200&&initial.earned===0&&initial.served===0&&totals(initial)===0,'FRESH');
    assertEconomy(initial,initial);writer.facts.first=compactLedger(initial);
    async function focus(target,kind,from) {
      await target.bringToFront();
      const event=await until(b,7000,()=>observed(),events=>events.slice(from).some(x=>x.kind===kind&&x.after!==null), 'LIFECYCLE');
      const list=event.slice(from);
      const row=list.find(x=>x.kind===kind&&x.after!==null);
      req(row.trusted&&list.filter(x=>x.kind===kind).length===1&&!list.some(x=>x.kind==='pagehide'),'LIFECYCLE');
      writer.event(kind,Math.round(row.before));return row;
    }
    async function enterHidden(previous) {
      const n=(await observed()).length;
      const mark=(await log(page)).at(-1)?.sequence??-1;
      if(!cover){
        cover=await ctx.newPage();
        await cover.goto(origin+'/blank',{waitUntil:'commit',timeout:5000});
      }
      const h=await focus(cover,'hidden',n);
      const ordinary=await until(b,17000,()=>row(),s=>s.revision>previous.revision,'ORDER');
      req(ordinary.profile===initial.profile&&same(ordinary.receipt,previous.receipt)&&
        !((await observed()).slice(n).some(x=>x.kind==='visible'||x.kind==='pagehide')),'LIFECYCLE');
      assertEconomy(ordinary,initial);
      return {h,n,ordinary,mark,previous};
    }
    async function restored(before,ms) {
      // Await real hidden time, not merely time spent submitting the ordinary write.
      const now=await timed(page.evaluate(()=>performance.now()),3500);
      const left=ms-(now-before.h.after);
      if(left>0)await sleep(left);
      // A periodic save may have already been in-flight when the trusted hide arrived.
      // Bind the newest finished explicit save while still hidden, never guess its revision.
      before.ordinary=await until(b,5000,async()=>{
        const state=await row(), broad=(await log(page)).filter(e=>e.layer==='controller'&&e.sequence>before.mark);
        const last=broad.at(-1);
        return broad.some(e=>e.event==='save_requested')&&last?.event==='save_accepted'&&
          last.revision===state.revision&&state.revision>before.previous.revision&&
          state.profile===initial.profile&&same(state.receipt,before.previous.receipt)?state:null;
      },x=>!!x,'ORDER');
      const v=await focus(page,'visible',(await observed()).length);
      const times=timingBound(before.h,v);
      req(times[0]>=ms/1000-.10,'CLOCK');
      return times;
    }
    writer.stage('closed-control');
    const closed=await enterHidden(initial);await restored(closed,HIDDEN_CONTROL_MS);
    await sleep(1000);
    const noClosed=await row();
    req(!noClosed.receipt&&!noClosed.side&&!noClosed.open&&noClosed.coins===initial.coins&&noClosed.earned===0,'WRONG_GRANT');
    await assertOriginalDocument();
    writer.stage('open-input');
    const openShot=await page.screenshot({clip:OPEN_CROP,timeout:4000});
    req(tesseract(openShot,root,t=>/\bskip\b.*\bopen\b/.test(t)),'SKIP_LABEL');
    const approach=performance.now();
    await page.mouse.click(...OPEN);
    // Observe the actual lease and the posted Open state concurrently. Reading the game's
    // scope accessor would acquire one; the browser's read-only held list doesn't.
    const guestLease=()=>page.evaluate(async profile=>(await navigator.locks.query()).held.some(l=>l.name==='little-leaf.background.v1/'+profile),initial.profile);
    const [opened,observedAt]=await Promise.all([
      until(b,12000,()=>row(),s=>s.open&&s.tutorial==='skipped','WRONG_UI'),
      until(b,4000,guestLease,x=>x===true,'LEASE').then(()=>performance.now()),
    ]);
    req(opened.served===0&&!opened.side,'WRONG_UI');
    const excluded=(observedAt-approach)/1000+1.10;
    // The first ordinary confirmation may occur after the lease; use elapsed gameplay
    // from read-only payroll snapshots rather than claiming that its metadata is exact.
    const lockDiagnostic=await guestLease();
    req(lockDiagnostic&&excluded<=3,'LEASE');
    writer.facts.early_observation_uncertainty_ms=Math.ceil(excluded*1000);
    writer.stage('insufficient-control');
    const early=await enterHidden(opened);
    await restored(early,HIDDEN_CONTROL_MS);
    req(totals(early.ordinary)*60/50<45&&early.ordinary.served===0,'EARLY_WINDOW');
    await sleep(1100);
    const afterEarly=await row();req(!afterEarly.receipt&&!afterEarly.side,'WRONG_GRANT');
    writer.stage('foreground-service');
    const profitable=await until(b,200000,()=>row(),s=>
      s.open&&s.served>0&&s.earned>totals(s)&&totals(s)*60/50>=62+excluded&&!s.receipt,'FLOW_TIMEOUT');
    assertEconomy(profitable,initial);
    req((performance.now()-approach)/1000<280,'EARLY_WINDOW');
    writer.facts.visible_checkout=compactLedger(profitable);
    await assertOriginalDocument();
    writer.stage('hide-positive');
    const hidden=await enterHidden(profitable);
    req(!hidden.ordinary.receipt&&hidden.ordinary.earned>0&&hidden.ordinary.open,'WRONG_GRANT');
    const times=await restored(hidden,HIDDEN_AWARD_MS);
    writer.stage('settle');
    const grant=await until(b,14000,()=>row(),s=>s.receipt!==null,'WRONG_GRANT');
    const range=awardBound({elapsed:times,eligible:totals(hidden.ordinary)*60/50,excluded,
      receipts:hidden.ordinary.earned,incurred:totals(hidden.ordinary)});
    req(grant.profile===initial.profile&&grant.previous?.revision===hidden.ordinary.revision&&
      grant.previous?.digest===hidden.ordinary.digest,'ATOMIC');
    checkSettlement(hidden.ordinary,grant,grant.side,lockDiagnostic,range);
    assertEconomy(grant,initial);
    const ordered=await until(b,5000,()=>log(page),events=>acceptedOrder(events,grant.revision),'ORDER');
    req(ordered.length>=3,'ORDER');
    await assertOriginalDocument();
    writer.facts.same_document_through_grant=true;
    writer.facts.hidden_base=compactLedger(hidden.ordinary);
    writer.facts.grant=compactLedger(grant);
    writer.facts.rate_interval={hidden_ms:times.map(x=>Math.round(x*1000)),coins:[range.low,range.high]};
    writer.stage('wallet-visual');
    const proof=await until(b,9000,async()=>{
      const png=await page.screenshot({clip:WALLET_CROP,timeout:2200});
      return tesseract(png,root,t=>/\bwhile\s+away\b/.test(t)&&new RegExp('\\b'+grant.receipt.amount+'\\b').test(t))?hash(png):null;
    },x=>!!x,'NO_WALLET_VISUAL');
    writer.facts.rendered_badge={crop:WALLET_CROP,sha256:proof,amount:grant.receipt.amount};
    writer.stage('same-tab');
    const shown=(await observed()).length;
    for(let i=0;i<3;i++)await page.bringToFront();
    await sleep(1000);
    const noRepeat=await row();
    req((await observed()).length===shown&&same(noRepeat.receipt,grant.receipt)&&noRepeat.side?.revision===grant.revision,'DUPLICATE');
    writer.stage('pausing');
    await page.mouse.move(1315,810);
    const snapIcon=()=>page.screenshot({clip:PAUSE_ICON,timeout:2800});
    await sleep(320);
    const iconBefore=hash(await snapIcon());
    await page.mouse.click(...PAUSE);await page.mouse.move(1315,810);await sleep(370);
    const iconPaused=hash(await snapIcon());
    req(iconPaused!==iconBefore,'PAUSE_NOT_OBSERVED');
    writer.stage('pause-control');
    const paused=await enterHidden(await row());
    await restored(paused,HIDDEN_AWARD_MS);await sleep(1050);
    const afterPause=await row();
    req(same(afterPause.receipt,grant.receipt)&&same(afterPause.side,grant.side)&&
      afterPause.coins===paused.ordinary.coins&&afterPause.earned===paused.ordinary.earned&&
      totals(afterPause)===totals(paused.ordinary),'WRONG_GRANT');
    await page.mouse.click(...PAUSE);await page.mouse.move(1315,810);await sleep(370);
    req(hash(await snapIcon())===iconBefore,'PAUSE_NOT_OBSERVED');
    const resume=await until(b,11000,()=>row(),s=>totals(s)>totals(afterPause),'PAUSE_NOT_OBSERVED');
    await assertOriginalDocument();
    writer.stage('cold-source');
    const closedFrom=await enterHidden(resume);
    await sleep(8000);
    await page.close({runBeforeUnload:false});
    writer.stage('cold-reopen');
    const cold=await ctx.newPage();monitor(cold);
    await cold.bringToFront();
    await started(cold,'cold');
    const reopened=await row(cold);
    assertEconomy(reopened,initial);
    req(reopened.profile===initial.profile&&same(reopened.receipt,grant.receipt)&&same(reopened.side,grant.side)&&
      reopened.revision>=closedFrom.ordinary.revision&&cfg.errors===0,'RECOVERY');
    writer.facts.cold=compactLedger(reopened);
  } finally {
    clearTimeout(timer);
    if(ctx)await timed(ctx.close(),3500).catch(()=>{});
    if(browser)await timed(browser.close(),4500).catch(()=>{});
    if(server)await timed(new Promise(resolve=>server.close(resolve)),3500).catch(()=>{});
  }
}
function runArguments(args) {
  req(args.length===6&&args[0]==='--mode'&&['preflight','play'].includes(args[1])&&args[2]==='--web'&&
    args[4]==='--evidence','BAD_ARGS');
  const tmp=fs.realpathSync(process.env.RUNNER_TEMP);
  const web=fs.realpathSync(args[3]);const dir=fs.realpathSync(args[5]);
  req(web===path.join(tmp,'bg-proof-export')&&dir===path.join(tmp,'bg-proof-evidence'),'BAD_ARGS');
  return {mode:args[1],tmp,web,dir};
}
async function main() {
  const {mode,tmp,web,dir}=runArguments(process.argv.slice(2));
  const writer=reportWriter(dir);
  let privateDir;
  try {
    writer.stage('scope');
    const b=verifyScope(process.env);
    writer.stage('artifact');
    const pkg=exportCheck(web,b,process.env);writer.facts.binding=pkg.cookie;
    if(mode==='preflight') {
      fs.writeFileSync(path.join(dir,'build-receipt.json'),json(pkg.cookie)+'\n',{mode:0o600});
      writer.preflightPass();return;
    }
    req(same(JSON.parse(fs.readFileSync(path.join(dir,'build-receipt.json'))),pkg.cookie),'BUILD_BINDING');
    privateDir=fs.mkdtempSync(path.join(tmp,'bg-proof-private-'));
    await play(pkg,writer,privateDir);writer.pass();
  } catch(e) {writer.abort(e);}
  finally {if(privateDir)fs.rmSync(privateDir,{recursive:true,force:true});}
}
module.exports={awardBound,ledger,assertEconomy,timingBound,checkSettlement,inventory,validateManifest,
  gateEnv,acceptedOrder,compactLedger,observeVisibility,readonlyAuthority,reportWriter,STAGES,CODES,FEAT,
  readySummary,qualifiedBoot,sameDocumentEpoch,startupRequestTag,recordStartupRequests,REAL_BACKGROUND_ARGS};
if(require.main===module)main().catch(()=>{console.error('BACKGROUND_WEB_FAILED arguments BAD_ARGS');process.exitCode=1;});
