import {initializeApp} from 'https://www.gstatic.com/firebasejs/12.19.0/firebase-app.js';
import {getAuth,getIdTokenResult,GoogleAuthProvider,signInWithRedirect,signInWithPopup,getRedirectResult,signOut,onAuthStateChanged,browserLocalPersistence,setPersistence} from 'https://www.gstatic.com/firebasejs/12.19.0/firebase-auth.js';
import {getFirestore,doc,getDocFromServer,runTransaction,serverTimestamp,onSnapshot} from 'https://www.gstatic.com/firebasejs/12.19.0/firebase-firestore.js';
import {getFunctions,httpsCallable} from 'https://www.gstatic.com/firebasejs/12.19.0/firebase-functions.js';
export async function start(config,options={}) {
  const popup=options.surface==='trusted-itch-frame';
  if(options.surface!==undefined && !popup)throw Error('Unknown account entry surface.');
  if(options.authVerificationOnly!==undefined && (options.authVerificationOnly!==true || !popup))throw Error('Auth verification requires the trusted itch preview.');
  if(popup){
    // Options are baked into the reviewed own-origin preview, never supplied by its parent.
    const expected=options.runtimeOrigin;
    const prefix='https://'+config.projectId+'--itch-embed-test-';
    const suffix=typeof expected==='string' && expected.startsWith(prefix)?expected.slice(prefix.length):'';
    const ancestors=location.ancestorOrigins;
    const path=options.runtimePath;
    const fixed=typeof path==='string' && /^\/itch\/releases\/v(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)\.(?:0|[1-9][0-9]*)(?:[a-z]|-pre\.([0-9a-f]{8}))?\/([0-9a-f]{40})\/$/.exec(path);
    const fixedMatches=fixed && (!fixed[1] || fixed[2].startsWith(fixed[1]));
    const stable=expected==='https://'+config.authDomain && (path==='/itch/' || fixedMatches)
      && location.hostname===config.authDomain && (location.pathname===path || location.pathname===path+'index.html');
    const preview=/^[a-z0-9]+\.web\.app$/.test(suffix) && options.runtimePath===undefined;
    if(!(stable || preview) || location.origin!==expected || window.top===window.self
      || !ancestors || ancestors.length!==2 || ancestors[0]!=='https://html-classic.itch.zone'
      || ancestors[1]!=='https://siowyiyou.itch.io')throw Error('Open the approved itch preview page to sign in.');
  }else if(window.top!==window.self || location.hostname!==config.authDomain)throw Error('Open the full game on its Firebase Hosting address to sign in.');
  const app=initializeApp(config),auth=getAuth(app);
  if(options.authVerificationOnly===true)return verifyAuthOnly(auth);
  const db=getFirestore(app);
  // Only the explicit top-level binding candidate loads the three local
  // modules. Default, trusted-frame and cloud-only builds keep their contract.
  if(options.localBinding===true){
    if(popup || !window.LittleLeafLocalGoogleEntry)throw Error('Local play requires a binding build on its own address.');
    await setPersistence(auth,browserLocalPersistence);
    await auth.authStateReady();
    const storage=window.sessionStorage;
    const entry=window.LittleLeafLocalGoogleEntry;
    if(await entry.chooseMode({auth,document,storage})==='local'){
      const sessions=window.LittleLeafFirebaseSession;
      const sdk={doc,getDocFromServer,runTransaction,serverTimestamp,onSnapshot};
      let reconnect=performance.getEntriesByType('navigation')[0]?.type;
      entry.install({auth,storage,
        signIn:()=>signInWithPopup(auth,new GoogleAuthProvider()),
        async verifyGoogle({user,providerId}){
          const token=await getIdTokenResult(user);
          if(user.isAnonymous || user.uid!==auth.currentUser?.uid || providerId!=='google.com' ||
              token.claims?.firebase?.sign_in_provider!=='google.com')throw Error('Google sign-in not confirmed.');
        },
        async createTarget({uid}){
          const runtime=await sessions.acquireRuntime({uid,storage,locks:window.navigator?.locks,navigationType:reconnect});
          reconnect='reload';
          let ownership;
          function close(){ownership?.close();runtime.close();}
          try{
            const currentUid=()=>auth.currentUser?.uid;
            ownership=sessions.createSession({uid,currentUid,sessionId:runtime.sessionId,assertRuntime:()=>runtime.assertHeld(),
              remote:sessions.createRemote(db,sdk,uid),deviceLabel:window.LittleLeafFirebase.genericDevice(window.navigator)});
            await ownership.start();
            ownership.assertActive();
            const remote=window.LittleLeafFirebase.createRemote(db,sdk,ownership);
            const journal=await window.LittleLeafFirebase.openJournal(indexedDB,{cloudOnly:true});
            return {uid,ownership,remote,journal,close};
          }catch(error){close();throw error;}
        }
      });
      return;
    }
  }
  const panel=document.createElement('div');panel.id='cloud-account';panel.setAttribute('aria-live','polite');
  panel.className='leaf-entry-card leaf-account';
  const label=document.createElement('span'),button=document.createElement('button');button.disabled=true;panel.append(label,button);document.body.append(panel);
  let client,uid,loginBusy=false,settingsActive=false,uidObserver=null,copyStatus='',copyBusy=false;
  let publicUid='',publicUidStatus='loading',publicUidGeneration=0;
  // Identity belongs to this running client, never to a save/profile or token.
  const settingsUid=()=>settingsActive && !loginBusy && !auth.currentUser?.isAnonymous && auth.currentUser?.uid===uid?uid:'';
  // Presentation callbacks must never interrupt account/ownership shutdown.
  const notifyUid=()=>{try{uidObserver?.();}catch(_){}};
  const validPublicUid=value=>typeof value==='string' && value.length===12 && /^[1-9][0-9]{11}$/.test(value);
  const currentPublicUid=()=>settingsUid() && publicUidStatus==='ready'?publicUid:'';
  function clearPublicUid(){publicUidGeneration++;publicUid='';publicUidStatus='unavailable';copyStatus='';notifyUid();}
  async function loadPublicUid(){
    if(!settingsUid())return;
    const generation=++publicUidGeneration,user=auth.currentUser;
    publicUid='';publicUidStatus='loading';copyStatus='';notifyUid();
    const current=()=>generation===publicUidGeneration && settingsUid() && auth.currentUser?.uid===user.uid;
    try{
      const token=await getIdTokenResult(user);
      if(!current())return;
      if(token.claims?.firebase?.sign_in_provider!=='google.com')throw Error('Google identity required');
      // Same callable SDK/region as the support service; allocation stays server-owned.
      const result=await httpsCallable(getFunctions(app),'ensureMyPublicUid')(null);
      if(!current())return;
      if(!validPublicUid(result?.data?.publicUid))throw Error('Public UID unavailable');
      publicUid=result.data.publicUid;publicUidStatus='ready';
    }catch(_){if(!current())return;publicUid='';publicUidStatus='unavailable';}
    notifyUid();
  }
  function startup(message,waiting=false){
    const caption=document.getElementById('status-label'),progress=document.getElementById('status-progress');
    if(caption)caption.textContent=message;
    if(progress)progress.hidden=waiting;
  }
  const signInPrompt='Sign in with Google to open your café.';
  startup('Checking your sign-in…');
  let saveState='ready',accountError='';
  const primary={ready:'Not saved',saved:'Saved',pending:'Saving…',offline:'Not saved',conflict:'Not saved',blocked:'Not saved','signed-out':'Not saved'};
  const reasons={offline:'Offline. Progress on this device will sync when connected.',conflict:'Two saves need your choice. Open Help to review them.',blocked:'Saving is unavailable. Keep this page open and try again.','permission-denied':'Cloud saving was refused. Pending progress stays on this device. Export it, then reload the updated game on this same address. Do not clear browser storage.'};
  let refusedPanel;
  function showRefusedSave(){
    if(refusedPanel)return;
    refusedPanel=document.createElement('section');refusedPanel.id='cloud-save-refused';refusedPanel.setAttribute('role','alert');
    refusedPanel.style.cssText='position:fixed;left:12px;right:12px;top:12px;z-index:80;background:#fffaf0;color:#493d2e;border:2px solid #78694f;border-radius:12px;padding:16px;font:16px Arial;max-width:560px;margin:auto';
    const message=document.createElement('p'),exportButton=document.createElement('button'),reloadButton=document.createElement('button');
    message.textContent=reasons['permission-denied'];exportButton.textContent='Export pending progress';reloadButton.textContent='Reload updated game';
    for(const action of [exportButton,reloadButton])action.style.cssText='min-height:48px;margin:4px;padding:8px 12px;';
    exportButton.onclick=async()=>{
      exportButton.disabled=true;
      try{
        if(auth.currentUser?.uid!==uid)throw Error('account changed');
        const exported=await client.exportRecovery();
        if(!exported.ok || auth.currentUser?.uid!==uid)throw Error('unavailable');
        const url=URL.createObjectURL(new Blob([exported.text],{type:'application/json'}));
        try{const link=document.createElement('a');link.href=url;link.download=exported.fileName;document.body.append(link);link.click();link.remove();}
        finally{setTimeout(()=>URL.revokeObjectURL(url),1000);}
        message.textContent='Recovery download requested. Pending progress remains on this device. Keep the file and reload the updated game on this same address.';
      }catch(_){message.textContent='Could not export safely. Pending progress is unchanged. Keep this page open; do not clear browser storage.';}
      finally{exportButton.disabled=false;}
    };
    reloadButton.onclick=()=>{if(confirm('Reload the updated game on this same address? Pending progress stays in this browser. Keep any exported recovery file and do not clear browser storage.'))location.reload();};
    refusedPanel.append(message,exportButton,reloadButton);document.body.append(refusedPanel);
  }
  function state(value){saveState=value;accountError='';label.textContent=primary[value] || 'Not saved';if(value==='permission-denied')showRefusedSave();}
  window.LittleLeafCloudSettings=Object.freeze({
    snapshot(){return JSON.stringify({uid:settingsUid(),publicUid:currentPublicUid(),publicUidStatus:settingsUid()?publicUidStatus:'unavailable',copyStatus:currentPublicUid()?copyStatus:'',status:primary[saveState] || 'Not saved',reason:accountError || reasons[saveState] || '',reload:false,canSave:!['conflict','signed-out','permission-denied'].includes(saveState)});},
    watchUid(callback){uidObserver=callback;},
    unwatchUid(){uidObserver=null;},
    async copyUid(){
      const expected=currentPublicUid(),generation=publicUidGeneration;if(!expected || copyBusy)return;
      copyBusy=true;copyStatus='copying';notifyUid();
      try{
        await window.navigator.clipboard.writeText(expected);
        if(generation===publicUidGeneration && currentPublicUid()===expected)copyStatus='copied';
      }catch(_){if(generation===publicUidGeneration && currentPublicUid()===expected)copyStatus='failed';}
      finally{copyBusy=false;notifyUid();}
    },
    signOut(){return button.onclick();},
    reload(){location.reload();}
  });
  button.textContent='Sign in with Google';label.textContent='Sign in to load your café across devices';
  button.onclick=async()=>{if(loginBusy)return;loginBusy=true;button.disabled=true;accountError='';try{if(auth.currentUser){if(!confirm('Sign out now? Changes not yet saved on this device may be lost. Cloud-pending saves stay on this device for this account.'))return;clearPublicUid();await signOut(auth);settingsActive=false;notifyUid();client?.close();window.LittleLeafUpdate?.close();location.reload();}else{startup('Opening Google sign-in…',true);await (popup?signInWithPopup:signInWithRedirect)(auth,new GoogleAuthProvider());if(!auth.currentUser)startup(signInPrompt,true);}}catch(e){if(auth.currentUser){accountError='Sign out did not finish. You are still signed in. Try again.';}else{state('signed-out');startup('Sign-in did not finish. Try Sign in with Google again.',true);}}finally{loginBusy=false;button.disabled=false;notifyUid();if(settingsActive && publicUidStatus==='unavailable')void loadPublicUid();}};
  try {
    await setPersistence(auth,browserLocalPersistence);
    if(!popup)await getRedirectResult(auth);
    await auth.authStateReady();
  } catch (_) {
    throw Error('Sign-in could not finish. Reload Little Leaf and try Sign in with Google again.');
  }
  button.disabled=false;
  if(!auth.currentUser){
    startup(signInPrompt,true);
    await new Promise(resolve=>{const stop=onAuthStateChanged(auth,user=>{if(user){stop();resolve();}});});
  }
  startup('Loading your saved café…');
  if(auth.currentUser.isAnonymous)throw Error('Sign in with Google for cross-device progress.');
  uid=auth.currentUser.uid;button.textContent='Sign out';panel.hidden=true;
  if(!window.LittleLeafFirebaseSession)throw Error('Device switching support is missing. Reload the full game package.');
  const deviceLabel=window.LittleLeafFirebase.genericDevice?.(window.navigator) || 'Unknown device';
  const sessionRemote=window.LittleLeafFirebaseSession.createRemote(db,{doc,getDocFromServer,runTransaction,serverTimestamp,onSnapshot},uid);
  let reloadTicket=null,navigationType,storage;
  try{storage=window.sessionStorage;navigationType=performance.getEntriesByType('navigation')[0]?.type;
    reloadTicket=window.LittleLeafFirebaseSession.consumeReload(storage,navigationType,uid);}catch(_){}
  let runtime,ownership,exited=false,startupPending=true,cancelStartup;
  const closedStartup=()=>Object.assign(Error('This page has closed. Progress remains paused.'),{code:'NOT_READY'});
  // Register before awaiting the lock: page exit/account change may win that wait.
  const closeRuntime=()=>{if(exited)return;exited=true;settingsActive=false;clearPublicUid();window.LittleLeafSupportMail=null;ownership?.close();client?.close();runtime?.close();cancelStartup?.();};
  // Once installed, native pagehide saves finish asynchronously under this same
  // exclusive lock. Do not close their client or release writer identity early.
  // Unloading-document cleanup releases browser locks on actual termination;
  // a retained document keeps its lock. Account changes still close immediately.
  window.addEventListener('pagehide',()=>{if(startupPending)closeRuntime();});
  onAuthStateChanged(auth,user=>{if(user?.uid!==uid)closeRuntime();});
  runtime=await window.LittleLeafFirebaseSession.acquireRuntime({uid,storage,locks:window.navigator?.locks,navigationType,fresh:!!reloadTicket});
  if(exited){runtime.close();throw closedStartup();}
  ownership=window.LittleLeafFirebaseSession.createSession({remote:sessionRemote,uid,deviceLabel,currentUid:()=>auth.currentUser?.uid,sessionId:runtime.sessionId,assertRuntime:()=>runtime.assertHeld()});
  try{
  // This precedes the client's initial-read deadline. Closing local authority
  // fences late SDK callbacks; it does not prove a dispatched session CAS aborted.
  await new Promise((resolve,reject)=>{
    const timer=setTimeout(()=>{
      reject(Object.assign(Error('The connection did not respond. Your progress is protected. Reload Little Leaf to try again.'),{code:'NETWORK_TIMEOUT'}));
      closeRuntime();
    },15000);
    cancelStartup=()=>{clearTimeout(timer);reject(closedStartup());};
    ownership.start(reloadTicket).then(value=>{clearTimeout(timer);resolve(value);},error=>{clearTimeout(timer);reject(error);});
  }).finally(()=>{cancelStartup=null;});
  if(exited || auth.currentUser?.uid!==uid)throw closedStartup();
  runtime.assertHeld();
  const callSupport=async(name,data)=>{
    if(exited||auth.currentUser?.uid!==uid)throw closedStartup();
    try {
      const response=await httpsCallable(getFunctions(app),name)(data);
      if(exited||auth.currentUser?.uid!==uid)throw closedStartup();
      return response.data;
    }catch(e){
      if(exited||auth.currentUser?.uid!==uid)throw closedStartup();
      throw Object.assign(Error(e.message||'Protected save could not be confirmed.'),{code:e.details?.code||e.code||'CLOUD_ERROR'});
    }
  };
  const protectedCommit=request=>callSupport('commitProtectedSave',request);
  const remote=window.LittleLeafFirebase.createRemote(db,{doc,getDocFromServer,runTransaction},ownership,protectedCommit);
  const journal=await window.LittleLeafFirebase.openJournal(indexedDB,{cloudOnly:true});
  runtime.assertHeld();
  client=window.LittleLeafFirebase.createClient({uid,cloudStartup:true,codec:window.LittleLeafAuthorityCodec,remote,journal,ownership,deviceLabel,supportClaim:request=>callSupport('claimSupportMail',request),prepareReload:ticket=>{try{return window.LittleLeafFirebaseSession.storeReload(window.sessionStorage,ticket);}catch(_){return false;}},currentUid:()=>auth.currentUser?.uid,status:state});
  if(!window.LittleLeafUpdates || typeof window.LittleLeafUpdates.create!=='function')throw Error('Update support is missing. Reload the full game package.');
  window.LittleLeafUpdate=window.LittleLeafUpdates.create({currentRelease:window.__littleLeafRelease,checkUpdateReady:(...args)=>client.checkUpdateReady(...args),canReloadUpdate:(...args)=>client.canReloadUpdate(...args)});
  window.__littleLeafVault.close();window.__littleLeafVault=client;settingsActive=true;notifyUid();void loadPublicUid();
  const supportFailure=e=>({ok:false,code:e.details?.code||e.code||'MAIL_UNAVAILABLE',error:e.message||'Support mail is unavailable.'});
  const invokeSupport=async(name,data,callback)=>{
    let result;
    try{result={ok:true,...await callSupport(name,data)};}catch(e){result=supportFailure(e);}
    callback(JSON.stringify(result));
  };
  window.LittleLeafSupportMail=Object.freeze({
    capabilities:callback=>invokeSupport('supportCapabilities',null,callback),
    lookup:(recipient,callback)=>invokeSupport('lookupPlayerForSupport',recipient,callback),
    preview:(raw,callback)=>{try{invokeSupport('previewSupportMail',JSON.parse(raw),callback);}catch(e){callback(JSON.stringify(supportFailure(e)));}},
    issue:(raw,callback)=>{try{invokeSupport('issueSupportMail',JSON.parse(raw),callback);}catch(e){callback(JSON.stringify(supportFailure(e)));}},
    list:(cursor,callback)=>invokeSupport('listMyMail',cursor||null,callback),
    claim:(mailId,profileId,revision,callback)=>client.claimSupportMail(mailId,profileId,revision).then(result=>callback(JSON.stringify(result)),e=>callback(JSON.stringify(supportFailure(e))))
  });
  let recoveryBusy=false,recoveryMessage='',preparedChoice=null;
  const failure=code=>({ok:false,code,error:code==='REVISION_CONFLICT'?'Two different saves are available. Choose which progress to continue.':code==='RECOVERY_CHANGED'?'A save changed. Review both saves and choose again.':'Could not finish safely. Your progress is preserved. Keep this page open and try again.'});
  const sameAccount=()=>auth.currentUser?.uid===uid && !loginBusy;
  function recoverySnapshot(){
    const value=sameAccount() && typeof client.recoverySnapshot==='function'?client.recoverySnapshot():{};
    const digest=x=>/^[a-f0-9]{64}$/.test(x || '');
    const choices=Array.isArray(value.choices)?value.choices.filter(c=>['local','cloud'].includes(c.id)).map(c=>({
      id:c.id,coins:Number.isSafeInteger(c.coins)?c.coins:null,
      lastSavedAt:c.lastSavedAt,timeSource:c.timeSource,
      lastSavedLabel:Number.isFinite(c.lastSavedAt)?new Date(c.lastSavedAt).toLocaleString():'Unknown',
      device:typeof c.device==='string' && c.device?c.device:'Unknown device'
    })):[];
    const owner=sameAccount() && typeof client.ownershipSnapshot==='function'?client.ownershipSnapshot():{serverOwnership:false};
    return {...value,...owner,accountChanged:auth.currentUser?.uid!==uid,available:sameAccount() && owner.ownershipPaused!==true && value.choicesAvailable===true && digest(value.expectedLocalDigest) && digest(value.expectedCloudDigest) && choices.length===2,
      busy:recoveryBusy || value.busy===true,choices,
      reason:sameAccount()?(recoveryMessage || owner.reason || (typeof value.choiceReason==='string'?value.choiceReason:value.reason) || ''):'Account changed. Your current café is paused.'};
  }
  async function invoke(method,args,callback){
    if(recoveryBusy || !sameAccount() || typeof client[method]!=='function')return callback(JSON.stringify(failure('RECOVERY_UNAVAILABLE')));
    recoveryBusy=true;recoveryMessage='';let result;
    try{result=await client[method](...args);if(!sameAccount())throw Error('account changed');if(!result?.ok){result=failure(result?.code || 'RECOVERY_FAILED');recoveryMessage=result.error;}}
    catch(_){result=failure('RECOVERY_FAILED');recoveryMessage=result.error;}
    finally{recoveryBusy=false;}
    callback(JSON.stringify(result));
  }
  function prepareChoice(choice,localDigest,cloudDigest,callback){
    preparedChoice=null;
    return invoke('prepareChoice',[choice,localDigest,cloudDigest],raw=>{
      const result=JSON.parse(raw);
      if(result.ok)preparedChoice={choice,token:result.selectionToken};
      callback(raw);
    });
  }
  function confirmChoice(token,callback){
    if(!preparedChoice || preparedChoice.token!==token || !sameAccount())return callback(JSON.stringify(failure('RECOVERY_CHANGED')));
    const selected=preparedChoice.choice==='local'?'This device':'Cloud';
    if(!confirm('Keep '+selected+' save? This becomes your active café and will sync across devices. The other save will be kept in a protected recovery copy on this device.')){
      preparedChoice=null;return callback(JSON.stringify({ok:false,code:'RECOVERY_CANCELLED'}));
    }
    preparedChoice=null;return invoke('confirmChoice',[token],callback);
  }
  window.LittleLeafVault=Object.freeze({
    retry(){if(!recoveryBusy && saveState!=='conflict')location.reload();},
    recoverySnapshot(){return JSON.stringify(recoverySnapshot());},prepareChoice,confirmChoice,
    preserveRuntime(payload,revision,profileId,callback){return invoke('preserveRuntime',[payload,revision,profileId],callback);},
    preserveOwnerRuntime(payload,revision,profileId,callback){return invoke('preserveOwnerRuntime',[payload,revision,profileId],callback);},
    requestTakeover(callback){return invoke('requestTakeover',[],callback);},
    saveForUpdate(payload,revision,profileId,callback){return invoke('saveForUpdate',[payload,revision,profileId],callback);},
    checkUpdateReady(profileId,revision,token,callback){return invoke('checkUpdateReady',[profileId,revision,token],callback);},
    finishTakeover(callback){return invoke('finishTakeover',[false],callback);},
    forceTakeover(callback){
      const owner=recoverySnapshot();
      if(!owner.serverOwnership || !owner.canForceTakeover)return callback(JSON.stringify(failure('HANDOFF_WAITING')));
      if(!confirm('The other device has not confirmed its latest save. Continue with the last cloud save? Google re-entry uses the last cloud save. Unsynced progress from the other device will not load.'))return callback(JSON.stringify({ok:false,code:'RECOVERY_CANCELLED'}));
      return invoke('forceTakeover',[],callback);
    }
  });
  onAuthStateChanged(auth,user=>{if(user?.uid!==uid){window.LittleLeafUpdate?.close();state('signed-out');}});
  // The adapter retains its 30-second minimum between upload attempts.
  // A one-second check cadence avoids another 30-second timer phase after
  // that minimum. Guarded checks do no I/O; browsers may delay background timers.
  // No unload upload: asynchronous unload completion cannot be promised.
  setInterval(()=>client.sync(),1000);
  setInterval(()=>client.renewOwnership?.(),20000);
  window.addEventListener('focus',()=>client.refreshOwnership?.());
  window.addEventListener('online',()=>client.sync());
  startupPending=false;
  return client;
  }catch(error){closeRuntime();throw error;}
}

// Deliberately never resolves: the existing shell promise must not boot the vault/game.
// Firebase Auth persistence is permitted; no Firestore, journal or game APIs are used.
async function verifyAuthOnly(auth){
  const caption=document.getElementById('status-label'),progress=document.getElementById('status-progress');
  const panel=document.createElement('div');panel.id='auth-verification';panel.setAttribute('aria-live','polite');
  const result=document.createElement('p'),button=document.createElement('button');
  button.textContent='Verify Google sign-in';button.disabled=true;panel.append(result,button);(document.getElementById('auth-verification-slot') || document.body).append(panel);
  function status(text){
    // Presentation only: retain exact internal outcome text for the existing checks.
    const copy=text.startsWith('Google popup completed: Google authenticated.')?'Google sign-in confirmed.'
      :text.startsWith('Restored Firebase session: Google authenticated.')?'Google session restored. Verify a fresh sign-in below.'
      :text.startsWith('Firebase session changed: Google authenticated.')?'Google session updated. Verify a fresh sign-in below.'
      :text.startsWith('Signed out.')?'Ready when you are. Sign in with Google below.'
      :text.startsWith('Opening Google sign-in.')?'Choose your account in the Google popup.'
      :text.startsWith('Auth verification only.')?'Checking your sign-in…'
      :text.startsWith('Auth setup did not finish.')?'Sign-in setup did not finish. Reload this page to retry.'
      :text.includes('did not finish')?'Sign-in did not finish. Please try again.'
      :'Google sign-in could not be confirmed. Please try again.';
    result.textContent=copy;if(caption)caption.textContent=text;if(progress)progress.hidden=true;
  }
  status('Auth verification only. Game and saves are paused. Checking sign-in.');
  let busy=false,generation=0,shownUser=null;
  async function show(user,source,popupProvider=null){
    shownUser=user;
    const current=++generation;
    if(!user){status('Signed out. Verify Google sign-in; game and saves stay paused.');return;}
    try{
      const token=await getIdTokenResult(user);
      if(current!==generation || auth.currentUser!==user)return;
      const google=!user.isAnonymous && token.claims?.firebase?.sign_in_provider==='google.com'
        && (source!=='Google popup completed' || popupProvider==='google.com');
      status(source+': '+(google?'Google authenticated.':'Google authentication not verified.')+' Game and saves remain paused.');
    }catch(_){if(current===generation)status('Auth result could not be verified. Game and saves remain paused.');}
  }
  button.onclick=async()=>{
    if(busy)return;busy=true;button.disabled=true;status('Opening Google sign-in. Game and saves stay paused.');
    try{const credential=await signInWithPopup(auth,new GoogleAuthProvider());await show(credential.user,'Google popup completed',credential.providerId);}
    catch(_){status('Google sign-in did not finish. Game and saves remain paused. Try again.');}
    finally{busy=false;button.disabled=false;}
  };
  try{
    await setPersistence(auth,browserLocalPersistence);await auth.authStateReady();
    await show(auth.currentUser,'Restored Firebase session');
    onAuthStateChanged(auth,user=>{if(!busy && user!==shownUser)void show(user,'Firebase session changed');});
    button.disabled=false;
  }catch(_){status('Auth setup did not finish. Game and saves remain paused. Reload to retry.');}
  return new Promise(()=>{});
}
