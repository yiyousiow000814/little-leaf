/* Binding presentation has no SDK/storage authority; hooks own verified transitions. */
(function(root){
  'use strict';
  function create({document,capture,signIn,connect,continueCloud,resumeLocal}){
    let panel=null,controller=null,preview=null,busy=false,closed=false;
    const element=(tag,text)=>{const node=document.createElement(tag);if(text)node.textContent=text;return node;};
    function message(text){panel.querySelector('[data-binding-message]').textContent=text;}
    const back=['Cancel',()=>{busy=false;leave();}];
    function buttons(items){
      const actions=panel.querySelector('[data-binding-actions]');
      actions.replaceChildren();
      for(const [text,action,state] of items){
        const b=element('button');
        b.type='button';
        b.style.cssText='min-height:44px;width:100%;padding:8px 12px;border-radius:12px;font:inherit;font-weight:700;background:#516a50;border:1px solid #425a40;color:#fff9e9;cursor:pointer;';
        if(state){
          b.style.cssText+='background:#fcf3df;color:#493d2e;border-color:#dbc7a1;text-align:left;';
          const title=element('span');
          title.style.cssText='display:flex;flex-wrap:wrap;justify-content:space-between;column-gap:8px;';
          const coins=element('span',Number(state.coins).toLocaleString()+' coins');
          coins.style.color='#825719';
          title.append(element('strong',text),coins);
          const date=new Date(state.lastSavedAt).toLocaleString(undefined,{dateStyle:'medium',timeStyle:'short'});
          const saved=element('span','Saved '+date);
          saved.style.cssText='display:block;font-size:13px;font-weight:500;color:#655843;';
          b.append(title,saved);
        }else{
          b.textContent=text;
          if(text==='Cancel'||text==='Return to local play')b.style.cssText+='background:transparent;color:#516a50;border-color:transparent;';
        }
        b.onclick=async event=>{
          if(busy||event.detail>1)return;
          busy=true;b.disabled=true;
          try{await action();}
          catch(_){message('Could not finish. Your café is safe. Try again or cancel.');}
          finally{busy=false;b.disabled=false;}
        };
        actions.append(b);
      }
    }
    function leave(){if(busy)return;closed=true;controller?.cancel();panel?.remove();panel=null;resumeLocal();}
    async function complete(result){
      if(['CLOUD_CHANGED','LOCAL_CHANGED','CHOICE_CHANGED'].includes(result.code)){
        message('A restaurant changed. Review both saves again before choosing.');
        buttons([['Review saves',inspect],['Return to local play',()=>{busy=false;leave();}]]);return;
      }
      if(!result.ok || !result.cloudConfirmed){message('Google save not confirmed. Both cafés are safe. Try again to check your save.');buttons([['Retry verification',async()=>{message('Checking cloud progress…');await complete(await controller.retry());}],['Return to local play',()=>{busy=false;leave();}]]);return;}
      message('Cloud progress verified. Your original café is still saved in this browser.');
      buttons([['Continue with Google',()=>continueCloud(result)],['Return to local play',()=>{busy=false;leave();}]]);
    }
    async function inspect(){
      preview=await controller.inspect();if(closed)return;
      if(!preview.ok){message(preview.code==='PROTECTED_SAVE'?'This cloud café has protected items. Open it separately. Your local café has not changed.':'Could not verify both saves. Check your connection and close other sessions before trying again.');buttons([['Retry',inspect],['Return to local play',()=>{busy=false;leave();}]]);return;}
      if(preview.resumable){message('You have an unfinished save. Check Google before continuing.');buttons([['Check Google save',async()=>complete(await controller.retry())],['Return to local play',()=>{busy=false;leave();}]]);return;}
      message(preview.choices.length===2?'Pick one to save on Google. Progress won’t be combined. We’ll back up both in this browser.':'No café on Google yet. Save this café to play on other devices.');
      buttons([...preview.choices.map(state=>[
        state.id==='local'?'Use this device’s café':'Use Google café',
        async()=>complete(await controller.choose(state.id,preview.localDigest,preview.cloudDigest)),state
      ]),back]);
    }
    return {async open(){
      if(panel)return;closed=false;
      panel=element('section');panel.id='google-binding';panel.setAttribute('role','dialog');panel.setAttribute('aria-modal','true');panel.setAttribute('aria-label','Bind restaurant to Google');panel.style.cssText='position:fixed;inset:0;width:min(450px,94vw);height:fit-content;max-height:94vh;max-height:94dvh;box-sizing:border-box;margin:auto;overflow:auto;z-index:90;background:#fffcf4;color:#493d2e;border:2px solid #78694f;border-radius:16px;padding:clamp(12px,3vh,22px);font:15px/1.32 Nunito,system-ui,sans-serif;box-shadow:0 8px 40px #0004,0 0 0 100vmax #31261755;';
      const title=element('h2','Choose your café');
      title.style.cssText='font-size:22px;margin:0;';
      panel.append(title);
      const status=element('p','Saving this device before sign-in…');status.style.margin='6px 0 12px';status.setAttribute('data-binding-message','');status.setAttribute('aria-live','polite');panel.append(status);
      const actions=element('div');actions.style.cssText='display:grid;gap:8px;';actions.setAttribute('data-binding-actions','');panel.append(actions);document.body.append(panel);
      try{const result=await capture();if(!result?.ok)throw Error('local save');
        message('Sign in to compare your cafés. Nothing changes until you choose.');
        buttons([['Sign in with Google',async()=>{const account=await signIn();controller=await connect(account);await inspect();}],back]);
      }catch(_){message('Could not save your café. Your progress has not changed.');buttons([['Return to local play',()=>{busy=false;leave();}]]);}
    },close(){leave();}};
  }
  root.LittleLeafGoogleBindingUI=Object.freeze({create});
})(globalThis);
