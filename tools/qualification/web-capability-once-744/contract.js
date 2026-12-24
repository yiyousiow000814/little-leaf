'use strict';
(function(root,factory){
 const api=factory();
 if(typeof module==='object' && module.exports)module.exports=api;
 else Object.defineProperty(root,'LLPrivateCapability',{value:Object.freeze(api),writable:false,configurable:false});
})(globalThis,function(){
 const data=[
  ['chair',94434,'e50aab40cf0116650b0840fd8768f466d55399439e5abaeeac9d0727fc645edf'],
  ['cook',57491,'988d103849e995b4e128d7b56128cef760c369996f535abb7ac39f4ee7822afd'],
  ['fox-walk',62634,'275de2f58005302637431ec0930f87b1bd20a2a758a0663c1abf2d77811b0582'],
  ['service',327184,'e6211c52a674ba26b81373f323d71e86483b49d2c38d81888c1324f46e1f2780']
 ];
 const texture='abb8628f5512ffaf557571d6dfb745606d1643d6eaf2b646a59d14bacd1f29d4';
 const modeNames=['normal','threaded','fallback','reject','fault'];
 const bytes={'index.pck':1776056,'index.wasm':37700666,'threaded-index.wasm':37024354};
 const own=(x,k)=>Object.prototype.hasOwnProperty.call(x,k);
 // Private diagnostic protocol. Only closed, reviewed categories and source
 // sites may leave the synthetic page. No raw stderr text/path/URL or stack.
 const engineDiagnosticPrefix='LL_PRIVATE_ENGINE_DIAG:';
 const diagnosticLimit=12;
 const diagnosticPhases=['before_runtime','before_native','after_native','after_exit'];
 const diagnosticCategories=['script','thread_lifecycle','worker_pool','render_lifecycle','webgl','resource_lifetime','audio','filesystem','wasm','other_engine'];
 const diagnosticFiles=['thread.cpp','core_bind.cpp','worker_thread_pool.cpp','object.cpp','memory.cpp','ref_counted.cpp','main.cpp','web_main.cpp','os_web.cpp','display_server_web.cpp','rendering_server_default.cpp','rendering_server.cpp','resource_loader.cpp','gdscript.cpp','gdscript_vm.cpp','scene_tree.cpp','node.cpp','audio_driver_web.cpp','audio_server.cpp','paged_allocator.h'];
 const diagnosticFunctions=['wait_to_finish','_start_func','callback','finish','finalize','cleanup','cleanup_thread','thread_exit','_thread_exit','cleanup_after_sync','exit_callback','unref','~Thread','~WorkerThreadPool','_draw_completed','_process','_notification','propagate_notification','_flush_queue','sync','_thread_func','_destroy','_free','free','free_rid','_cleanup','_exit_tree','is_alive','_thread_cleanup','_render_loop','_finalize_thread','_finish','terminate','deinit','shutdown','join','initialize','parse','get_image','start','add_task','add_group_task','call'];
 function classifyEngineDiagnostic(raw){
  const m=String(raw).slice(0,4096);
  // Classification is informative only: the pre-existing full-string
  // ERROR-prefix test remains the independent sticky failure predicate.
  if(/Thread object|wait_to_finish|Thread must have been started|Threads can't wait to finish|waiting to finish on a thread that was never started/i.test(m))return 'thread_lifecycle';
  if(/WorkerThreadPool|thread pool (?:is )?exhausted/i.test(m))return 'worker_pool';
  if(/render(?:ing)? thread|RenderingServer/i.test(m))return 'render_lifecycle';
  if(/WebGL|GLctx|context lost/i.test(m))return 'webgl';
  if(/ObjectDB|resources? still in use|pages? (?:still )?in use|leaked instance/i.test(m))return 'resource_lifetime';
  if(/AudioWorklet|AudioDriver|AudioServer|AudioContext|Input chunk is too big/i.test(m))return 'audio';
  if(/IDBFS|FS\.sync|file system|filesystem/i.test(m))return 'filesystem';
  if(/WebAssembly|wasm runtime|emscripten/i.test(m))return 'wasm';
  return /(^|\b)SCRIPT ERROR:/.test(m)?'script':'other_engine';
 }
 function diagnosticSite(raw){
  const m=/(?:^|\n)\s*at:\s*([A-Za-z_~][A-Za-z0-9_~:]{0,70})\s*\(([A-Za-z0-9_./-]{1,200}):(\d{1,6})\)/.exec(String(raw).slice(0,4096));
  if(!m)return null;
  const file=m[2].split('/').pop();
  if(!diagnosticFiles.includes(file))return null;
  const func=m[1].split('::').pop(),line=Number(m[3]);
  if(!Number.isInteger(line)||line<1||line>999999)return null;
  return [file,diagnosticFunctions.includes(func)?func:null,line];
 }
 function validEngineDiagnostic(e){
  if(!Array.isArray(e)||e.length!==6||e[0]!==1||!Number.isInteger(e[1])||e[1]<1||e[1]>diagnosticLimit+1||!diagnosticPhases.includes(e[3])||typeof e[4]!=='boolean')return false;
  const d=e[5];
  if(e[2]==='overflow')return e[1]===diagnosticLimit+1&&d===null;
  if(e[1]>diagnosticLimit)return false;
  if(e[2]==='error')return Array.isArray(d)&&d.length===2&&['script','engine'].includes(d[0])&&diagnosticCategories.includes(d[1]);
  if(e[2]==='site')return Array.isArray(d)&&d.length===4&&Number.isInteger(d[0])&&d[0]>=1&&d[0]<e[1]&&diagnosticFiles.includes(d[1])&&(d[2]===null||diagnosticFunctions.includes(d[2]))&&Number.isInteger(d[3])&&d[3]>=1&&d[3]<=999999;
  if(e[2]==='exit')return Number.isInteger(d)&&d>=-2147483648&&d<=2147483647&&e[3]==='after_exit';
  return false;
 }
 function emptyEngineDiagnostics(){return {events:[],invalid:false,overflow:false};}
 function observeEngineDiagnostic(record,text){
  if(typeof text!=='string'||!text.startsWith(engineDiagnosticPrefix))return;
  if(record.invalid||record.overflow||text.length>512){record.invalid=true;return;}
  let e;try{e=JSON.parse(text.slice(engineDiagnosticPrefix.length));}catch(_){record.invalid=true;return;}
  if(!validEngineDiagnostic(e)||e[1]!==record.events.length+1){record.invalid=true;return;}
  const previous=record.events[record.events.length-1];
  if(previous&&(diagnosticPhases.indexOf(e[3])<diagnosticPhases.indexOf(previous[3])||(previous[4]&&!e[4]))){record.invalid=true;return;}
  if(e[2]==='site'&&(record.events[e[5][0]-1]?.[2]!=='error'||record.events.some(x=>x[2]==='site'&&x[5][0]===e[5][0]))){record.invalid=true;return;}
  if(e[2]==='overflow'){record.overflow=true;return;}
  if(e[2]==='exit'&&(!record.events.some(x=>x[2]==='error')||record.events.some(x=>x[2]==='exit'))){record.invalid=true;return;}
  // Canonical newly allocated, closed values only. No retained raw text.
  record.events.push(e);
 }
 function verifyEngineDiagnostics(record,route){
  if(!record||record.invalid!==false||record.overflow!==false||!Array.isArray(record.events)||record.events.length>diagnosticLimit)return false;
  const checked=emptyEngineDiagnostics();
  for(const e of record.events)observeEngineDiagnostic(checked,engineDiagnosticPrefix+JSON.stringify(e));
  if(checked.invalid||checked.overflow||checked.events.length!==record.events.length)return false;
  // The negative missing-pack route retains its original expected failure
  // semantics. A late genuine engine error can never bless a positive route.
  return route==='fault'||checked.events.length===0;
 }

 function select(route,c){
  if(!modeNames.includes(route)||!c||['secure','top','isolated','sab','fetch','loopback'].some(k=>typeof c[k]!=='boolean'))return {kind:'error',reason:'bad_capability_record'};
  if(!c.secure||!c.top||!c.loopback||!c.fetch)return {kind:'error',reason:'missing_local_secure_capability'};
  if(route==='threaded')return c.isolated&&c.sab?{kind:'start',mode:'worker',exe:'threaded-index',reason:'isolated_opt_in'}:{kind:'error',reason:'threaded_isolation_missing'};
  // These routes are deliberately not isolated. Unexpected header behavior
  // must not be interpreted as a passing negative or fallback.
  if(c.isolated)return {kind:'error',reason:'unexpected_isolation'};
  if(route==='reject')return {kind:'blocked',reason:'missing_isolation_before_engine'};
  if(route==='fallback')return {kind:'start',mode:'serial',exe:'index',reason:'serial_fallback_no_isolation'};
  if(route==='fault')return {kind:'start',mode:'serial',exe:'index',reason:'missing_pack_negative'};
  return {kind:'start',mode:'serial',exe:'index',reason:'normal'};
 }
 const nativeKeys=['callbacks_before_release','completed_callbacks','compute_thread','data','draws','headless','main_thread','mode','ok','schema','terminal_joins','texture_rgba_sha','threads','unfinished_joins','web','worklet_readiness'].sort();
 function verifyWorkletReadiness(r){
  if(!r||typeof r!=='object'||Array.isArray(r)||JSON.stringify(Object.keys(r).sort())!==JSON.stringify(['driver','gesture_received','intervals'])||r.driver!=='AudioWorklet'||typeof r.gesture_received!=='boolean'||!Array.isArray(r.intervals)||r.intervals.length!==4)return false;
  let last=0,first=0;
  for(const pair of r.intervals){
   if(!Array.isArray(pair)||pair.length!==2||!pair.every(Number.isSafeInteger)||pair[0]<=last||pair[1]<pair[0]||pair[1]>600000001)return false;
   if(first===0)first=pair[0];
   last=pair[1];
  }
  return last-first<=10000000;
 }
 function verifyNative(r,mode){
  if(!r||typeof r!=='object'||Array.isArray(r)||JSON.stringify(Object.keys(r).sort())!==JSON.stringify(nativeKeys))return false;
  if(r.ok!==true||r.schema!==1||r.web!==true||r.headless!==false||r.mode!==mode||
       (mode!=='worker'&&mode!=='serial')||r.threads!==(mode==='worker')||
       !Number.isInteger(r.draws)||r.draws<1||r.draws>6000||
       r.callbacks_before_release!==3||!Number.isInteger(r.completed_callbacks)||r.completed_callbacks<3||r.completed_callbacks>6000||
       r.unfinished_joins!==0||!verifyWorkletReadiness(r.worklet_readiness)||r.texture_rgba_sha!==texture||JSON.stringify(r.data)!==JSON.stringify(data))return false;
  if(typeof r.main_thread!=='string'||typeof r.compute_thread!=='string'||!/^\d{1,20}$/.test(r.main_thread)||!/^\d{1,20}$/.test(r.compute_thread))return false;
  return mode==='worker'?r.main_thread!==r.compute_thread&&r.terminal_joins===1:r.main_thread===r.compute_thread&&r.terminal_joins===0;
 }
 function heapKind(rtenv){
  // Read only the kind of an actual exported Emscripten view's backing buffer,
  // never any bytes or private memory contents.
  const view=rtenv?.HEAPU8;
  if(!view||!ArrayBuffer.isView(view))return 'unavailable';
  const t=Object.prototype.toString.call(view.buffer);
  if(t==='[object SharedArrayBuffer]')return 'shared';
  if(t==='[object ArrayBuffer]')return 'unshared';
  return 'unavailable';
 }
 function verifyFinal(r,route){
  if(!r||r.schema!==1||r.route!==route||!r.capabilities)return false;
  const s=select(route,r.capabilities);
  if(s.kind==='blocked')return r.status==='blocked'&&r.reason===s.reason&&r.runtimeLoaded===false&&r.native===null&&r.startFulfilled===false&&r.engineFeatureCheck===false&&r.heap==='unavailable'&&r.exitCode===null&&r.engineErrors===0;
  if(s.kind!=='start')return false;
  if(route==='fault')return r.status==='expected_failure'&&r.reason==='pack_start_rejected'&&r.runtimeLoaded===true&&r.native===null&&r.startFulfilled===false&&r.engineFeatureCheck===true&&['unavailable','unshared'].includes(r.heap);
  return r.status==='ready'&&r.reason===s.reason&&r.runtimeLoaded===true&&r.startFulfilled===true&&r.exitCode===0
   &&r.engineFeatureCheck===true&&r.heap===(s.mode==='worker'?'shared':'unshared')&&verifyNative(r.native,s.mode)&&r.engineErrors===0;
 }
 return {select,heapKind,verifyNative,verifyFinal,bytes,data,texture,modeNames,engineDiagnosticPrefix,diagnosticLimit,classifyEngineDiagnostic,diagnosticSite,validEngineDiagnostic,emptyEngineDiagnostics,observeEngineDiagnostic,verifyEngineDiagnostics,verifyWorkletReadiness};
});
