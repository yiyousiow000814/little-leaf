'use strict';
// Exact shell presentation and startup JS in a synthetic DOM. No player profile,
// actual network, engine, SDK or storage is opened by these contract checks.
const assert = require('node:assert/strict');
const fs = require('node:fs'), path = require('node:path'), vm = require('node:vm');
const root = path.resolve(__dirname, '../..');
let checks = 0;
function check(condition, message) { assert(condition, message); checks++; }
function deferred() { let resolve, reject; const promise = new Promise((a, b) => { resolve = a; reject = b; }); return {promise, resolve, reject}; }
const flush = async () => { for (let n = 0; n < 10; n++) await Promise.resolve(); };
function element(id) {
  return {id, dataset: {}, attrs: {}, listeners: {}, hidden: false, complete: false, naturalWidth: 783,
    setAttribute(k, v) { this.attrs[k] = v; },
    removeAttribute(k) { delete this[k]; delete this.attrs[k]; },
    addEventListener(k, fn) { this.listeners[k] = fn; },
    remove() { this.removals = (this.removals || 0) + 1; },
    focus() { this.focused = true; }};
}
function harness(html, options = {}) {
  const scripts = Array.from(html.matchAll(/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g), m => m[1]);
  const presentation = scripts.find(s => s.includes('/* Little Leaf boot presentation only.'));
  const startup = scripts.find(s => s.includes('const GODOT_CONFIG = $GODOT_CONFIG;'));
  const ids = ['status', 'status-loading', 'status-label', 'status-detail', 'status-progress', 'status-splash', 'status-brand-fallback', 'canvas', 'status-error', 'status-retry'];
  const dom = Object.fromEntries(ids.map(id => [id, element(id)]));
  Object.assign(dom['status-progress'], {max: 1});
  dom['status-label'].textContent = 'Opening Little Leaf…';
  const events = [], timers = new Map(), game = deferred(); let nextTimer = 0;
  const document = {visibilityState: 'visible', listeners: {}, getElementById: id => dom[id],
    addEventListener(k, f) { this.listeners[k] = f; }, removeEventListener(k) { delete this.listeners[k]; }};
  const engine = {startGame(config) { events.push('engine'); engine.options = config; if (options.throwStart) throw Error('Engine failure'); return game.promise; },
    installServiceWorker: () => Promise.reject(Error('Service worker failed'))};
  function Engine(config) { if (options.throwConstructor) throw Error('Constructor failure'); events.push('construct'); check(config.persistentPaths.length === 0, 'IDBFS remains disabled'); return engine; }
  Engine.getMissingFeatures = () => { if (options.throwFeatures) throw Error('Feature detection failure'); return options.missing || []; };
  const context = {document, console: {error() {}}, Error, Number, Promise, navigator: {},
    location: {reload() { events.push('reload'); }},
    setTimeout(f, ms) { const id = ++nextTimer; timers.set(id, {f, ms}); return id; }, clearTimeout(id) {timers.delete(id);},
    __littleLeafVault: {boot() { events.push('vault'); return Promise.resolve(options.vault || {ok: true}); }},
    __littleLeafPreferences: {boot() { events.push('preferences'); return Promise.resolve(options.preferences || {ok: true}); }}};
  if (!options.noEngine) context.Engine = Engine;
  context.window = context;
  vm.createContext(context); vm.runInContext(presentation, context);
  return {context, dom, document, events, timers, engine, game, boot: context.LittleLeafBoot,
    start() {vm.runInContext(startup.replace('$GODOT_CONFIG', '{}').replace('$GODOT_THREADS_ENABLED', 'false'), context);}};
}
(async () => {
  for (const file of ['little_leaf_shell.html', 'little_leaf_crazygames_shell.html']) {
    const html = fs.readFileSync(path.join(root, 'platform/web', file), 'utf8');
    check(html.includes('background: #cce3e8;') && !html.includes('background-color: black'), file + ': branded initial background');
    check(!/#status\s*\{[^}]*visibility:\s*hidden/.test(html) && html.includes('alt="Little Leaf"'), file + ': branded loader visible before scripts');
    check(html.includes('src="$GODOT_SPLASH"') && html.includes('role="alert"') && html.includes('<noscript>'), file + ': exported art, error and no-JS fallback');
    check(html.includes('boot.openingSky={sky,blue,clouds}') && !html.includes('leafWind') && !html.includes('leafLoad'), file + ': stationary sky and bar before handoff');
    check(/id="status-label"[^>]*>Opening Little Leaf…<\/p>/.test(html) && /id="status-progress"[^>]*><\/progress>/.test(html) && html.includes('id="status-detail"'), file + ': one accessible initial activity indicator');
    if (file.includes('crazygames')) check(html.indexOf('id="status"') < html.indexOf('sdk.crazygames.com'), 'CrazyGames SDK does not block branded markup');
    for (const frameFirst of [true, false]) {
      const h = harness(html); h.start(); await flush();
      check(h.events.join(',') === 'construct,vault,preferences,engine', file + ': unchanged vault/preference/engine order');
      check(!h.dom.status.removals, 'startup begins covered');
      h.boot.artWarmup(2, 2, 2, 2);
      check(!('value' in h.dom['status-progress']) && h.dom['status-label'].textContent === 'Opening the café scene…', 'simultaneous atlas readiness does not finish loading');
      if (frameFirst) h.boot.firstFrameReady(); else {h.game.resolve(); await flush();}
      check(!h.dom.status.removals, 'one readiness event cannot uncover engine splash');
      check(h.dom['status-loading'].hidden===frameFirst, 'only a real first draw ends the cluster before reveal; engine-ready alone cannot');
      if (frameFirst) {h.game.resolve(); await flush();} else h.boot.firstFrameReady();
      check(!('value' in h.dom['status-progress']) && h.dom.status.removals === 1 && h.dom.canvas.attrs['aria-busy'] === 'false', 'both readiness orders reveal first rendered game');
      h.boot.firstFrameReady(); h.boot.engineReady(); h.boot.fail('late');
      check(h.dom.status.removals === 1 && !h.dom['status-error'].textContent && !h.timers.size, 'duplicate/late events harmless; no pending loader timer');
    }
    {
      const h = harness(html);
      const bar = h.dom['status-progress'];
      const detail = () => h.dom['status-detail'].textContent;
      h.boot.opening(); check(detail() === '', 'opening has no future-stage caption');
      h.boot.files(); check(detail() === '', 'download before its first count has no invented progress');
      h.boot.onProgress(0, 0); check(detail() === 'Waiting for game files.', 'no byte count yet');
      h.boot.onProgress(50, 200);
      check(bar.value === 50 && bar.max === 200 && detail() === '50 B of 200 B', 'known bytes advance only this transfer');
      h.boot.onProgress(20,200);check(bar.value===50,'stale bytes cannot rewind');
      h.boot.onProgress(120,300);check(!('value' in bar) && detail() === '120 B received','growing total no longer qualified for a percent');
      h.boot.onProgress(130,0);check(!('value' in bar) && detail() === '130 B received','unknown total remains indeterminate');
      h.boot.artWarmup(5,2,2,1);check(h.dom['status-label'].textContent==='Loading game files…','bad group counts ignored');
      h.boot.artWarmup(1,2,1,1);check(detail() === '1 of 2 groups ready' && bar.value===1 && bar.max===2 && bar.attrs['aria-label']==='Artwork groups ready, not total game loading','partial progress measures ready groups, not all loading');
      h.boot.artWarmup(1,3,2,2);check(detail() === '1 of 3 groups ready · Fallback artwork in use.', 'partial fallback remains explicit');
      h.boot.artWarmup(1,2,2,3);h.boot.engineReady();h.boot.onProgress(200,200);
      check(detail() === 'Fallback artwork in use · Waiting for the first scene to draw.', 'terminal fallback remains explicit');
      check(!('value' in bar) && bar.dataset.stage==='scene' && h.dom['status-label'].textContent==='Opening the café scene…' && !h.dom.status.removals,'scene waits with text, not a fictional bar');
      h.boot.artWarmup(1,3,1,4);h.boot.artWarmup(0,4,0,3);h.boot.onProgress(490,500);
      check(bar.dataset.stage==='artwork' && bar.value===1 && bar.max===3 && h.dom['status-label'].textContent==='Preparing café artwork…' && detail()==='Rechecking artwork: 1 of 3 groups ready','newer art recheck resumes real progress and rejects late observations');
      h.boot.artWarmup(3,3,3,5);check(bar.dataset.stage==='scene' && !('value' in bar) && detail()==='Waiting for the first scene to draw.','recovered art ends without an empty visual track');
      h.dom['status-splash'].listeners.error(); check(h.dom['status-splash'].hidden && !h.dom['status-brand-fallback'].hidden, 'failed logo retains Little Leaf text');
      h.boot.fail('<b>literal error</b>'); h.boot.engineReady(); h.boot.firstFrameReady();
      check(!h.dom.status.removals && h.dom.status.dataset.mode === 'notice', 'error cannot be hidden by late readiness');
      check(h.dom['status-error'].textContent === '<b>literal error</b>' && h.dom['status-retry'].focused, 'errors are safe text and keyboard reachable');
      h.dom['status-retry'].listeners.click(); check(h.events.join(',') === 'reload', 'retry only reloads');
    }
    {
      const h = harness(html);
      h.start(); await flush();
      const total = 896226082, bar = h.dom['status-progress'];
      for (const [count, expected] of [[999, '999 B'], [1000, '1.0 KB'], [1500, '1.5 KB'], [1e6, '1.0 MB'], [29569843, '29.6 MB']]) {
        h.engine.options.onProgress(count, total);
        check(h.dom['status-detail'].textContent === expected+' of 896.2 MB' && bar.value === count && bar.max === total, 'decimal size uses exact callback bytes');
      }
      check(h.dom['status-label'].textContent === 'Loading game files…' && h.dom['status-detail'].textContent === '29.6 MB of 896.2 MB', 'current download matches the player-facing report');
      h.engine.options.onProgress(total, total);
      check(h.dom['status-detail'].textContent === '896.2 MB of 896.2 MB' && h.dom['status-label'].textContent==='Game files received' && bar.value===total && bar.max===total && !h.dom.status.removals, 'confirmed byte stage stays full without asserting engine readiness');
      h.engine.options.onProgress(total,total);h.engine.options.onProgress(total,0);h.engine.options.onProgress(total-1,total);
      check(bar.value===total && bar.max===total && !h.dom['status-loading'].hidden,'duplicate and stale callbacks preserve confirmed completion until the actual handoff');
      h.engine.options.onProgress(1e9,0);
      check(h.dom['status-detail'].textContent === '1.0 GB received' && h.dom['status-label'].textContent==='Loading game files…' && !('value' in bar), 'unreported total has no percentage');
      h.engine.options.onProgress(1250000000,2e9);
      check(h.dom['status-detail'].textContent === '1.3 GB received' && !('value' in bar), 'changing total still shows received decimal units only');
      h.boot.engineReady();
      check(h.timers.size === 1 && [...h.timers.values()][0].ms === 45000, 'stalled first frame has diagnostic, not a timed reveal');
      h.document.visibilityState = 'hidden'; h.document.listeners.visibilitychange(); check(h.timers.size === 0, 'hidden tab does not time out');
      h.document.visibilityState = 'visible'; h.document.listeners.visibilitychange(); check(h.timers.size === 1, 'visible tab gets fresh first-frame window');
      [...h.timers.values()][0].f(); check(h.dom.status.dataset.mode === 'notice' && !h.dom.status.removals, 'stalled render shows actionable error instead of blank canvas');
    }
    for (const options of [{noEngine: true}, {missing: ['WebGL2']}, {throwConstructor: true}, {throwFeatures: true}, {throwStart: true}]) {
      const h = harness(html, options); h.start(); await flush();
      check(h.dom.status.dataset.mode === 'notice' && !h.dom.status.removals, 'engine/feature/startup failure retains branded error');
    }
    for (const which of ['vault', 'preferences']) {
      const h = harness(html, {[which]: {ok: false, error: 'Synthetic storage failure'}}); h.start(); await flush();
      if (file.includes('crazygames')) check(!h.events.includes('engine') && h.dom.status.dataset.mode === 'notice', 'CrazyGames bad ' + which + ' still blocks engine without fallback');
      else check(h.events.includes('engine'), 'ordinary Web retains in-game recovery for bad ' + which);
    }
  }
  // Execute the shipped begin/tick callbacks with an instrumented DOM. No pixel claim.
  const entry=fs.readFileSync(path.join(root,'platform/web/leaf/entry.js'),'utf8');
  const begin=entry.slice(entry.indexOf('  function begin('),entry.indexOf('  function stop()'));
  const tick=entry.slice(entry.indexOf('  function tick('),entry.indexOf('  function pin('));
  const smooth=entry.slice(entry.indexOf('  const smooth ='),entry.indexOf('  const lerp ='));
  for(const [innerWidth,innerHeight] of [[1360,880],[390,844],[844,390]]){
    for(const type of ['shown','missing','hidden','not-ready']){
      const events=[],cluster={get hidden(){return this._hidden;},set hidden(value){this._hidden=value;events.push('hide');},_hidden:type==='hidden'};
      const scene={ready:type!=='not-ready',innerWidth,innerHeight,playing:false,start:0,root:{style:{}},
        document:{getElementById(id){check(id==='status-loading','handoff touches the whole cluster, never the track');return type==='missing'?null:cluster;}},
        takeSky(){events.push('sky');},size(){events.push('size');},pin(){events.push('pin');},tick(){events.push('tick');}};
      vm.runInNewContext(begin+'; result=begin(0,0,1,1);',scene);
      check(!!scene.result===(type!=='not-ready'),'same ready gate');
      if(type==='not-ready'){check(!events.length && !cluster.hidden,'unready intro cannot hide loading');continue;}
      check(events.join(',')===(type==='missing'?'sky,size,pin,tick':'hide,sky,size,pin,tick') && scene.playing && scene.start===null,'cluster retired before first intro paint without a layout read or clone');
    }
    const style={};let paints=0;
    const scene={playing:true,start:null,raf:0,innerWidth,innerHeight,h:innerHeight,boot:{isConnected:false},title:{style:{}},welcome:{style:{}},sky:{style:{}},game:{style},
      scenery(){},flight(){paints++;},requestAnimationFrame:()=>1};
    vm.runInNewContext(smooth+tick+';tick(0);tick(1460);tick(2010);',scene);
    check(Math.abs(scene.welcome.style.opacity-.5)<1e-6 && scene.title.style.opacity===scene.welcome.style.opacity && paints===3,'actual title fade midpoint: no track is needed');
    vm.runInNewContext('tick(2561);',scene);
    check(scene.welcome.style.display==='none' && scene.title.style.display==='none' && paints===4,'leaf flight continues after original title fade');
  }
  // Exercise the full live entry. A late or rejected atlas must leave the
  // original loading sky intact until the engine draws its fallback cover.
  const index=fs.readFileSync(path.join(root,'platform/web/leaf/atlas.json'),'utf8');
  for(const mode of ['live','late','rejected','bad-index']){
    const pending=deferred(), calls=[];
    const pen=new Proxy({}, {get:(_,key)=>()=>{if(key==='drawImage')calls.push('paint');}});
    const make=()=>({...element(''),style:{},isConnected:true,append(){},prepend(){calls.push('sky');},
      remove(){this.isConnected=false;},getContext:()=>pen});
    const dom={canvas:make(),status:make(),'status-loading':make(),'status-splash':{decode:()=>Promise.resolve()}};
    dom.status.openingSky={sky:make(),blue:make(),clouds:[{e:make(),w:80,x:300,y:400,d:1}]};
    const scene={document:{body:make(),createElement:make,getElementById:id=>dom[id]},
      innerWidth:1360,innerHeight:880,window:{},Image:class{decode(){return pending.promise;}removeAttribute(){}},
      getComputedStyle:()=>({transform:'none'}),cancelAnimationFrame(){},requestAnimationFrame(fn){scene.tick=fn;return 1;}};
    vm.runInNewContext(entry,scene);
    const motion=scene.window.LittleLeafMotion;
    motion.prepare('',mode==='bad-index'?'invalid':index);
    if(mode==='live')pending.resolve();
    if(mode==='rejected')pending.reject(Error('unsupported image'));
    await flush();
    if(mode==='live'){
      dom.status.isConnected=false;
      check(motion.begin(.5,.1,.001,.001)&&calls.includes('sky'),'live entry takes the original sky');
      scene.tick(0);scene.tick(3250);
      check(dom.canvas.style.transform.startsWith('matrix3d('),'camera projects the live game surface');
      scene.tick(4900);
      check(dom.canvas.style.transform==='' && calls.filter(c=>c==='paint').length>1,'leaf continues over the settled game');
    }else{
      check(!motion.begin(.5,.1,.001,.001)&&!dom['status-loading'].hidden&&!calls.length,'unavailable artwork keeps the original loading cover');
    }
    motion.stop();pending.resolve();await flush();
    check(!scene.window.LittleLeafMotion && !motion.begin(.5,.1,.001,.001),'stopped flight cannot be resurrected by a late decode');
  }
  check(!entry.includes('leaf-loading-fade-track'),'intro cannot recreate a ghost track');
  for(const name of ['little_leaf_shell.html','little_leaf_crazygames_shell.html']){
    const html=fs.readFileSync(path.join(root,'platform/web',name),'utf8');
    check(html.includes('#status-loading[hidden], #status-progress[data-stage="scene"] { display: none; }') &&
      html.includes(':not([data-stage="scene"]) + .leaf-activity') && !html.includes('leaf-loading-fade-track'),
      'cluster, parent and indeterminate glint have no leftover track in scene or intro');
  }
  const project = fs.readFileSync(path.join(root, 'game/project.godot'), 'utf8');
  check(project.includes('boot_splash/image="res://assets/branding/little_leaf_approved_v3.png"'), 'native/export use approved source PNG');
  check(project.includes('boot_splash/minimum_display_time=0') && project.includes('boot_splash/bg_color=Color(0.8, 0.89, 0.91, 1)'), 'native splash is sky colored with no minimum delay');
  console.log(JSON.stringify({passed: true, checks, scope: 'Exact shell startup/presentation code in synthetic DOM; no real browser, native render or player storage claim.'}, null, 2));
})().catch(error => {console.error(error); process.exitCode = 1;});
