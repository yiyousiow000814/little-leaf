'use strict';
// Pure contract fixtures. No browser, storage, game launch or player profile.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const os=require('node:os');
const path=require('node:path');
const H=require('./background_earnings_browser');
let count=0;
function yes(a,label){assert(a,label);count++;}
function no(fn,code){assert.throws(fn,{code});count++;}
const id='d'.repeat(32), sha='c'.repeat(64), base='a'.repeat(40), head='b'.repeat(40);
const $=o=>JSON.stringify({schema:'little_leaf_reconstructed_cafe',version:15,coins:1200,served:0,total_earned:0,
  total_wages_paid:0,wages_due:0,payroll_accrued:0,operating_open:false,items:[],dining_sets:[],owned_parcels:[1],
  built_walls:[],duty_counts:{chef:1,waiter:1,cleaner:1,cashier:1},tutorial:{status:'active'},...o});
const initial=H.ledger($({}),1);
H.assertEconomy(initial,initial);count++;
const paid=H.ledger($({coins:1300,total_earned:200,served:1,total_wages_paid:100,operating_open:true,tutorial:{status:'skipped'}}),7);
H.assertEconomy(paid,initial);count++;
const older=H.ledger($({}),2);
yes(!older.receipt&&older.wage===50,'original format/optional marker compatible');
no(()=>H.ledger($({coins:'1200'}),1),'LEDGER');
no(()=>H.ledger($({background_earnings:{format:H.FEAT,id:id.toUpperCase(),amount:14}}),1),'LEDGER');
no(()=>H.assertEconomy({...paid,earned:201},initial),'LEDGER');
no(()=>H.assertEconomy({...paid,coins:1400},initial),'LEDGER');
no(()=>H.assertEconomy({...paid,duties:[1,2,1,1]},initial),'LEDGER');
no(()=>H.assertEconomy({...paid,layout:sha},initial),'LEDGER');
const exact=H.awardBound({elapsed:[45,45],eligible:120,excluded:0,receipts:200,incurred:100});
yes(exact.low===28&&exact.high===28,'actual previous native positive fixture has the same independent floor');
const band=H.awardBound({elapsed:[16.48,16.52],eligible:124,excluded:1.5,receipts:200,incurred:50*124/60});
yes(band.low<=9&&band.high>=9&&band.high-band.low<=2,'small independently bounded loss before lease');
no(()=>H.awardBound({elapsed:[45,45],eligible:59,excluded:0,receipts:200,incurred:40}),'LEDGER');
no(()=>H.awardBound({elapsed:[45,45],eligible:302,excluded:0,receipts:200,incurred:40}),'LEDGER');
no(()=>H.awardBound({elapsed:[45,45],eligible:120,excluded:0,receipts:0,incurred:40}),'LEDGER');
no(()=>H.awardBound({elapsed:[45,45],eligible:240,excluded:0,receipts:200,incurred:200}),'LEDGER');
no(()=>H.awardBound({elapsed:[45,45],eligible:120,excluded:8,receipts:200,incurred:100}),'LEDGER');
no(()=>H.awardBound({elapsed:[45,46.2],eligible:120,excluded:0,receipts:200,incurred:100}),'LEDGER');
no(()=>H.awardBound({elapsed:[45,45.9],eligible:62,excluded:2,receipts:1000,incurred:51}),'CLOCK');
const h={kind:'hidden',trusted:true,before:12000,after:12003,wall:900000};
const v={kind:'visible',trusted:true,before:57000,after:57002,wall:945000};
const interval=H.timingBound(h,v);
yes(interval[0]<45&&interval[1]>45,'genuine timestamp bracket');
no(()=>H.timingBound({...h,trusted:false},v),'LIFECYCLE');
no(()=>H.timingBound({...h,kind:'pagehide'},v),'LIFECYCLE');
no(()=>H.timingBound(h,{...v,wall:1050000}),'CLOCK');
no(()=>H.timingBound(h,{...v,before:11990,after:11991}),'CLOCK');
const rr={id,format:H.FEAT,amount:28};
const grant={...paid,revision:8,coins:1328,receipt:rr};
H.checkSettlement(paid,grant,{revision:8,receipt:rr},true,exact);count++;
H.assertEconomy(grant,initial);count++;
no(()=>H.checkSettlement(paid,{...grant,revision:9},{revision:9,receipt:rr},true,exact),'WRONG_GRANT');
no(()=>H.checkSettlement(paid,grant,{revision:7,receipt:rr},true,exact),'ATOMIC');
no(()=>H.checkSettlement(paid,grant,{revision:8,receipt:rr},false,exact),'WRONG_GRANT');
no(()=>H.checkSettlement(paid,{...grant,due:1},{revision:8,receipt:rr},true,exact),'LEDGER');
no(()=>H.checkSettlement(paid,{...grant,accrued:.02},{revision:8,receipt:rr},true,exact),'LEDGER');
no(()=>H.checkSettlement({...paid,receipt:rr},grant,{revision:8,receipt:rr},true,exact),'LEDGER');
const f=(sequence,layer,event,revision)=>({sequence,layer,event,revision});
const events=[f(8,'controller','save_accepted',7),f(9,'vault','save_requested',7),f(10,'vault','save_submitted',8),
  f(11,'vault','save_confirmed',8),f(12,'controller','save_accepted',8)];
yes(H.acceptedOrder(events,8),'actual bridge path: no fake controller save_submitted expected for background');
yes(!H.acceptedOrder(events.slice(0,-1),8),'durable write alone is not accepted UI');
yes(!H.acceptedOrder(events.map(x=>x.sequence===10?{...x,revision:7}:x),8),'wrong submitted revision');
yes(!H.acceptedOrder(events.concat(f(13,'vault','save_failure',8)),8),'never hide a storage error behind the grant');
yes(!H.acceptedOrder(events.map(x=>x.sequence===11?{...x,sequence:13}:x),8),'reordered ack rejected');
assert.doesNotMatch(JSON.stringify(H.compactLedger(grant)),new RegExp(id));count++;
const env={GITHUB_EVENT_NAME:'pull_request',GITHUB_REPOSITORY:'yiyousiow000814/little-leaf',GITHUB_RUN_ATTEMPT:'1',GITHUB_RUN_ID:'10',WEB_ARTIFACT_ID:'14',GITHUB_SHA:head,PROOF_HEAD:base,PROOF_BEFORE:'e5d1319794971a962c1537c871b43de5f1b9103d'};
H.gateEnv(env);count++;
for(const [k,other] of Object.entries({GITHUB_RUN_ATTEMPT:'2',GITHUB_EVENT_NAME:'push',GITHUB_REPOSITORY:'outsider/little-leaf',WEB_ARTIFACT_ID:'../4',PROOF_BEFORE:'main'}))no(()=>H.gateEnv({...env,[k]:other}),'SCOPE');
no(()=>H.gateEnv({...env,PROOF_BEFORE:'bf277da2ba252a1f71e4debfe1af58dee36869e1'}),'SCOPE');
no(()=>H.gateEnv({...env,PROOF_BEFORE:'9d8f00c68ef7006c8a15a265427f9b3fa414fa27'}),'SCOPE');
no(()=>H.gateEnv({...env,PROOF_BEFORE:'1a39d85290133402e4dffee06fb4aa86f6f30267'}),'SCOPE');
const tpl='1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9';
const exe='f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3';
const bind={source_commit:head,source_tree:base};
const m={schema_version:1,source_commit:head,source_tree:base,workflow_run:'10',workflow_attempt:'1',tag:'',
  version:'0.1.11-pre.'+head.slice(0,8),godot:'4.6.3.stable.official.7d41c59c4',toolchain_verification:'checksum-pinned-official-archives',
  packed_smoke:'passed',browser_runtime:'not_covered_by_headless_ci',test_processes:164,engine_checks:1245,test_report_sha256:sha,
  web_template_sha256:tpl,toolchain_receipt:{templates:{member_sha256:tpl,member:'templates/web_nothreads_release.zip',
  archive_sha256:'3fbe2c0e2dec9d537ab9ec97bcf8da91dcf23357fc51f67092dd068d839290a8'},godot:{member_sha256:exe,
  archive_sha256:'d0bc2113065e481c9c2c2b2c37daa4e8be3fe9e27f0ab9ab0b6096e9a37907f3'}},
  projected_metadata_sha256:{'data/release_notes.json':sha,'project.godot':sha}};
H.validateManifest(m,bind,env);count++;
for(const [k,bad] of Object.entries({source_commit:base,workflow_run:'11',workflow_attempt:'2',source_tree:head,
  engine_checks:0,test_processes:163,test_report_sha256:'fake',tag:'v0.1.11',web_template_sha256:sha}))no(()=>H.validateManifest({...m,[k]:bad},bind,env),'BUILD_BINDING');
yes(H.inventory(['game/project.godot','platform/web/index.js','tests/fake.gd','docs/foo','platform/firebase/private.txt'])['web/index.js']==='platform/web/index.js','production paths are mapped, never non-package owner data');
no(()=>H.inventory(['game/web/same.js','platform/web/same.js']),'INVENTORY');
const scratch=fs.mkdtempSync(path.join(os.tmpdir(),'ll-bg-witness-test-'));
try {
  const w=H.reportWriter(scratch);
  const old=console.error;console.error=()=>{};
  try{w.stage('scope');w.stage('artifact');w.abort({message:'credential=never write this',code:'NOT_ALLOWLISTED'});}
  finally{console.error=old;process.exitCode=0;}
  const out=fs.readFileSync(path.join(scratch,'browser-receipt.json'),'utf8');
  const parsed=JSON.parse(out);
  yes(parsed.status==='failed'&&parsed.stage==='artifact'&&parsed.code==='UNEXPECTED'&&
    parsed.evaluated_candidate_browser===false&&!out.includes('credential'),'failure progress sanitized and never passed');
  const pre=H.reportWriter(scratch);pre.stage('scope');pre.stage('artifact');pre.preflightPass();
  const report=JSON.parse(fs.readFileSync(path.join(scratch,'browser-receipt.json'),'utf8'));
  yes(report.status==='preflight-passed'&&!report.evaluated_candidate_browser,'no browser claim from a package validation');
} finally{fs.rmSync(scratch,{recursive:true,force:true});}
// Pure startup failure diagnostics; no browser launch, URLs outside this fixture or saved profile.
const cleanBits={dom:true,frame:true,notice:false,webgl_notice:false,vault_ack:true,guest:true,
  standalone:true,lifecycle:true,canvas:[1360,880],visible:true,focused:true};
yes(H.readySummary(cleanBits).missing.length===0,'unchanged real readiness predicates accepted together');
for(const key of ['dom','frame','vault_ack','guest','standalone','lifecycle']) {
  const item=H.readySummary({...cleanBits,[key]:false});
  yes(item.missing.length===1&&item.missing[0]===key,'distinguishes each exact false startup predicate');
}
yes(H.readySummary({...cleanBits,canvas:[-2,20000]}).canvas.every(x=>x===null),'invalid canvas values reduced to null');
yes(H.readySummary({...cleanBits,canvas:[1,1]}).missing[0]==='canvas','wrong backing dimensions remain a readiness failure');
yes(H.readySummary({...cleanBits,notice:true,webgl_notice:true}).flags.webgl_notice,'safe WebGL notice bool without copied text');
yes(H.readySummary(undefined).observed===false,'unresponsive evaluation marked absent, not ready');
yes(!H.REAL_BACKGROUND_ARGS.some(x=>/swiftshader|dev-shm|gpu/i.test(x)),'stock graphics launch defaults retained');
yes(H.REAL_BACKGROUND_ARGS.length===3&&H.REAL_BACKGROUND_ARGS.every(x=>/background/.test(x)),'only original visibility-throttling overrides removed');
const {EventEmitter}=require('node:events');
const px='http://127.0.0.1:1234', allow=new Set(['/index.wasm']), p=new EventEmitter;
const req=(url,method='GET')=>({url:()=>url,method:()=>method});
const recorder=H.recordStartupRequests(p,px,allow);
const ok=req(px+'/index.wasm?token=SECRET','HEAD'), blocked=req('https://example.invalid/path/SECRET?secret=true','POST');
p.emit('request',ok); p.emit('request',blocked);
p.emit('response',{request:()=>ok,status:()=>200}); p.emit('requestfinished',ok); p.emit('requestfailed',blocked);
for(let i=0;i<16;i++)p.emit('request',req(px+'/SECRET/'+i));
const startup=recorder.finish();
yes(startup.requests.length===16&&startup.omitted===2&&!JSON.stringify(startup).includes('SECRET'),'bounded startup telemetry never contains URL material');
yes(startup.requests[0].path==='/index.wasm'&&startup.requests[0].query&&startup.requests[0].method==='HEAD'&&startup.requests[0].finished&&startup.requests[0].status===200,'first allowed path retains only method, query presence and outcome');
yes(startup.requests[1].path==='external'&&startup.requests[1].method==='other'&&startup.requests[1].failed,'external host removed, rejected request is still visible');
yes(p.listenerCount('request')===0,'read-only observers detached for gameplay');
yes(H.qualifiedBoot(H.readySummary(cleanBits),0),'actual boot predicate accepted without weakening financial checks');
yes(!H.qualifiedBoot(H.readySummary({...cleanBits,visible:false}),0),'hidden startup cannot proceed to any gameplay');
yes(!H.qualifiedBoot(H.readySummary({...cleanBits,lifecycle:false}),0),'unregistered game lifecycle cannot proceed');
yes(!H.qualifiedBoot(H.readySummary(cleanBits),1),'boot errors cannot proceed even if the screen appears');
yes(!H.qualifiedBoot(H.readySummary(undefined),0),'unobserved readiness cannot proceed');
yes(H.sameDocumentEpoch(1002.5,1002.5),'real surviving document identity is admissible');
yes(!H.sameDocumentEpoch(1002.5,1002.6)&&!H.sameDocumentEpoch(0,0)&&!H.sameDocumentEpoch('x','x'),'reload, missing or invented document epochs reject');
no(()=>H.gateEnv({...env,PROOF_BEFORE:'9f81f3b873f9752631f2c48bd9113d524a720e51'}),'SCOPE');
console.log('BACKGROUND_WEB_CONTRACT '+JSON.stringify({checks:count,status:'passed',browser_or_game_used:false}));
