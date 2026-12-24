'use strict';
// Private test-only shell. No auth, vault, gameplay state, storage or remote calls.
(function(){
 const C=window.LLPrivateCapability;
 const route=document.body.dataset.route;
 const canvas=document.getElementById('canvas');
 const output=document.getElementById('result');
 let engine=null,finished=false,native=null,startFulfilled=false,exitCode=null,heap='unavailable',runtimeLoaded=false,engineFeatureCheck=false,engineErrors=0;
 const caps={secure:window.isSecureContext===true,top:window.top===window.self,isolated:window.crossOriginIsolated===true,
   sab:typeof window.SharedArrayBuffer==='function',fetch:typeof window.fetch==='function'&&typeof window.Response==='function',
   loopback:location.protocol==='http:'&&location.hostname==='127.0.0.1'};
 const chosen=C.select(route,caps);
 let timer;
 function result(status,reason){
  if(finished)return;
  finished=true;clearTimeout(timer);
  const final={schema:1,route,status,reason,capabilities:caps,runtimeLoaded,engineFeatureCheck,heap,
    startFulfilled,exitCode,native,engineErrors};
  // Fixed fields, no arbitrary engine errors, URL, token, or player data.
  output.textContent=JSON.stringify(final);output.dataset.terminal='true';
 }
 function fail(code){result('failed',code);}
 if(chosen.kind==='blocked'){result('blocked',chosen.reason);return;}
 if(chosen.kind!=='start'){fail(chosen.reason);return;}
 timer=setTimeout(()=>fail('startup_deadline'),25000);
 function attemptFinish(){
  if(finished||route==='fault')return;
  if(native===null||!startFulfilled||exitCode===null)return;
  if(exitCode!==0||engineErrors!==0||!C.verifyNative(native,chosen.mode)||heap!==(chosen.mode==='worker'?'shared':'unshared')){fail('receipt_mismatch');return;}
  result('ready',chosen.reason);
 }
 function checkHeap(){
  const found=C.heapKind(engine?.rtenv);
  if(found!=='unavailable'){
   if(heap!=='unavailable'&&heap!==found){fail('heap_kind_changed');return;}
   heap=found;
  }
 }
 const print=(...args)=>{
   const message=args.map(String).join(' ');
   if(!message.startsWith('LL_PRIVATE_WEB_CAPABILITY:')){
     if(message.startsWith('LL_PRIVATE_WEB_CAPABILITY_FAIL:'))fail('fixture_refused');
     return;
   }
   if(finished||native!==null||route==='fault'){fail('unexpected_native_receipt');return;}
   if(message.length>8192){fail('native_receipt_oversize');return;}
   try{const r=JSON.parse(message.slice('LL_PRIVATE_WEB_CAPABILITY:'.length).trim());
       if(!C.verifyNative(r,chosen.mode)){fail('native_receipt_invalid');return;}
       native=r;checkHeap();attemptFinish();}
   catch(_){fail('native_receipt_invalid');}
 };
 const printError=(...args)=>{
   // Do not retain arbitrary log messages. Genuine script/engine errors
   // invalidate a positive capability result.
   if(/(^|\b)(SCRIPT ERROR|ERROR):/.test(args.map(String).join(' '))){engineErrors++;if(route!=='fault')fail('engine_error');}
 };
 const script=document.createElement('script');
 script.src='/'+chosen.exe+'.js';
 script.async=true;
 script.onerror=()=>fail('runtime_script_unavailable');
 script.onload=async ()=>{
  if(finished)return;
  runtimeLoaded=true;
  try{
   if(typeof window.Engine!=='function'||typeof window.Engine.getMissingFeatures!=='function'){fail('runtime_feature_api_missing');return;}
   const missing=window.Engine.getMissingFeatures({threads:chosen.mode==='worker'});
   if(!Array.isArray(missing)||missing.length!==0){fail('runtime_required_feature_missing');return;}
   engineFeatureCheck=true;
   const pack=route==='fault'?'missing.pck':'index.pck';
   const exe=chosen.exe;
   engine=new window.Engine({canvas,executable:exe,mainPack:pack,
     fileSizes:{[pack]:C.bytes['index.pck'],[exe+'.wasm']:C.bytes[exe+'.wasm']},
     args:['--audio-driver','Dummy'],persistentPaths:[],persistentDrops:false,gdextensionLibs:[],serviceWorker:'',
     unloadAfterInit:true,canvasResizePolicy:0,focusCanvas:false,experimentalVK:false,
     godotPoolSize:4,emscriptenPoolSize:8,onPrint:print,onPrintError:printError,
     onExit(code){if(finished)return;if(exitCode!==null||!Number.isInteger(code)){fail('exit_receipt_invalid');return;}exitCode=code;if(code!==0)fail('engine_failed_exit');else attemptFinish();}
   });
   // Exact actual Engine.startGame, not a mock or bridge. Both positive runtimes
   // explicitly use the same index.pck filename. No missing isolation live switch.
   const promise=engine.startGame();
   try{await promise;startFulfilled=true;checkHeap();
       if(route==='fault'){fail('missing_pack_unexpected_success');return;}
       attemptFinish();}
   catch(_){if(route==='fault'&&native===null){checkHeap();result('expected_failure','pack_start_rejected');}else fail('engine_start_rejected');}
  }catch(_){fail('engine_setup_error');}
 };
 document.head.appendChild(script);
})();
