'use strict';
const cp=require('node:child_process'),spawn=cp.spawn;cp.spawn=(command,args,options)=>spawn(command,args,{...options,windowsHide:true});
const fs=require('node:fs'),path=require('node:path'),http=require('node:http'),assert=require('node:assert/strict');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const repo=path.resolve(__dirname,'../..'),out=path.resolve(process.env.BINDING_WEB_OUTPUT),web=path.join(out,'web');
const evidence=path.join(out,'browser-'+Date.now());fs.mkdirSync(evidence);
const scripts=['little_leaf_firebase.js','little_leaf_firebase_session.js','little_leaf_update.js','little_leaf_google_binding.js','little_leaf_google_binding_ui.js','little_leaf_local_google_entry.js'];
const setup=`
window.__littleLeafRelease={schema_version:1,source_commit:'a'.repeat(40),version:'0.1.11'};
const clone=x=>x==null?null:JSON.parse(JSON.stringify(x));
const read=k=>JSON.parse(localStorage.getItem('synthetic-binding:'+k)||'null'),write=(k,v)=>localStorage.setItem('synthetic-binding:'+k,JSON.stringify(v));
const auth={currentUser:read('signedIn')?{uid:'synthetic-google',isAnonymous:false}:null,async authStateReady(){}};
const doc=(_,players,uid,type)=>type==='saves'?'cloud':'session';
const getDocFromServer=async key=>{if(read('offline'))throw Error('offline');const v=read(key);return {exists:()=>!!v,data:()=>v};};
const runTransaction=async (_,action)=>{
 const changes=[];
 const value=await action({get:getDocFromServer,set:(k,v)=>changes.push([k,v]),update:(k,v)=>changes.push([k,{...read(k),...v}])});
 for(const [k,v] of changes){
   write(k,v);
   if(k==='cloud'){write('writes',(read('writes')||0)+1);if(read('interrupt')){write('interrupt',false);write('offline',true);throw Error('lost acknowledgement');}}
 }
 return value;
};
const serverTimestamp=()=>Date.now(),onSnapshot=()=>()=>{};
const initializeApp=()=>({}),getAuth=()=>auth,getFirestore=()=>({}),setPersistence=async()=>{},browserLocalPersistence={},GoogleAuthProvider=class{},getRedirectResult=async()=>null;
const signInWithPopup=async()=>{if(read('deny'))throw Error('Access denied');auth.currentUser={uid:'synthetic-google',isAnonymous:false};write('signedIn',true);return {user:auth.currentUser,providerId:'google.com'};},signInWithRedirect=signInWithPopup,getIdTokenResult=async()=>({claims:{firebase:{sign_in_provider:'google.com'}}}),signOut=async()=>{auth.currentUser=null;write('signedIn',false);},onAuthStateChanged=()=>()=>{};
const getFunctions=()=>({}),httpsCallable=()=>async()=>({data:null});
window.__bindingQA={read,write,async seedCloud(){const local=await LittleLeafLocalGoogleEntry.readLocalRecord(),cloud=clone(local);cloud.profileId=crypto.randomUUID();cloud.revision=9;cloud.previous=null;cloud.payload=JSON.stringify({...JSON.parse(cloud.payload),coins:9000});cloud.digest=await LittleLeafAuthorityCodec.hash(LittleLeafAuthorityCodec.fingerprint(cloud));await LittleLeafAuthorityCodec.verifyRecord(cloud);write('cloud',{schema:1,profileId:cloud.profileId,revision:cloud.revision,digest:cloud.digest,record:JSON.stringify(cloud)});return clone(cloud);}};
`;
let boot=fs.readFileSync(path.join(repo,'platform/web/little_leaf_firebase_boot.mjs'),'utf8').replace(/^import .*;\r?\n/gm,'').replace('export async function start','async function start');
const injection=scripts.map(n=>'<script src="'+n+'"></script>').join('')+'<script>'+setup+boot+';window.__littleLeafFirebaseReady=start({projectId:"synthetic",authDomain:location.hostname},{localBinding:true});</script>';
let html=fs.readFileSync(path.join(web,'index.html'),'utf8').replace('window.__littleLeafVault.boot()','window.__littleLeafFirebaseReady.then(()=>window.__littleLeafVault.boot())').replace('<script src="index.js"></script>',injection+'<script src="index.js"></script>');
assert(html.includes(injection));
(async()=>{
 const server=http.createServer((req,res)=>{const name=decodeURIComponent(req.url.split('?')[0]).replace(/^\//,'')||'index.html';if(!/^[a-zA-Z0-9_.-]+$/.test(name)||name.includes('..')){res.writeHead(403).end();return;}const file=scripts.includes(name)?path.join(repo,'platform/web',name):path.join(web,name);res.setHeader('Cross-Origin-Opener-Policy','same-origin');res.setHeader('Cross-Origin-Embedder-Policy','require-corp');res.setHeader('Content-Type',name.endsWith('.html')?'text/html':name.endsWith('.wasm')?'application/wasm':name.endsWith('.js')?'text/javascript':'application/octet-stream');if(name==='empty.html')res.end('<!doctype html>');else if(name==='index.html')res.end(html);else if(fs.existsSync(file))fs.createReadStream(file).pipe(res);else res.writeHead(404).end();});
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));let browser,activePage;const errors=[];
 try{
  browser=await chromium.launch({headless:true,executablePath:process.env.CHROMIUM_PATH,args:['--mute-audio'],timeout:20000,chromiumSandbox:true});const mobile=process.env.BINDING_PHONE==='1';
  const context=await browser.newContext({hasTouch:true,isMobile:mobile,viewport:mobile?{width:390,height:844}:{width:1360,height:880}}),page=await context.newPage();page.setDefaultTimeout(12000);page.on('pageerror',e=>errors.push(e.message));page.on('console',m=>{if(m.type()==='error'||/SCRIPT ERROR|Parse Error/.test(m.text()))errors.push(m.text());});
  activePage=page;
  async function state(action='state'){return page.evaluate(action=>{window.__bindingProbe(action);return JSON.parse(window.__bindingState);},action);}
  async function localEntry(){await page.getByRole('button',{name:'Play on this device',exact:true}).click();await page.waitForFunction(()=>typeof __bindingProbe==='function',{},{timeout:60000});await page.waitForFunction(()=>{__bindingProbe(['state']);return JSON.parse(__bindingState).ready;},{},{timeout:60000});}
  async function bind(){await state('settings');await page.waitForTimeout(150);const s=await state();console.log('Click bind',s.revision,s.button);if(mobile)await page.touchscreen.tap(s.button.x,s.button.y);else await page.mouse.click(s.button.x,s.button.y);try{await page.getByRole('button',{name:'Sign in with Google',exact:true}).waitFor();}catch(e){await page.screenshot({path:path.join(evidence,'failure-native.png')});throw e;}const held=await state();assert(held.guiHeld);assert(!held.pending);return held;}
  await page.goto('http://127.0.0.1:'+server.address().port);await page.getByRole('button',{name:'Play on this device'}).waitFor();
  for(const [name,width,height] of [['entry-wide',844,390],['entry',mobile?390:1360,mobile?844:880]]){
    await page.setViewportSize({width,height});
    assert(await page.evaluate(()=>document.querySelector('#status-brand').getBoundingClientRect().bottom<
      document.querySelector('#local-google-entry').getBoundingClientRect().top));
    await page.screenshot({path:path.join(evidence,name+'.png')});
  }
  await localEntry();await state('fixture');await page.waitForFunction(()=>{__bindingProbe(['state']);const s=JSON.parse(__bindingState);return s.revision>0&&!s.pending;});

  console.log('Origin',page.url());
  const button=name=>page.getByRole('button',{name,exact:typeof name==='string'});
  const set=(k,v)=>page.evaluate(([k,v])=>__bindingQA.write(k,v),[k,v]);
  const get=k=>page.evaluate(k=>__bindingQA.read(k),k);
  const local=()=>page.evaluate(()=>LittleLeafLocalGoogleEntry.readLocalRecord());
  const cancel=()=>button(/return to local play|^cancel$/i).click();
  const sign=()=>button('Sign in with Google').tap();
  const message=text=>page.locator('[data-binding-message]').filter({hasText:text}).waitFor();
  await state('pause');
  await bind();await set('deny',true);await sign();await message('Could not finish');
  await cancel();assert(!(await state()).guiHeld);
  assert.equal(await get('writes'),null);
  await set('deny',false);await bind();
  const original=await local();
  const previous=await page.evaluate(()=>__bindingQA.seedCloud());
  await page.screenshot({path:path.join(evidence,'signin.png')});
  await sign();await button(/Use this device/).waitFor();
  for(const [name,width,height] of [['choice',1360,880],['compact',320,568],['landscape',844,390],['portrait',390,844]]){
    await page.setViewportSize({width,height});
    const dialog=page.locator('#google-binding');
    assert(!/127\.|localhost|https?:|revision|origin/i.test(await dialog.innerText()));
    assert(await dialog.evaluate(d=>d.scrollHeight<=d.clientHeight+1&&d.scrollWidth<=d.clientWidth+1&&
      [...d.querySelectorAll('button')].every(b=>b.offsetHeight>=44)));
    await page.screenshot({path:path.join(evidence,name+'.png')});
  }
  await button('Cancel').tap();
  if(!mobile)await page.setViewportSize({width:1360,height:880});
  assert.deepEqual(await local(),original);
  assert.equal((await get('cloud')).digest,previous.digest);
  await bind();await sign();await button(/Use this device/).waitFor();
  const changed=await page.evaluate(()=>__bindingQA.seedCloud());
  await button(/Use this device/).click();await message('A restaurant changed');
  assert.equal(await get('writes'),null);
  await button('Review saves').click();await button(/Use this device/).waitFor();
  await set('interrupt',true);await button(/Use this device/).evaluate(b=>{b.click();b.click();});
  await button('Retry verification').waitFor();assert.equal(await get('writes'),1);
  await button('Retry verification').click();await message('not confirmed');
  assert.equal(await get('writes'),1);await set('offline',false);await button('Retry verification').click();await message('Cloud progress verified');
  await page.screenshot({path:path.join(evidence,'receipt.png')});console.log('Recovered write after offline check');
  await cancel();assert.deepEqual(await local(),original);
  assert.equal(JSON.parse((await get('cloud')).record).payload,original.payload);
  const record=await page.evaluate(async()=>{const journal=await LittleLeafFirebase.openJournal(indexedDB,{cloudOnly:true});return journal.read(['google-binding-v1','synthetic-google']);});
  assert(record.complete);assert.deepEqual(record.previousCloud.record,changed);
  await bind();await sign();await button('Check Google save').click();await message('Cloud progress verified');
  assert.equal(await get('writes'),1);await cancel();
  const next=await page.evaluate(()=>__bindingQA.seedCloud());
  await bind();await sign();await button(/Use Google café/).tap();await message('Cloud progress verified');
  assert.equal(JSON.parse((await get('cloud')).record).payload,next.payload);
  assert.deepEqual(await local(),original);
  await cancel();assert.equal(await get('writes'),2);
  await set('cloud',null);
  await bind();await sign();await message('No café on Google');await button(/Use this device/).click();await message('Cloud progress verified');
  assert.equal(await get('writes'),3);assert.equal(JSON.parse((await get('cloud')).record).payload,original.payload);
  assert.deepEqual(await local(),original);
  const confirmed=await get('cloud');
  const other=await context.newPage();
  await other.goto('http://localhost:'+server.address().port+'/empty.html');
  assert(!(await other.evaluate(async()=> (await indexedDB.databases()).some(db=>db.name==='little-leaf.authoritative.v1'))));
  console.log('Separate origin has no local profile',other.url());
  await other.close();
  await Promise.all([page.waitForEvent('load'),button('Continue with Google').click()]);
  await page.waitForFunction(()=>typeof __bindingProbe==='function' && window.LittleLeafCloudSettings && !window.LittleLeafLocalBinding);
  await page.waitForFunction(()=>{__bindingProbe('state');return JSON.parse(__bindingState).ready;});
  const reopened=await state();
  assert.equal(reopened.profileId,confirmed.profileId);
  assert.equal(reopened.coins,JSON.parse(original.payload).coins);
  assert(reopened.revision>=confirmed.revision);
  assert.equal((await get('cloud')).profileId,confirmed.profileId);
  assert.deepEqual(errors,[]);
  await page.screenshot({path:path.join(evidence,'reopened.png')});
  console.log('Verified reload into selected profile',reopened.revision,reopened.coins);
  console.log('PASS native settings, denial, cancellation, stale choice, interruption, offline, retry, duplicate, both choices and empty cloud',evidence);
 }catch(error){
  if(activePage){console.error(errors.slice(0,5),await activePage.locator('body').innerText().catch(()=>''));await activePage.screenshot({path:path.join(evidence,'error.png')}).catch(()=>{});}
  throw error;
 }finally{await browser?.close();server.close();}
})().catch(e=>{console.error(e);process.exitCode=1;});
