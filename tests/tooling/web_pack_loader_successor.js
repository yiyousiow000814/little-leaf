'use strict';
const assert=require('node:assert/strict'),crypto=require('node:crypto'),vm=require('node:vm'),{performance}=require('node:perf_hooks');
async function errorForwardChecks(source) {
  const section=(from,to)=>{const a=source.indexOf(from),b=source.indexOf(to,a);assert(a>=0&&b>a,from);return source.slice(a,b)};
  const script=new vm.Script(section('const Preloader =','\n};')+'\n};\n'+section('const Engine = (function ()',"if (typeof window !== 'undefined')")+'\nEngine;');
  const payload=Uint8Array.of(0,97,115,109,1,0,0,0,1,5,1,96,0,1,127,3,2,1,0,7,10,1,6,97,110,115,119,101,114,0,0,10,6,1,4,0,65,7,11);
  const terminal=['http-503','fetch-abort','stream-abort','invalid-wasm','config-throw','module-throw','module-reject','fs-throw','fs-reject','pck-always-abort'];
  const positive=['pck-first-abort','503-then-ok','public','second-start','resolved-fs-note'];
  for(const fault of [...terminal,...positive]){
    let pck=0,wasm=0,started=0,owned=0;const originalError=new Error(fault);
    const Config=class{constructor(c){Object.assign(this,c);this.args=[];this.gdextensionLibs=[];}update(c){Object.assign(this,c||{})}getModuleConfig(path,response){if(fault==='config-throw')throw originalError;return{response}}getGodotConfig(){return{}}};
    const fetch=async path=>{
      if(path==='index.pck'){
        pck++;
        if(fault==='pck-always-abort'||(fault==='pck-first-abort'&&pck===1))return new Response(new ReadableStream({start(c){c.error(originalError)}}),{headers:{'content-length':'3'}});
        return new Response(Uint8Array.of(5,7,9),{headers:{'content-length':'3'}});
      }
      assert.equal(path,'index.wasm');wasm++;
      if(fault==='http-503'||(fault==='503-then-ok'&&wasm===1))return new Response(null,{status:503});
      if(fault==='fetch-abort')throw originalError;
      if(fault==='stream-abort'){
        let sent=false;return new Response(new ReadableStream({pull(c){if(!sent){sent=true;c.enqueue(payload.subarray(0,4));}else c.error(originalError)}}),{headers:{'content-type':'application/wasm'}});
      }
      return new Response(fault==='invalid-wasm'?Uint8Array.of(0,97,115,109,2,0,0,0):payload,{headers:{'content-type':'application/wasm'}});
    };
    const Godot=({response})=>{
      if(fault==='module-throw')throw originalError;
      return WebAssembly.compileStreaming(response).then(async binary=>{
        const i=await WebAssembly.instantiate(binary,{});assert.equal(i.exports.answer(),7);
        if(fault==='module-reject')throw originalError;
        return {
          initFS(){if(fault==='fs-throw')throw originalError;if(fault==='fs-reject')return Promise.reject(originalError);return Promise.resolve(fault==='resolved-fs-note'?'diagnostic':undefined);},
          initConfig(){},copyToFS(path,buffer,isOwned){assert.equal(path,'index.pck');assert.deepEqual([...new Uint8Array(buffer)],[5,7,9]);assert.equal(isOwned,true);owned++},
          callMain(){started++}
        };
      });
    };
    const Engine=script.runInNewContext({Response,ReadableStream,ArrayBuffer,Uint8Array,WeakSet,Features:{},fetch,Godot,InternalConfig:Config,requestAnimationFrame(){},setTimeout(f,n){return setTimeout(f,n===1000?0:n)},navigator:{}});
    const engine=new Engine({executable:'index',fileSizes:{'index.wasm':payload.length,'index.pck':3},persistentPaths:[],unloadAfterInit:true,gdextensionLibs:[]});
    let publicLoad;if(fault==='public')publicLoad=Engine.load('index',payload.length);
    // The timeout is a harness-only failure; production preserves retry semantics.
    let timer;
    const observed=await Promise.race([engine.startGame().then(()=>({ok:true}),e=>({ok:false,error:e})),new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('loader did not settle: '+fault)),2000)})]).finally(()=>clearTimeout(timer));
    if(terminal.includes(fault)){assert.equal(observed.ok,false,fault);assert.equal(started,0);assert.equal(owned,0);assert(observed.error);if(['config-throw','module-throw','module-reject','fs-throw','fs-reject','fetch-abort','pck-always-abort'].includes(fault))assert.equal(observed.error,originalError);if(fault==='http-503'||fault==='fetch-abort')assert.equal(wasm,4);if(fault==='pck-always-abort')assert.equal(pck,4);}
    else {assert.equal(observed.ok,true);if(fault==='second-start')await engine.startGame();assert.equal(started,fault==='second-start'?2:1);assert.equal(started,owned);if(fault==='pck-first-abort')assert.equal(pck,2);if(fault==='503-then-ok')assert.equal(wasm,2);}
    if(publicLoad)assert.deepEqual(new Uint8Array(await(await publicLoad).arrayBuffer()),payload);
  }
  return terminal.length+positive.length;
}

// Real V8 WebAssembly with the actual generated Engine.init, InternalConfig,
// and Emscripten createWasm callback body together. Only the browser-specific
// host around createWasm is replaced in this Node protocol fixture.
async function instantiateCallbackChecks(source) {
  const section=(from,to)=>{const a=source.indexOf(from),b=source.indexOf(to,a);assert(a>=0&&b>a,from);return source.slice(a,b)};
  const createWasm=section('async function createWasm(){','class ExitStatus');
  const engine=section('const Preloader =','\n};')+'\n};\n'+section('const InternalConfig =','const Engine = (function ()')+section('const Engine = (function ()',"if (typeof window !== 'undefined')")+'\nEngine;';
  const adapter="var Module,wasmExports,wasmBinaryFile,wasmBinary;function getWasmImports(){return __imports;}function assignWasmExports(e){__assign(e);}function updateMemoryViews(){__update();}";
  const script=new vm.Script(adapter+createWasm+"function Godot(config){Module=config;return createWasm().then(()=>({initFS:()=>__fs()}));}"+engine);
  const good=Uint8Array.of(0,97,115,109,1,0,0,0,1,5,1,96,0,1,127,3,2,1,0,7,10,1,6,97,110,115,119,101,114,0,0,10,6,1,4,0,65,7,11);
  const invalid=Uint8Array.of(0,97,115,109,2,0,0,0);
  // Valid binary that imports one function; deliberately missing host function
  // creates a genuine V8 LinkError, not a synthetic rejected Godot promise.
  const importsMissing=Uint8Array.of(0,97,115,109,1,0,0,0,1,5,1,96,0,1,127,2,15,1,3,101,110,118,7,109,105,115,115,105,110,103,0,0,7,10,1,6,97,110,115,119,101,114,0,0);
  const cases=['valid','valid-fallback','malformed','malformed-fallback','link-error','link-error-fallback','reader-abort','reader-abort-fallback','callback-throw','callback-throw-fallback','sync-instantiator-throw'];
  const deadline=async (promise,label)=>{
    let timer;return Promise.race([promise,new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('unset WebAssembly callback: '+label)),2000)})]).finally(()=>clearTimeout(timer));
  };
  for(const test of cases){
    const fallback=test.endsWith('fallback'),bytes=test.startsWith('malformed')?invalid:test.startsWith('link-error')?importsMissing:good;
    let requests=0,assigned=0,updated=0,fsReady=0;
    const injectedError=new Error(test);
    const fetch=async path=>{
      assert.equal(path,'index.wasm');requests++;
      if(test.startsWith('reader-abort')){
        let sent=false;return new Response(new ReadableStream({pull(c){if(!sent){sent=true;c.enqueue(good.subarray(0,8))}else c.error(injectedError)}}),{headers:{'content-type':'application/wasm','content-length':String(good.length)}});
      }
      return new Response(bytes,{headers:{'content-type':'application/wasm','content-length':String(bytes.length)}});
    };
    const W=test==='sync-instantiator-throw'?{instantiateStreaming(){throw injectedError},instantiate:WebAssembly.instantiate.bind(WebAssembly)}:
      fallback?{instantiateStreaming:undefined,instantiate:WebAssembly.instantiate.bind(WebAssembly)}:WebAssembly;
    const Engine=script.runInNewContext({assert:assert.ok,Features:{},err(){},fetch,Response,ReadableStream,ArrayBuffer,Uint8Array,WeakSet,WebAssembly:W,requestAnimationFrame(){},setTimeout(f,n){return setTimeout(f,n===1000?0:n)},navigator:{},console,
      __imports:{env:{}},__assign(e){assigned++;if(test.startsWith('callback-throw'))throw injectedError;assert.equal(e.answer(),7);},__update(){updated++;},__fs(){fsReady++;return Promise.resolve();}});
    const engine=new Engine({executable:'index',fileSizes:{'index.wasm':bytes.length},persistentPaths:[],unloadAfterInit:true,onProgress(){},onPrint(){},onPrintError(){}});
    const result=await deadline(engine.init('index').then(()=>({ok:true}),error=>({ok:false,error})),test);
    assert.equal(result.ok,test.startsWith('valid'),test);
    assert.equal(requests,1);
    if(result.ok)assert.deepEqual([assigned,updated,fsReady],[1,1,1]);
    else {
      assert.equal(fsReady,0);
      if(test.startsWith('malformed'))assert.equal(result.error.name,'CompileError');
      if(test.startsWith('link-error'))assert.equal(result.error.name,'LinkError');
      if(test.startsWith('callback-throw')||test==='sync-instantiator-throw')assert.equal(result.error,injectedError);
    }
  }
  // Preserve Emscripten's callback-only custom Module API, and observe an
  // explicit returned thenable rejection without requiring a custom callback
  // to change its existing synchronous-object return convention.
  const legacyScript=new vm.Script(adapter+createWasm+';createWasm;');
  const {instance,module}=await WebAssembly.instantiate(good,{});
  for(const mode of ['legacy-sync','legacy-async','returned-promise-reject']){
    let assigned=0,updated=0;
    const fault=new Error(mode),Module={instantiateWasm(_imports,onSuccess){
      if(mode==='returned-promise-reject')return Promise.reject(fault);
      if(mode==='legacy-sync')onSuccess(instance,module);
      else queueMicrotask(()=>onSuccess(instance,module));
      return {};
    }};
    const f=legacyScript.runInNewContext({assert:assert.ok,Module,err(){},__imports:{},__assign(e){assigned++;assert.equal(e.answer(),7);},__update(){updated++;}});
    const got=await deadline(f().then(e=>({ok:true,e}),error=>({ok:false,error})),mode);
    if(mode==='returned-promise-reject'){assert.equal(got.ok,false);assert.equal(got.error,fault);assert.equal(assigned,0);}
    else{assert.equal(got.ok,true);assert.equal(got.e.answer(),7);assert.deepEqual([assigned,updated],[1,1]);}
  }
  return cases.length+3;
}

module.exports={errorForwardChecks,instantiateCallbackChecks};
