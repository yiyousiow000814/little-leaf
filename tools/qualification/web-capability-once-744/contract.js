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
 const bytes={'index.pck':1774088,'index.wasm':37700666,'threaded-index.wasm':37024354};
 const own=(x,k)=>Object.prototype.hasOwnProperty.call(x,k);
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
 const nativeKeys=['callbacks_before_release','completed_callbacks','compute_thread','data','draws','headless','main_thread','mode','ok','schema','terminal_joins','texture_rgba_sha','threads','unfinished_joins','web'].sort();
 function verifyNative(r,mode){
  if(!r||typeof r!=='object'||Array.isArray(r)||JSON.stringify(Object.keys(r).sort())!==JSON.stringify(nativeKeys))return false;
  if(r.ok!==true||r.schema!==1||r.web!==true||r.headless!==false||r.mode!==mode||
       (mode!=='worker'&&mode!=='serial')||r.threads!==(mode==='worker')||
       !Number.isInteger(r.draws)||r.draws<1||r.draws>6000||
       r.callbacks_before_release!==3||!Number.isInteger(r.completed_callbacks)||r.completed_callbacks<3||r.completed_callbacks>6000||
       r.unfinished_joins!==0||r.texture_rgba_sha!==texture||JSON.stringify(r.data)!==JSON.stringify(data))return false;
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
 return {select,heapKind,verifyNative,verifyFinal,bytes,data,texture,modeNames};
});
