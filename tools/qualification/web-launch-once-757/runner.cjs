'use strict';
// Inert private design. No CLI, no exported measure, no GitHub admission.
// A distinct reviewed marker and exact provenance must precede any activation.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const R=require('./receipt.cjs'),S=require('./server.cjs'),L=require('./launch-isolation.cjs'),N=require('./netlog-file.cjs');
const bounded=(promise,ms)=>{let timer;return Promise.race([Promise.resolve(promise),new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('bounded deadline')),ms);})]).finally(()=>clearTimeout(timer));};
async function measure({stage,chromium,executablePath}){

 // If reviewed in a future independent scope, the caller supplies only the
 // already-provisioned exact browser executable after validated admission.
 const s=S.create();let origin=null,capture=null,scratch=null,browser=null,context=null;
 let phase='server_start',launchDiagnostic=null,documentVerified=false,browserVersion=null;
 let contextClosed=false,browserClosed=false,serverClosed=false,scratchCleaned=false,netlogCleaned=false,pageErrors=0,blockedExternal=0;
 try{
  origin=await bounded(s.start(),2000);
  phase='scratch_allocate';capture=N.allocate(stage);scratch=L.allocate(stage,capture);
  phase='browser_launch';
  browser=await chromium.launch({executablePath,headless:false,chromiumSandbox:true,env:L.childEnv(scratch,process.env),args:['--disable-background-networking',...capture.args],timeout:15000});
  phase='browser_version';browserVersion=browser.version();if(browserVersion!=='154.0.8037.97')throw Error('version mismatch');
  phase='document';
  context=await bounded(browser.newContext({serviceWorkers:'block'}),3000);
  await bounded(context.route('**/*',async route=>{
   if(route.request().url()===origin+R.ROUTE&&route.request().method()==='GET')return route.continue();
   blockedExternal++;return route.abort();
  }),2000);
  const page=await bounded(context.newPage(),2000);page.on('pageerror',()=>pageErrors++);
  const response=await page.goto(origin+R.ROUTE,{waitUntil:'load',timeout:5000});
  const result=await bounded(page.evaluate(()=>({title:document.title,text:document.getElementById('proof')?.textContent,isolated:crossOriginIsolated,shared:typeof SharedArrayBuffer==='function'})),2000);
  documentVerified=response?.status()===200&&response.url()===origin+R.ROUTE&&result.title==='LL isolated launch canary'&&result.text==='isolated launch canary'&&result.isolated===true&&result.shared===true;
 }catch(error){launchDiagnostic=L.diagnose(error,phase);}
 if(context){try{await bounded(context.close(),4000);contextClosed=true;}catch(_){}}
 if(browser){try{await bounded(browser.close(),5000);browserClosed=true;}catch(_){}}
 if(origin){try{await bounded(s.close(),2000);serverClosed=true;}catch(_){}}
 // The outer owned process-group timeout is mandatory for launch/cleanup
 // failures. Unconfirmed closure is never enough to read the raw file.
 let log=null;if(browserClosed){scratchCleaned=L.remove(scratch,true);if(capture){const read=N.readAndRemove(capture,true);netlogCleaned=read.ok===true;if(read.ok)log=read.log;}}
 const final=R.final({browserOpened:browser!==null,browserVersion,contextClosed,browserClosed,scratchCleaned,netlogCleaned,documentVerified,pageErrors,blockedExternal,server:s.observations(),log,origin});
 // Only fixed categories, booleans, version if pinned, counts. Never log
 // raw exception, nonce, URL, server records, paths or contents.
 return {status:final.ok&&launchDiagnostic===null&&serverClosed?'launch_only_verified':'HOLD',
  phase,launchDiagnostic,browserOpened:browser!==null,browserIdentityMatched:browserVersion==='154.0.8037.97',
  contextClosed,browserClosed,serverClosed,scratchCleaned,netlogCleaned,documentVerified,pageErrors,blockedExternal,final,
  scope:'one local blank document, browser launch and independent response receipt only; no game, audio, worker execution or FPS'};
}

async function main(args){
 if(args.length!==3||args[0]!=='--run-launch-approved-hosted')throw Error('denied argv');
 const [_,stage,digest]=args,env=process.env;
 const expected=path.join(env.RUNNER_TEMP||'','ll-capability-once-'+env.GITHUB_RUN_ID);
 if(stage!==expected||!path.isAbsolute(stage)||fs.realpathSync(stage)!==stage||!/^([a-f0-9]{64})$/.test(digest)||env.GITHUB_ACTIONS!=='true'||env.RUNNER_ENVIRONMENT!=='github-hosted'||env.RUNNER_OS!=='Linux'||env.GITHUB_EVENT_NAME!=='pull_request'||env.GITHUB_RUN_ATTEMPT!=='1'||env.GITHUB_REPOSITORY!=='yiyousiow000814/little-leaf'||env.GITHUB_HEAD_REF!=='moon/web-launch-once-757-short-scratch'||env.PLAY_LOCKED_PROVISION!=='true')throw Error('denied context');
 const stat=fs.lstatSync(stage);if(!stat.isDirectory()||stat.uid!==process.getuid()||(stat.mode&0o777)!==0o700)throw Error('denied stage');
 const binding=fs.readFileSync(path.join(stage,'binding.json'));if(binding.length>16384||crypto.createHash('sha256').update(binding).digest('hex')!==digest)throw Error('binding mismatch');
 const {admission,chromeCanary}=JSON.parse(binding);if(admission.status!=='admitted_once_scope'||admission.mode!=='ordinary_play_launch_marker_only'||admission.run!==env.GITHUB_RUN_ID||admission.source!==env.GITHUB_SHA||admission.attempt!=='1'||chromeCanary.driver!=='1.63.0'||chromeCanary.browser!=='154.0.8037.97'||chromeCanary.headed!==true||chromeCanary.chromiumSandbox!==true||chromeCanary.domVerified!==true)throw Error('binding fields');
 const ticket=fs.openSync(path.join(stage,'consumed.json'),'wx',0o600);try{fs.writeFileSync(ticket,JSON.stringify({scope:'one launch-only hosted attempt',bundleSha:digest,run:admission.run})+'\n');}finally{fs.closeSync(ticket);}
 const modulePath=path.join(env.RUNNER_TEMP,'inbox-browser-tools/node_modules/playwright'),exe='/opt/google/chrome/chrome';
 if(env.PLAYWRIGHT_MODULE!==modulePath||fs.realpathSync(modulePath)!==modulePath||JSON.parse(fs.readFileSync(path.join(modulePath,'package.json'),'utf8')).version!=='1.63.0'||fs.realpathSync(exe)!==exe||!fs.lstatSync(exe).isFile())throw Error('runtime identity');
 fs.accessSync(exe,fs.constants.X_OK);const fd=fs.openSync(exe,'r');try{const b=Buffer.alloc(4);if(fs.readSync(fd,b,0,4,0)!==4||!b.equals(Buffer.from([127,69,76,70])))throw Error('not ELF');}finally{fs.closeSync(fd);}
 const {chromium}=require(modulePath);
 const result=await measure({stage,chromium,executablePath:exe});
 result.bundleSha=digest;console.log(JSON.stringify(result));if(result.status!=='launch_only_verified')process.exitCode=2;
}
if(require.main===module){main(process.argv.slice(2)).catch(()=>{console.error('HOLD: exact launch-only admission or runtime unavailable');process.exitCode=2;});}

