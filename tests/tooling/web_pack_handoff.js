'use strict';
// Run by the ordinary Web exporter on its exact postprocessed JS. Synthetic
// responses, genuine Preloader/startGame/MEMFS and bounded V8 Wasm fixtures.
// No browser, network, player data or performance claims.
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync(process.argv[2], 'utf8');
const digest = crypto.createHash('sha256').update(source).digest('hex');
const mode = process.argv[3] || '';
const historical = mode === '--historical-v1';
const errorHistorical = mode === '--historical-error-forward';
assert(process.argv.length === 3 || (process.argv.length === 4 && (historical || errorHistorical)), 'Unknown launcher test mode');
assert.equal(digest, historical ? '5abe120f7bbdf6f3090fe8b29b9e95ea8e5015bd0630c3d69785b342bc603d40' :
  (errorHistorical ? 'f336c31dc3ac0e61737d599d65aaf9e764a1bc94165c864b152f36487bbe7444' : 'd2cfafbb7cd83a7fe09a103b598d02ad0b8edbf1c54626dcdf97a57df213f48b'));


function objectDefinition(name) {
  // Minified object boundaries are generator-specific; the full digest above is mandatory.
  const start = source.indexOf('var ' + name + '={');
  assert(start >= 0, name);
  const end = /\};(?:var |function |const |class |async function )/g;
  end.lastIndex = start;
  for (let match; (match = end.exec(source));) {
    const fragment = source.slice(start, match.index + 2);
    try { new vm.Script(fragment); return fragment; } catch { /* nested boundary */ }
  }
  throw Error('Unrecognized definition: ' + name);
}
function section(from, to) {
  const a = source.indexOf(from), b = source.indexOf(to, a);
  assert(a >= 0 && b > a, from);
  return source.slice(a, b);
}
const definitions = ['PATH', 'PATH_FS', 'ERRNO_CODES', 'MEMFS', 'FS', 'GodotFS'].map(objectDefinition);
const compiled = new vm.Script([
  ...definitions, 'FS.nameTable=new Array(4096); FS.mount(MEMFS, {}, "/");',
  section('const Preloader =', '\n};') + '\n};',
  section('const Engine = (function ()', "if (typeof window !== 'undefined')"),
  '({Engine, FS, GodotFS})'
].join('\n'));
const config = class {
  constructor(c) { Object.assign(this, c); this.args=[]; this.gdextensionLibs=[]; }
  update(c) { Object.assign(this, c || {}); }
  getGodotConfig() { return {}; }
};
async function checkCase(name, canMove) {
  let requests = 0, calls = 0, copies = [], bytes = [7, 8, 9, 10];
  const pack = name === 'custom-path' ? 'custom.pck' : 'index.pck';
  const exe = name === 'custom-exe' ? 'custom' : 'index';
  const {Engine, FS, GodotFS} = compiled.runInNewContext({
    assert: assert.ok, runtimeInitialized: false, Module: {}, ERRNO_MESSAGES: {},
    IDBFS: {}, TTY: {}, HEAP8: new Int8Array(1), Uint8Array, ArrayBuffer,
    Response, ReadableStream, Features: {}, InternalConfig: config,
    requestAnimationFrame() {}, setTimeout(fn) { fn(); },
    fetch: async () => {
      requests++;
      if (name === 'failure' || (name === 'retry' && requests === 1))
        return new Response(null, {status:404});
      const response = new Response(Uint8Array.from(bytes), {status:name === 'range' ? 206 : 200});
      if (name === 'redirect') Object.defineProperty(response, 'redirected', {value:true});
      return response;
    }
  });
  const engine = new Engine({executable:exe, mainPack:pack, fileSizes:{[pack]:name === 'short' ? 8 : 4}});
  engine.init = async () => {engine.rtenv = {
    initConfig() {}, callMain() { calls++; },
    copyToFS(path, buffer, owned = false) {
      GodotFS.copy_to_fs(path, buffer, owned);
      copies.push([owned, buffer.byteLength === 0]);
    }
  };};
  engine.installServiceWorker = () => {};
  let dest = pack, expected = bytes;
  if (['external-buffer','external-view','external-url'].includes(name)) {
    const donor = Uint8Array.from(bytes);
    if (name === 'external-url') await engine.preloadFile('index.pck', pack, true);
    else {
      dest='user.bin';
      if (name === 'external-view') expected=[8,9];
      await engine.preloadFile(name === 'external-view' ? donor.subarray(1,3) : donor.buffer, dest, true);
    }
    await engine.start(); donor[1]=77;
  } else if (name === 'failure') {
    await assert.rejects(engine.startGame()); assert.equal(requests,4); assert.equal(calls,0);
    assert.deepEqual(copies,[]); return;
  } else {
    await engine.startGame();
    if (name === 'second-start') {bytes=[11,12,13,14]; expected=bytes; await engine.startGame();}
  }
  assert.deepEqual(Array.from(FS.lookupPath(dest).node.contents), expected, name);
  const eligible = ['normal','second-start','retry'].includes(name);
  assert.equal(calls, name === 'second-start' ? 2 : 1);
  assert(copies.every(([o,detached]) => o === eligible && detached === (eligible && canMove)), name);
}
(async () => {
  const descriptor=Object.getOwnPropertyDescriptor(ArrayBuffer.prototype,'transfer');
  // This Node process is disposable. Exercise the compliant branch even on a
  // tooling host without a native transfer; Chrome Play remains the actual browser.
  const native = descriptor?.value || function() { return structuredClone(this,{transfer:[this]}); };
  const modes = {usable:native, missing:undefined,
    copyOnly:function(){return this.slice(0);},
    refusedProbe:function(){throw Error('unavailable');},
    refusedReal:function(){if(this.byteLength!==2)throw Error('refused');return native.call(this);}
  };
  const cases=['normal','second-start','retry','failure','short','range','redirect','custom-exe','custom-path','external-buffer','external-view','external-url'];
  try {
    for (const [mode, value] of Object.entries(modes)) {
      Object.defineProperty(ArrayBuffer.prototype,'transfer',{configurable:true,writable:true,value});
      for (const name of cases) await checkCase(name, mode === 'usable');
    }
  } finally {
    if (descriptor) Object.defineProperty(ArrayBuffer.prototype,'transfer',descriptor);
    else delete ArrayBuffer.prototype.transfer;
  }
  let successorChecks = 0;
  if (!historical) {
    const successor = require('./web_pack_loader_successor.js');
    if (!errorHistorical) successorChecks += await successor.exactBodyChecks(source);
    successorChecks += await successor.errorForwardChecks(source);
    successorChecks += await successor.instantiateCallbackChecks(source);
  }
  console.log(JSON.stringify({status:'passed',export_js_sha256:digest,cases:cases.length,capability_modes:Object.keys(modes),successor_checks:successorChecks,scope:'Node loader protocol; no browser or timing'}));
})().catch(e=>{console.error(e);process.exitCode=1;});
