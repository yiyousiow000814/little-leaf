/* Same-origin entry/binding wiring. Ordinary local exports never receive account SDKs. */
(function(root){
  'use strict';
  const CLOUD_ONCE='little-leaf.google-binding-cloud-once.v1';
  async function readLocalRecord(){
    const vault=root.__littleLeafVault,identity=JSON.parse(vault.bootJson || '{}');
    if(!identity.ok)throw Error('Local save unavailable');
    const db=await new Promise((resolve,reject)=>{
      const request=root.indexedDB.open(root.LittleLeafVault.DB_NAME);
      request.onupgradeneeded=()=>{request.transaction.abort();};
      request.onsuccess=()=>resolve(request.result);request.onerror=()=>reject(Error('Local storage unavailable'));
    });
    let record,profile;
    try{
      await new Promise((resolve,reject)=>{
        const tx=db.transaction(root.LittleLeafVault.STORE,'readonly'),store=tx.objectStore(root.LittleLeafVault.STORE);
        const current=store.get('active'),owner=store.get('identity');current.onsuccess=()=>record=current.result;owner.onsuccess=()=>profile=owner.result;
        tx.oncomplete=resolve;tx.onabort=()=>reject(Error('Local snapshot failed'));tx.onerror=()=>{};
      });
    }finally{db.close();}
    await root.LittleLeafAuthorityCodec.verifyRecord(record);
    if(!profile || profile.profileId!==record.profileId || profile.createdAt!==record.createdAt || record.profileId!==identity.profileId || record.revision!==identity.revision)throw Error('Local save changed');
    return record;
  }
  function chooseMode({auth,document,storage}){
    try{
      const reloading=root.performance?.getEntriesByType('navigation')[0]?.type==='reload';
      const raw=storage.getItem(CLOUD_ONCE);storage.removeItem(CLOUD_ONCE);
      if(raw){const receipt=JSON.parse(raw);if(reloading && receipt.uid===auth.currentUser?.uid && receipt.cloudConfirmed===true)return Promise.resolve('cloud');}
    }catch(_){/* Explicit entry remains available if session storage is unavailable. */}
    return new Promise(resolve=>{
      const panel=document.createElement('section');panel.id='local-google-entry';panel.setAttribute('aria-label','Choose restaurant');
      // Keep the title art visible. Loading resumes after the player chooses.
      const style=document.createElement('style');
      style.textContent=`
        body:has(#local-google-entry) #status-loading{display:none}
        #local-google-entry{position:fixed;inset:auto 0 6vh;z-index:70;display:grid;gap:10px;
          margin:auto;width:min(420px,92vw);color:#493d2e;font:16px Nunito,system-ui,sans-serif}
        #local-google-entry p{grid-column:1/-1;margin:0;text-align:center;font-size:14px}
        #local-google-entry button{min-height:48px;padding:9px;border-radius:14px;font:inherit;
          font-weight:700;cursor:pointer;border:1px solid #526749;background:#516a50;color:#fff9e9;
          box-shadow:0 3px 0 #35442a40}
        #local-google-entry button:last-of-type{background:#fff7e5;color:#493d2e;border-color:#ab926a}
        @media(max-height:580px){
          body:has(#local-google-entry) #status-brand{top:32%;width:min(74vw,55vh)}
          #local-google-entry{grid-template-columns:1fr 1fr;bottom:5vh;gap:7px;font-size:14px}
        }
      `;
      panel.append(style);
      for(const [text,mode] of [['Play on this device','local'],['Play with Google','cloud']]){
        const button=document.createElement('button');button.textContent=text;button.onclick=()=>{panel.remove();resolve(mode);};panel.append(button);
      }
      const copy=document.createElement('p');
      copy.textContent='You can connect Google later in Settings.';
      panel.append(copy);
      document.body.append(panel);
    });
  }
  function install({auth,signIn,verifyGoogle,createTarget,storage=root.sessionStorage}){
    let returned=null,target=null,timer=null,ui=null;
    function release(){if(timer!==null)root.clearInterval(timer);timer=null;target?.close();target=null;}
    function resume(){release();const callback=returned;returned=null;callback?.(JSON.stringify({ok:true,localPreserved:true}));}
    ui=root.LittleLeafGoogleBindingUI.create({document:root.document,
      capture:async()=>{await readLocalRecord();return {ok:true};},
      signIn:async()=>{const credential=await signIn();await verifyGoogle(credential);return credential.user;},
      connect:async user=>{
        release();target=await createTarget(user);target.ownership.assertActive();
        timer=root.setInterval(()=>{target?.ownership.renew().catch(()=>{});},20000);
        return root.LittleLeafGoogleBinding.create({uid:user.uid,currentUid:()=>auth.currentUser?.uid,codec:root.LittleLeafAuthorityCodec,source:readLocalRecord,remote:target.remote,journal:target.journal,ownership:target.ownership});
      },
      continueCloud:async receipt=>{
        if(!receipt.cloudConfirmed || !target || auth.currentUser?.uid!==target.uid)throw Error('Account changed');
        target.ownership.assertActive();
        const ticket=target.ownership.reloadContinuation(receipt.digest,receipt.revision);
        if(!root.LittleLeafFirebaseSession.storeReload(storage,ticket))throw Error('Reload storage unavailable');
        storage.setItem(CLOUD_ONCE,JSON.stringify({uid:target.uid,cloudConfirmed:true}));

        release();root.location.reload();
      },resumeLocal:resume});
    root.addEventListener('pagehide',release,{once:true});
    root.LittleLeafLocalBinding=Object.freeze({open(callback){if(returned)return;returned=callback;void ui.open();},close(){ui.close();},snapshot(){return ui.snapshot?.() || {busy:returned!==null};}});
  }
  root.LittleLeafLocalGoogleEntry=Object.freeze({chooseMode,install,readLocalRecord});
})(globalThis);
