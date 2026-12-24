'use strict';
const {sourcePath}=require('../tooling/source_paths.js');
// Short interactive guide, then an independent natural-service regression.
// Empty origin, normal wall time, real input throughout.
// No fixtures, runtime hooks, launch flags, artificial guests, ticks or rewards.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const cp = require('node:child_process');
const {hash, canonical, verifyExport, normalizedText} = require('../rendering/wall_compatibility_helpers');
const {watch: watchLoading} = require('./loading_visual_observer');
const root = path.resolve(__dirname, '../..');
const VIEWPORT = {width: 1360, height: 880};
const SERVICE_MS = 220000, CUE_MS = 25000, SAVE_MS = 30000;
const COMPLETION_MS = CUE_MS * 2 + SAVE_MS;

const ORDER_MS = 90000, PAYMENT_MS = 330000, STALL_MS = 150000;

// A completed tutorial can have spent most of its five minutes in Decorate,
// where normal service is paused. A slow software renderer must still show a
// progressing guest and a genuine payment within a separate fixed wall budget.
function paymentObserver(order, now = Date.now) {
  const guest = order.guests.find(g => g.seated && order.orders.includes(g.id));
  assert(guest, 'Payment observation needs an existing seated order');
  let progress = now(), phase = guest.phase, elapsed = guest.elapsed;
  return state => {
    const t = now();
    assert(t - progress < STALL_MS, 'No guest progress before payment deadline');
    if (state.served > order.served) return true;
    const current = state.guests.find(g => g.id === guest.id);
    if (current && (current.phase !== phase || current.elapsed > elapsed)) {
      progress = t;
      phase = current.phase;
      elapsed = current.elapsed;
    }
    return false;
  };
}

function flowBudget(started, now = Date.now, hardDeadline = Infinity, serviceMs = SERVICE_MS) {
  const serviceDeadline = Math.min(started + serviceMs, hardDeadline);
  const overallDeadline = Math.min(started + serviceMs + COMPLETION_MS, hardDeadline);
  let phaseDeadline = serviceDeadline, completing = false;
  const budget = {
    deadline: limit => Math.min(phaseDeadline, overallDeadline, now() + limit),
    remaining(deadline = phaseDeadline) {
      const left = Math.min(deadline, phaseDeadline, overallDeadline) - now();
      assert(left > 0, 'Fresh tutorial ' + (completing ? 'completion' : 'service') + ' deadline exceeded');
      return left;
    },
    startCompletion() {
      assert(!completing, 'Completion allowance cannot be restarted');
      budget.remaining(); // The initial observation phase must finish within its fixed cap.
      completing = true;
      phaseDeadline = Math.min(overallDeadline, now() + COMPLETION_MS);
      return phaseDeadline;
    },
  };
  return budget;
}

// Three real inputs, one durable acknowledgement per input. Startup, focus,
// screenshots and OCR still share the original cumulative 100s allowance.
// Only actual, successful acknowledgement time is credited back to that allowance.
function keyboardBudget(start, now = Date.now) {
  const actions = ['open', 'staff', 'staff_done'], uiMs = 4 * CUE_MS;
  const hard = start + uiMs + actions.length * SAVE_MS;
  const stop = new AbortController(), timings = [];
  let acknowledgedMs = 0, next = 0, active = null;
  const phaseEnd = () => Math.min(hard, active ? active.enter_ms + start + SAVE_MS : start + uiMs + acknowledgedMs);
  const budget = {
    timings, signal: stop.signal,
    deadline(limit) {return Math.min(phaseEnd(), now() + limit);},
    remaining(end = phaseEnd()) {
      stop.signal.throwIfAborted();
      const left = Math.min(end, phaseEnd()) - now();
      assert(left > 0, 'Keyboard ' + (active ? active.action + ' acknowledgement' : 'UI') + ' deadline exceeded');
      return left;
    },
    async guard(work, limit = Infinity) {
      const end = budget.deadline(limit);
      let timer;
      try {
        const ms = budget.remaining(end);
        const timeout = new Promise((_, reject) => {timer = setTimeout(() =>
          reject(Error('Keyboard ' + (active ? active.action + ' acknowledgement' : 'UI') + ' deadline exceeded')), ms);});
        const result = await Promise.race([timeout, work()]);
        budget.remaining(end); // A late observation is never a pass, even if the timer callback ran late.
        return result;
      } catch (error) {stop.abort(error); throw error;}
      finally {clearTimeout(timer);}
    },
    async observe(name, before, step, readSaved) {
      budget.remaining();
      assert(!active && name === actions[next] && step === next, 'Unexpected/repeated keyboard acknowledgement');
      assert(Number.isInteger(before?.revision) && before.tutorial.step === step, 'Missing exact pre-input state');
      active = {action: name, enter_ms: now() - start, prior_revision: before.revision, status: 'pending'};
      timings.push(active);
      const isAck = s => Boolean(s && s.open && s.tutorial.step === step + 1 && s.revision > before.revision);
      try {
        const saved = await budget.guard(() => readSaved(isAck));
        assert(isAck(saved), 'Required newer durable keyboard acknowledgement missing');
        active.ack_ms = now() - start;
        active.revision = saved.revision;
        active.status = 'passed';
        acknowledgedMs += active.ack_ms - active.enter_ms;
        next++;
        return saved;
      } catch (error) {
        active.status = 'failed'; stop.abort(error); throw error;
      } finally {active.end_ms = now() - start; active = null;}
    },
  };
  return budget;
}

function matchesCue(observed, phrases, exactLabel = false) {
  return exactLabel ? normalizedText(observed) === normalizedText(phrases[0])
    : phrases.every(text => (' ' + normalizedText(observed) + ' ').includes(' ' + normalizedText(text) + ' '));
}

function recognizeCue(file, phrases, tesseract, deadline, exactLabel = false) {
  assert(!exactLabel || phrases.length === 1, 'Exact button OCR requires one label');
  const result = {observed: '', matched: false, attempts: []};
  // Compact cards mix a main cue, small progress and an action label. Sparse
  // segmentation keeps those separate; block mode merged them in CI #100.
  // The fallback reads the SAME captured pixels with adaptive thresholding.
  for (const mode of ['sparse', 'sparse-sauvola']) {
    if (deadline - Date.now() < 1000) break;
    const args = [file, 'stdout', '-l', 'eng', '--psm', '11'];
    if (mode === 'sparse-sauvola') args.push('-c', 'thresholding_method=2');
    try {
      result.observed = cp.execFileSync(tesseract, args, {encoding: 'utf8',
        timeout: Math.min(5000, deadline - Date.now()), env: {...process.env, OMP_THREAD_LIMIT: '1'}, stdio: ['ignore', 'pipe', 'pipe']});
      result.attempts.push({mode, observed: result.observed});
      result.matched = matchesCue(result.observed, phrases, exactLabel);
      if (result.matched) break;
    } catch (error) {
      result.attempts.push({mode, error: String(error)});
      error.ocr_evidence = result;
      throw error;
    }
  }
  return result;
}

function cuePixelScale(region, requested = 1) {
  assert(requested === 1 || requested === 2, 'Only unchanged or exact 2x evidence pixels');
  // Moving actor cues require full-frame OCR. Apply one policy to every such
  // cue, while keeping native-bound static cards and the explicit Done crop.
  return region ? requested : 2;
}

// A fixed-size, device-scale-one Chromium viewport needs no DOM layout or
// font probes for each PNG. Read the actual composited surface, including UI.
async function captureViewport(session, timeout) {
  let timer;
  try {
    const {data} = await Promise.race([
      session.send('Page.captureScreenshot', {format: 'png', fromSurface: true, captureBeyondViewport: false}),
      new Promise((_, reject) => {
        timer = setTimeout(() => reject(Object.assign(Error('Viewport capture timed out'), {code: 'ETIMEDOUT'})), timeout);
      }),
    ]);
    const frame = Buffer.from(data, 'base64');
    assert(frame.readUInt32BE(16) === VIEWPORT.width && frame.readUInt32BE(20) === VIEWPORT.height,
      'OCR requires the full desktop viewport at device scale one');
    return frame;
  } finally {clearTimeout(timer);}
}

function completionButtonRegion(stage) {
  const [x, y] = stage.point, [left, top, width, height] = stage.guide;
  // The existing native fixture verifies the active action is at least44×44.
  // Read only that centered target, inside the source-bound completion card.
  assert(x - 22 >= left && y - 22 >= top && x + 22 <= left + width && y + 22 <= top + height,
    'Completion action target must lie fully within its source-bound guide');
  return [x - 22, y - 22, 44, 44];
}

function validateLayout(result) {
  assert(result.checks > 0 && result.player_save_used === false);
  assert.deepEqual(result.failures, [], 'Engine tutorial fixture passed');
  const layout = result.web_layout;
  assert.deepEqual(layout?.viewport, [VIEWPORT.width, VIEWPORT.height]);
  assert(Number.isSafeInteger(layout.initial_coins) && layout.initial_coins > 0);
  assert(Number.isSafeInteger(layout.meal_payment) && layout.meal_payment > 0);
  const expected = {open: 0, staff: 1, staff_done: 2, decorate: 3, return: 4, order: 5, payment: 6, complete: 7};
  for (const [name, step] of Object.entries(expected)) {
    const stage = layout.stages?.[name];
    assert.equal(stage?.step, step, 'Engine-derived tutorial step ' + name);
    assert(typeof stage.text === 'string' && stage.text.length > 0);
    const r = stage.guide;
    assert(Array.isArray(r) && r.length === 4 && r.every(Number.isFinite));
    assert(r[0] >= 0 && r[1] >= 0 && r[2] > 0 && r[3] > 0 && r[0] + r[2] <= VIEWPORT.width && r[1] + r[3] <= VIEWPORT.height);
    if (name === 'return') assert.notDeepEqual(stage.cancel, stage.point, 'Cancel must be separate from Apply');
    for (const p of name === 'return' ? [stage.point, stage.cancel] : [stage.point]) {
      assert(Array.isArray(p) && p.length === 2 && p.every(Number.isFinite));
      assert(p[0] >= 0 && p[0] < VIEWPORT.width && p[1] >= 0 && p[1] < VIEWPORT.height);
    }
  }
  return layout;
}

function validateBinding(web, resultFile, engineFile) {
  const commit = cp.execFileSync('git', ['rev-parse', 'HEAD'], {cwd: root, encoding: 'utf8'}).trim();
  assert.equal(cp.execFileSync('git', ['status', '--porcelain', '--untracked-files=no'], {cwd: root, encoding: 'utf8'}).trim(), '', 'Clean tracked source required');
  const engineBytes = fs.readFileSync(engineFile), engine = JSON.parse(engineBytes);
  const manifest = verifyExport(web, commit, {});
  assert.equal(manifest.test_report_sha256, hash(engineBytes), 'Exact full engine report bound by export');
  assert.equal(engine.source_commit, commit);
  assert.equal(engine.status, 'passed');
  const record = engine.records.filter(row => row.test === 'test_interactive_tutorial');
  assert.equal(record.length, 1);
  assert.equal(record[0].exit_code, 0);
  assert.deepEqual(record[0].failures, []);
  const resultBytes = fs.readFileSync(resultFile);
  assert.equal(record[0].result_sha256, hash(resultBytes), 'Coordinate receipt bound through engine aggregate and export');
  for (const name of ['tests/presentation/test_interactive_tutorial.gd', 'tests/run_integration_candidate.py', 'tests/presentation/fresh_tutorial_browser.js', 'tests/presentation/loading_visual_observer.js', 'tests/rendering/wall_compatibility_helpers.js']) {
    assert.equal(hash(fs.readFileSync(sourcePath(root,name))), engine.source_sha256[name], 'Exact tested harness source ' + name);
  }
  assert(Object.keys(manifest.production_sha256).length > 0);
  for (const [name, digest] of Object.entries(manifest.production_sha256)) {
    assert.equal(hash(fs.readFileSync(sourcePath(root,name))), digest, 'Exact exported production source ' + name);
    assert.equal(engine.source_sha256[path.relative(root, sourcePath(root,name)).split(path.sep).join('/')], digest, 'Production source passed engine aggregate ' + name);
  }
  const html = fs.readFileSync(path.join(web, 'index.html'), 'utf8');
  assert(!html.includes('crazygames-sdk') && !html.includes('LittleLeafPlatform'), 'Ordinary Web export, not a platform variant');
  return {layout: validateLayout(JSON.parse(resultBytes)), source_commit: commit,
    export_file_bytes:Object.fromEntries(['index.js','index.pck','index.wasm'].map(k=>[k,Number.isSafeInteger(manifest.files?.[k]?.bytes)?manifest.files[k].bytes:null])),
    engine_report_sha256: hash(engineBytes), layout_sha256: hash(resultBytes),
    export_manifest_sha256: hash(fs.readFileSync(path.join(web, 'release-manifest.json')))};
}

function summarize(ack) {
  if (!ack?.ok || typeof ack.payload !== 'string') return null;
  assert(Array.isArray(ack.inbox?.paid), 'Acknowledged save includes campaign receipt state');
  const saved = JSON.parse(ack.payload);
  return {revision: ack.revision, coins: saved.coins, served: saved.served, earned: saved.total_earned,
    wages: saved.total_wages_paid, open: saved.operating_open, tutorial: saved.tutorial,
    first_guest_pending: saved.first_guest_pending === true, items_sha256: hash(canonical(saved.items)),
    guests: saved.runtime.customers.map(g => ({id: g.id, phase: g.phase, seated: g.seated, elapsed: g.elapsed, duration: g.duration})),
    orders: saved.runtime.service.records.filter(r => r.order_done).map(r => r.guest_id),
    paid_campaigns: ack.inbox.paid};
}
function validateProgress(state, layout, initial) {
  assert.equal(state.earned, state.served * layout.meal_payment, 'Only genuine meal earnings');
  assert.equal(state.coins + state.wages, layout.initial_coins + state.earned, 'Wallet reconciles with genuine meals and normal wages');
  assert.deepEqual(state.paid_campaigns, [], 'Fresh profile receives no historical compensation');
  assert.equal(state.tutorial?.baseline_served, 0);
  assert(['active', 'completed'].includes(state.tutorial.status), 'Tutorial was never skipped');
  assert(Number.isInteger(state.tutorial.step) && state.tutorial.step >= 0 && state.tutorial.step <= 7, 'Known tutorial step');
  if (state.tutorial.status === 'completed') assert.equal(state.tutorial.step, 7, 'Done belongs to the final explanation');
  if (initial) assert.equal(state.items_sha256, initial.items_sha256, 'Tutorial does not buy, move or create furniture');
}

function hasSeatedOrder(state) {
  return state.guests.some(g => g.seated && state.orders.includes(g.id));
}
function validateNaturalPayment(state, order, layout, initial) {
  validateProgress(order, layout, initial); validateProgress(state, layout, initial);
  assert.equal(order.tutorial.status, 'completed', 'Natural-service regression follows tutorial completion');
  assert(hasSeatedOrder(order), 'An actual seated order precedes payment');
  assert(state.served > order.served, 'Independent natural-service gate requires a new genuine payment');
  assert.equal(state.earned - order.earned, (state.served - order.served) * layout.meal_payment,
    'Natural payment earns exactly the real meal value');
}

async function navigateFreshGame(page, url) {
  // The shell's synchronous WebGL capability probe blocks DOMContentLoaded.
  // Keep transport separate from that engine work, with both original caps.
  const response = await page.goto(url, {waitUntil: 'commit', timeout: 15000});
  assert(response && response.ok(), 'Ordinary Web entry must load successfully');
  await page.waitForFunction(() => document.readyState !== 'loading'
    && !document.getElementById('status') && window.__littleLeafVault?.bootJson, null, {timeout: 60000});
}

function observePageFailures(page, errors) {
  page.on('pageerror', error => errors.push(String(error)));
  page.on('crash', () => errors.push('Exported game page crashed'));
  // Ordinary Web has no optional remote assets; rejected non-loopback requests are failures.
  page.on('requestfailed', request => errors.push('Request failed ' + new URL(request.url()).pathname + ': ' + (request.failure()?.errorText || 'unknown')));
  page.on('response', response => {
    if (response.status() >= 400) errors.push('HTTP ' + response.status() + ' ' + new URL(response.url()).pathname);
  });
  page.on('console', message => {if (/SCRIPT ERROR|ERROR:/.test(message.text())) errors.push(message.text());});
}

// Test-document telemetry only. No production hook, storage, network, input, rendering or timer.
function installStartupTimeline(origin) {
  try {
  if (typeof MutationObserver!=='function' || typeof performance?.now!=='function') return;
  if (window !== top || location.origin !== origin || location.hostname !== '127.0.0.1'
      || location.pathname !== '/index.html' || location.search || location.hash) return;
  if (Object.hasOwn(window, '__llOrdinaryPlayTimelineV1')) return;
  const quiet=f=>(...args)=>{try {f(...args);} catch (_) { /* A diagnostic cannot fail startup. */ }};
  const long=[], longCap=128;let extraLong=0,lo=null;
  function noteTasks(rows) {for (const x of rows) if (Number.isFinite(x.startTime) && x.startTime>=0 && Number.isFinite(x.duration) && x.duration>=50) {
    if (long.length<longCap) long.push([x.startTime,x.duration]);else extraLong++;
  }}
  try {
    if (PerformanceObserver.supportedEntryTypes.includes('longtask')) {
      lo=new PerformanceObserver(quiet(list=>noteTasks(list.getEntries())));lo.observe({type:'longtask',buffered:true});
    }
  } catch (_) {lo=null;}
  const stamps = {}, tick = () => performance.now(), stamp = (k, at = tick()) => {if (!(k in stamps)) stamps[k] = at;};
  let status, label, detail, motion, discovery, body, labels, reveal, sawPointer = false;
  const main = () => document.getElementById('canvas');
  function sampleLabel() {
    const names = {'Opening Little Leaf…':'opening_label', 'Opening your café…':'opening_label', 'Loading game files…':'files_label',
      'Game files received':'engine_files_reported_received', 'Preparing café artwork…':'artwork_label', 'Opening the café scene…':'scene_label'};
    if (Object.hasOwn(names,label?.textContent)) stamp(names[label.textContent]);
    const bar=document.getElementById('status-progress');
    // Set by the actual shell art callback; terminal may mean fallback, not successful rendering.
    if (bar?.dataset.stage==='scene') {
      stamp('art_terminal_label');if (detail?.textContent.startsWith('Fallback artwork in use · ')) stamp('art_fallback_label');
    }
    if (detail && /^\d{1,4} of \d{1,4} groups ready(?: · Fallback artwork in use\.)?$/.test(detail.textContent)) stamp('art_counts_label');
  }
  function findNodes() {
    if (!status) {
      status = document.getElementById('status'); label = document.getElementById('status-label'); detail = document.getElementById('status-detail');
      if (!(status && label && detail)) {status = null;return;}
      stamp('loading_markup'); sampleLabel(); labels = new MutationObserver(quiet(sampleLabel));
      for (const x of [label,detail]) labels.observe(x,{childList:true});
    }
    if (!body && document.body) {body = new MutationObserver(quiet(bodyChange)); body.observe(document.body,{childList:true});}
    if (body && status) discovery?.disconnect();
    if (!motion) {
      const leaf = document.querySelector('body > div[aria-hidden="true"] > canvas[width="116"][height="116"]');
      if (leaf) {motion=leaf.parentElement;reveal=new MutationObserver(quiet(motionVisible));reveal.observe(motion,{attributes:true,attributeFilter:['style']});motionVisible();}
    }
  }
  function motionVisible() {if (motion?.style.visibility === 'visible') {stamp('intro_visible_style');reveal?.disconnect();}}
  function bodyChange() {
    findNodes();
    if (status && !status.isConnected) {stamp('loading_overlay_removed');labels?.disconnect();}
    if (motion && !motion.isConnected) {stamp('intro_root_removed');reveal?.disconnect();}
    if (stamps.loading_overlay_removed !== undefined && stamps.intro_root_removed !== undefined) body?.disconnect();
  }
  // Establish these listeners before parsing, then observe only two public labels and body children.
  discovery = new MutationObserver(quiet(findNodes));discovery.observe(document,{subtree:true,childList:true});findNodes();
  function pointer(e) {
    if (sawPointer || !e.isTrusted || !main() || e.target !== main()) return;
    sawPointer=true;stamp('first_trusted_canvas_pointerdown');document.removeEventListener('pointerdown',pointer,true);
  }
  document.addEventListener('pointerdown',pointer,true);
  function read() {
    const observed = tick(), cutoff = stamps.first_trusted_canvas_pointerdown ?? observed;
    const resources = {}, configured = {};
    let pckEnd=null;
    if (lo) {try {noteTasks(lo.takeRecords());lo.disconnect();} catch (_) {}}
    const stageAfterTransport = {};
    for (const filename of ['index.js','index.pck','index.wasm']) {
      try {const n=GODOT_CONFIG.fileSizes[filename]; if (Number.isSafeInteger(n) && n>0) configured[filename]=n;} catch (_) {}
      let all;
      try {all = performance.getEntriesByName(origin+'/'+filename,'resource').filter(e=>Number.isFinite(e.startTime) && e.startTime>=0 && e.startTime <= cutoff);}
      catch (_) {resources[filename] = {observable:false,entries:[]};continue;}
      const finite = v=>typeof v==='number' && Number.isFinite(v) && v>=0 ? v : null;
      const rows = all.slice(0,16).map(e=>{
        const end = finite(e.responseEnd), ended = end!==null && end>0 && end>=e.startTime && end<=cutoff;
        const s=finite(e.responseStatus), t=finite(e.transferSize), n=finite(e.encodedBodySize), d=finite(e.decodedBodySize);
        const w=finite(e.workerStart), rs=finite(e.redirectStart), re=finite(e.redirectEnd), start=finite(e.responseStart);
        let kind='unknown';
        if (!ended) kind='not_complete_by_cutoff';
        else if (s!==null && s>=400) kind='response_error';
        else if (rs===0 && re===0 && w!==null) {
          if (w>0) kind='service_worker';
          else if (s===304 || (t===300 && d!==null && d>0)) kind='revalidation_shaped';
          else if (t===0 && d!==null && d>0) kind='local_cache_shaped';
          else if (t!==null && t>0 && n!==null && d!==null) kind='reported_network';
        }
        return {request_start_ms:e.startTime,response_start_ms:start!==null && start>=e.startTime && start<=cutoff ? start:null,
          response_end_ms:ended?end:null,transfer_size:ended?t:null,encoded_body:ended?n:null,decoded_body:ended?d:null,
          response_status:ended?s:null,worker_start_ms:w,redirect_start_ms:rs,redirect_end_ms:re,classification:kind};
      });
      resources[filename]={observable:true,entries:rows,entry_count:all.length,omitted:all.length-rows.length};
      // Never silently choose between repeated PCK requests or call network EOF a ready-to-use PCK.
      if (filename==='index.pck' && all.length===1 && rows[0].response_status===200
          && rows[0].response_end_ms!==null && rows[0].redirect_start_ms===0 && rows[0].redirect_end_ms===0) {
        pckEnd=rows[0].response_end_ms;
        for (const [k,t] of Object.entries(stamps)) if (t>=rows[0].response_end_ms && t<=cutoff) stageAfterTransport[k]=t-rows[0].response_end_ms;
      }
    }
    const active=(lo && pckEnd!==null) ? long.map(([start,ms])=>[start,ms,Math.max(0,Math.min(cutoff,start+ms)-Math.max(pckEnd,start))]).filter(x=>x[2]>0) : null;
    const blocking=active===null ? null : {reported_count:active.length,observed_overlap_ms:active.reduce((n,x)=>n+x[2],0),
      largest:active.sort((a,b)=>b[2]-a[2]).slice(0,6),extra_records_omitted:extraLong,
      note:'observed renderer long tasks only; [start,duration,overlap]; incomplete coverage, not GPU/cause attribution'};
    return {long_tasks_after_pck: blocking,clock:'document performance.now; DOM stamps are observer delivery times, not paint',observed_ms:observed,
      cutoff_ms:cutoff,cutoff_basis:sawPointer?'first_trusted_canvas_pointerdown':'observation_only',milestones:{...stamps},ms_after_unique_pck_response_end:stageAfterTransport,resources,configured_file_bytes:configured};
  }
  Object.defineProperty(window,'__llOrdinaryPlayTimelineV1',{value:read,enumerable:false});
  } catch (_) { /* Unsupported observation remains unavailable; no admission rules depend on it. */ }
}

function observeStartup(page, url, evidence, now = Date.now) {
  const started = now(), requests = new WeakMap(), origin = new URL(url).origin;
  const elapsed = () => now() - started;
  evidence.requests = []; evidence.omitted_requests = 0;
  const listeners = {
    request(request) {
      if (evidence.requests.length === 24) {evidence.omitted_requests++; return;}
      const target = new URL(request.url());
      const row = {path: target.origin === origin ? target.pathname : '<external>',
        type: request.resourceType(), request_ms: elapsed()};
      requests.set(request, row); evidence.requests.push(row);
    },
    response(response) {
      const row = requests.get(response.request());
      if (row) Object.assign(row, {status: response.status(), response_ms: elapsed()});
    },
    requestfinished(request) {const row = requests.get(request); if (row) row.finished_ms = elapsed();},
    requestfailed(request) {const row = requests.get(request); if (row) row.failed_ms = elapsed();},
    console(msg) {
      if (evidence.main_ready_console_ms == null && /^NATIVE_READY children=\d+ ui=\d+$/.test(msg.text())) evidence.main_ready_console_ms=elapsed();
    },
    domcontentloaded() {evidence.dom_content_loaded_ms = elapsed();},
    load() {evidence.load_ms = elapsed();},
  };
  for (const [event, listener] of Object.entries(listeners)) page.on(event, listener);
  return () => {
    evidence.observation_stopped_ms = elapsed();
    const pcks=evidence.requests.filter(r=>r.path==='/index.pck');
    if (pcks.length===1 && !evidence.omitted_requests && pcks[0].status===200 && Number.isFinite(pcks[0].finished_ms)
        && evidence.main_ready_console_ms>=pcks[0].finished_ms) evidence.main_ready_after_pck_requestfinished_ms=evidence.main_ready_console_ms-pcks[0].finished_ms;
    for (const [event, listener] of Object.entries(listeners)) page.off(event, listener);
  };
}

async function captureStartupState(page) {
  // Failure evidence only: never extend or satisfy navigation/readiness gates.
  // A stalled renderer must not hold up the existing screenshot/cleanup path.
  let timer;
  try {
    return await Promise.race([
      page.evaluate(() => {
        let diagnostic=null;try {diagnostic=window.__llOrdinaryPlayTimelineV1?.() || null;} catch (_) {}
        const navigation = performance.getEntriesByType('navigation')[0];
        return {...(diagnostic?{diagnostic}:{}),ready_state: document.readyState, status_present: !!document.getElementById('status'),
          status_mode: document.getElementById('status')?.dataset.mode || null,
          engine_available: typeof window.Engine === 'function', vault_booted: !!window.__littleLeafVault?.bootJson,
          navigation_ms: navigation ? Object.fromEntries(['responseStart', 'responseEnd', 'domInteractive',
            'domContentLoadedEventStart', 'domContentLoadedEventEnd', 'loadEventStart', 'loadEventEnd']
            .map(name => [name, navigation[name]])) : null};
      }),
      new Promise(resolve => {timer = setTimeout(() => resolve({unavailable: 'renderer observation deadline'}), 1000);}),
    ]);
  } catch (_) {return {unavailable: 'renderer observation failed'};}
  finally {clearTimeout(timer);}
}

async function main() {
  const arg = name => {
    const index = process.argv.indexOf('--' + name);
    assert(index >= 0 && process.argv[index + 1], '--' + name + ' is required');
    return path.resolve(process.argv[index + 1]);
  };
  const web = arg('web-build'), output = arg('output'), layoutFile = arg('layout-report'), engineFile = arg('engine-report');
  fs.mkdirSync(output, {recursive: true});
  const report = {status: 'running', browser_verified: false, fresh_context: true, player_save_used: false,
    launch_arguments: [], manual_ticks: false, forced_guests: false, gameplay_state_mutated_by_harness: false,
    state_observation: 'Readonly copies of production vault bootJson, updated only by genuine acknowledged saves',
    checks: [], snapshots: [], browser_state_changes: [], omitted_browser_state_changes: 0, rendered_stages: {}, errors: []};
  let browser, server, page, compositor, started, budget;
  const check = (ok, label) => {assert(ok, label); report.checks.push(label);};
  const elapsed = () => ((Date.now() - started) / 1000);
  try {
    const binding = validateBinding(web, layoutFile, engineFile), layout = binding.layout;
    report.binding = binding;
    const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
    const channel = process.env.PLAYWRIGHT_CHROMIUM_CHANNEL || 'chrome';
    assert.equal(require(path.join(process.env.PLAYWRIGHT_MODULE || 'playwright', 'package.json')).version, '1.63.0', 'Shared pinned Playwright');
    const tesseract = process.env.TESSERACT_BIN || 'tesseract';
    report.ocr_version = cp.execFileSync(tesseract, ['--version'], {encoding: 'utf8', timeout: 5000}).split('\n')[0];
    server = http.createServer((req, res) => {
      const pathname = new URL(req.url, 'http://localhost').pathname;
      if (pathname === '/empty') {res.setHeader('Content-Type', 'text/html'); return res.end('<title>Fresh origin check</title>');}
      if (pathname === '/favicon.ico') {res.writeHead(204); return res.end();}
      const file = path.resolve(web, '.' + pathname);
      if (!file.startsWith(web + path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile()) {res.writeHead(404); return res.end();}
      res.setHeader('Content-Type', ({'.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm', '.png': 'image/png'})[path.extname(file)] || 'application/octet-stream');
      res.setHeader('Content-Length', fs.statSync(file).size);
      fs.createReadStream(file).on('error', error => res.destroy(error)).pipe(res);
    });
    await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
    browser = await chromium.launch({headless: false, chromiumSandbox: true, channel});
    report.browser = {channel, version: browser.version(), playwright: '1.63.0', sandbox: true};
    // Isolate pointer and keyboard routes. Neither can inherit the other's saves.
    const url = 'http://127.0.0.1:' + server.address().port;
    const freshContext = async () => {
      const context = await browser.newContext({viewport: VIEWPORT, deviceScaleFactor: 1});
      await context.route('**/*', route => new URL(route.request().url()).origin === url ? route.continue() : route.abort());
      page = await context.newPage();
      compositor = await context.newCDPSession(page);
      page.setDefaultTimeout(15000);
      observePageFailures(page, report.errors);
      await page.goto(url + '/empty');
      const empty = await page.evaluate(async () => ({databases: await indexedDB.databases(), local: localStorage.length, session: sessionStorage.length}));
      check(empty.databases.length === 0 && empty.local === 0 && empty.session === 0, 'Browser profile and origin contain no existing saves or seeded fixtures');
      return context;
    };
    // Process captured PNGs off the game's busy renderer thread. Create this
    // offline blank tab first so the game retains focus in both fresh profiles.
    const decoder = await browser.newPage({offline: true});
    const context = await freshContext();
    // Registration is outside the existing gameplay clocks and never admits or times out a run.
    const diag=report.startup_diagnostic={route:'fresh_pointer',verified_export_file_bytes:binding.export_file_bytes,host_clock:'ms since existing pointer service budget start',
      transport:'routed localhost Chrome: HTTP cache disabled; not public CDN or natural warm cache',
      missing:['application PCK commit','Wasm compile complete','independent Engine.engineReady and firstFrameReady times','GPU presentation time','unobserved stage or input timestamp']};
    try {await page.addInitScript(installStartupTimeline,url);} catch (_) {diag.install='unavailable';}
    started = Date.now(); budget = flowBudget(started);
    report.budget_ms = {service: SERVICE_MS, completion: COMPLETION_MS, overall: SERVICE_MS + COMPLETION_MS};
    const opening = watchLoading({page,origin:url,output,route:'fresh'});
    report.loading_visuals = opening.report;
    const stopStartup = observeStartup(page, url, report.startup = {});
    try {await navigateFreshGame(page, url + '/index.html'); report.startup.native_ready = true;}
    finally {stopStartup();}
    const boot = await page.evaluate(() => JSON.parse(window.__littleLeafVault.bootJson));
    check(boot.ok && boot.source === 'fresh' && boot.revision === 0 && boot.payload === null, 'Unmodified exported shell boots a genuinely fresh ordinary-Web profile');
    check(await page.evaluate(() => window.LittleLeafCloudSettings === undefined) && report.errors.length === 0, 'Ordinary Web starts without a Firebase bridge or missing-interface engine errors');
    let initial, lastRevision = -1, lastBrowserState = null, observations = report;
    let takeStartupReceipt=false;
    const snapshot = async (signal = budget.signal) => {
      const observed = await page.evaluate(collect => {
        const x={ack:JSON.parse(window.__littleLeafVault.bootJson),browser:{visibility:document.visibilityState,focused:document.hasFocus(),monotonic_ms:performance.now()}};
        if (collect) {try {x.diagnostic=window.__llOrdinaryPlayTimelineV1?.() || null;} catch (_) {x.diagnostic=null;}}
        return x;
      },takeStartupReceipt);
      if (takeStartupReceipt) {diag.page=observed.diagnostic;takeStartupReceipt=false;}
      signal?.throwIfAborted();
      const ack = observed.ack, browserState = JSON.stringify([observed.browser.visibility, observed.browser.focused]);
      if (browserState !== lastBrowserState) {
        lastBrowserState = browserState;
        if (observations.browser_state_changes.length < 64) observations.browser_state_changes.push({wall_seconds: elapsed(), ...observed.browser});
        else observations.omitted_browser_state_changes++;
      }
      const state = summarize(ack);
      if (state) {
        validateProgress(state, layout, initial);
        if (state.revision !== lastRevision) {lastRevision = state.revision; observations.snapshots.push({wall_seconds: elapsed(), browser: observed.browser, ...state});}
      }
      assert(report.errors.length === 0, 'Exported game raised a script/browser error');
      return state;
    };
    const waitState = async (name, predicate, limit = SAVE_MS) => {
      report.stage = name;
      const deadline = budget.deadline(limit);
      while (Date.now() < deadline) {
        const state = await snapshot(budget.signal);
        budget.remaining(deadline);
        if (state && predicate(state)) return state;
        await page.waitForTimeout(250);
      }
      throw Error(name + ' did not reach the required genuine saved state within its bounded wait; last=' + JSON.stringify(observations.snapshots.at(-1)));
    };
    // Decode the exact evidence frame once. A second compositor capture
    // could show a different animation frame and stalls software rendering.
    const cuePixels = (frame, clip, pixelScale) => decoder.evaluate(async ({base64, clip, pixelScale}) => {
      const raw = Uint8Array.from(atob(base64), c => c.charCodeAt(0));
      const bitmap = await createImageBitmap(new Blob([raw], {type: 'image/png'}),
        clip.x, clip.y, clip.width, clip.height);
      const encode = async canvas => {
        const context = canvas.getContext('2d');
        context.imageSmoothingEnabled = false;
        context.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
        const blob = await canvas.convertToBlob({type: 'image/png'});
        return new Promise((resolve, reject) => {
          const reader = new FileReader();
          reader.onload = () => resolve(reader.result.split(',')[1]);
          reader.onerror = () => reject(reader.error);
          reader.readAsDataURL(blob);
        });
      };
      try {
        const crop = await encode(new OffscreenCanvas(bitmap.width, bitmap.height));
        if (pixelScale === 2) {
          const scaled = await encode(new OffscreenCanvas(bitmap.width * 2, bitmap.height * 2));
          return {crop, scaled};
        }
        return {crop};
      } finally {bitmap.close();}
    }, {base64: frame.toString('base64'), clip, pixelScale});
    const visible = async (name, phrases, region, limit = CUE_MS, options = {}) => {
      report.stage = name;
      const deadline = budget.deadline(limit);
      const clip = region ? {x: Math.floor(region[0]), y: Math.floor(region[1]), width: Math.min(VIEWPORT.width - Math.floor(region[0]), Math.ceil(region[2]) + 1), height: Math.min(VIEWPORT.height - Math.floor(region[1]), Math.ceil(region[3]) + 1)} : {x: 0, y: 0, ...VIEWPORT};
      const pixelScale = cuePixelScale(region, options.pixelScale ?? 1);
      const file = path.join(output, name + '-text.png');
      const evidence = report.rendered_stages[name] = {phrases, observed: '', attempts: 0, clip, ocr_attempts: [], matched: false, pixel_scale: pixelScale};
      do {
        // Preserve the last useful OCR result instead of beginning a capture
        // with only a few hundred milliseconds left and masking the cause.
        if (deadline - Date.now() < 1000) break;
        evidence.attempts++;
        // Read the saved state and the pixels for this same cue together.
        // Both observations must complete before OCR or further input.
        try {
          // Only the first button attempt may borrow its immediately preceding
          // card. A missing label must be retried on a fresh compositor frame.
          const [frame] = await Promise.all([
            (evidence.attempts === 1 && options.cardFrame)
              || captureViewport(compositor, Math.min(10000, deadline - Date.now())),
            snapshot()
          ]);
          const pixels = await cuePixels(frame, clip, pixelScale);
          budget.signal?.throwIfAborted();
          fs.writeFileSync(file, Buffer.from(pixels.crop, 'base64'));
          let input = file;
          if (pixelScale === 2) {
            input = path.join(output, name + '-ocr-input.png');
            fs.writeFileSync(input, Buffer.from(pixels.scaled, 'base64'));
            evidence.pixel_scale = 2; evidence.ocr_input = input;
          }
          const ocr = recognizeCue(input, phrases, tesseract, deadline, options.exactLabel === true);
          if (ocr.attempts.length === 0) {evidence.ocr_budget_exhausted = true; break;}
          Object.assign(evidence, {observed: ocr.observed, matched: ocr.matched, ocr_attempts: ocr.attempts, wall_seconds: elapsed()});
          fs.writeFileSync(path.join(output, name + '.txt'), evidence.observed);
          if (evidence.matched) {
            fs.writeFileSync(path.join(output, name + '.png'), frame);
            budget.remaining(deadline);
            check(true, 'Actual rendered pixels show ' + name);
            return frame;
          }
        } catch (error) {
          if (error.ocr_evidence) Object.assign(evidence, {observed: error.ocr_evidence.observed, ocr_attempts: error.ocr_evidence.attempts});
          evidence.last_attempt_error = String(error);
          if (evidence.matched || (error.name !== 'TimeoutError' && error.code !== 'ETIMEDOUT')) throw error;
        }
        await page.waitForTimeout(150);
      } while (Date.now() < deadline);
      if (evidence.ocr_attempts.length === 0 && deadline - Date.now() < 1000) evidence.ocr_budget_exhausted = true;
      const failure = evidence.ocr_budget_exhausted ? 'OCR budget exhausted for ' : 'Required rendered text was not detected for ';
      throw Error(failure + name + ': ' + phrases.join(', ') + '; OCR attempts=' + evidence.ocr_attempts.length + '; last OCR=' + JSON.stringify(evidence.observed) + (evidence.last_attempt_error ? '; last operation=' + evidence.last_attempt_error : ''));
    };
    // Capture the real two-line to one-line transition without replacing
    // any desktop OCR, click, save or service gate. No second profile.
    const compactTip = async name => {
      const deadline = budget.deadline(CUE_MS);
      const fit = async size => {
        await page.setViewportSize(size);
        await page.waitForFunction(async ({width, height}) => {
          // Wait for the CSS viewport AND Godot backing pixels to agree
          // through two 100 ms tutorial updates and a subsequent paint.
          const start = performance.now();
          let frames = 0;
          do {
            const canvas = document.getElementById('canvas');
            const box = canvas.getBoundingClientRect();
            if (innerWidth !== width || innerHeight !== height || box.width !== width || box.height !== height
                || canvas.width !== width || canvas.height !== height) return false;
            await new Promise(resolve => requestAnimationFrame(resolve));
            frames++;
          } while (frames < 3 || performance.now() - start < 250);
          return true;
        }, size, {timeout: Math.min(10000, budget.remaining(deadline))});
      };
      try {
        await fit({width: 390, height: 844});
        await page.screenshot({path: path.join(output, 'compact-' + name + '.png'), timeout: Math.min(10000, budget.remaining(deadline))});
      } finally {
        await fit(VIEWPORT);
      }
    };
    const stage = name => layout.stages[name];
    const click = async name => {
      budget.remaining();
      report.stage = 'click-' + name;
      await page.mouse.click(...stage(name).point);
      budget.remaining();
    };
    // Wait for the unskipped intro and the ordinary first autosave while CLOSED.
    await visible('fresh-closed', ['Tap to open', 'Skip'], stage('open').guide);
    opening.finish(); // Do not add any foreground wait or compete with the first click.
    initial = await waitState('first-closed-autosave', s => s.tutorial.step === 0);
    check(!initial.open && initial.served === 0 && initial.earned === 0 && initial.guests.length === 0 && initial.first_guest_pending, 'Fresh tutorial starts closed with no guests, orders or payment');
    diag.open_dispatch_begin_ms=Date.now()-started;
    await click('open');
    diag.open_dispatch_return_ms=Date.now()-started;
    takeStartupReceipt=true; // Collected with the next existing read-only snapshot. No extra page round-trip.
    await visible('meet-team', [stage('staff').text], stage('staff').guide);
    const firstAccepted = await waitState('opened', s => s.open && s.tutorial.step === 1);
    report.first_accepted_pointer_action = {action:'open',before_png:'fresh-closed.png',after_png:'meet-team.png',before_revision:initial.revision,after_revision:firstAccepted.revision,prior_step:0,acknowledged_step:1};
    diag.open_acceptance={confirmed:firstAccepted.revision>initial.revision,proof:'existing closed + Meet Team OCR + newer durable step 1',
      rendered_confirmation_host_ms:Math.round(report.rendered_stages['meet-team'].wall_seconds*1000),
      durable_observed_document_ms:report.snapshots.find(r=>r.revision===firstAccepted.revision)?.browser?.monotonic_ms ?? null,
      documented_acceptance_interval:'dispatch begin to first rendered confirmation, not a time of internal state mutation'};
    await click('staff');
    await visible('staff-done', [stage('staff_done').text], stage('staff_done').guide);
    await waitState('staff-open', s => s.tutorial.step === 2);
    await click('staff_done');
    await visible('try-decorate', [stage('decorate').text], stage('decorate').guide);
    const beforeDecorate = await waitState('staff-closed', s => s.tutorial.step === 3);
    await click('decorate');
    await visible('return-to-cafe', [stage('return').text], stage('return').guide);
    // Sample actual opaque oak seat and back pixels, then exposed ground above them.
    const pickSet = async (name, x, y, price) => {
      await page.mouse.click(x, y);
      await visible(name, ['Sell +' + price], [715, 624, 74, 27], CUE_MS, {pixelScale: 2, exactLabel: true});
      await page.keyboard.press('Escape');
    };
    await pickSet('starter-seat-left', 557, 431, 70);
    await pickSet('starter-chair-back', 554, 416, 70);
    await page.mouse.click(572, 412);
    await visible('starter-seat-outside', [stage('return').text], stage('return').guide);
    await pickSet('starter-seat-right', 573, 431, 70);
    const duringDecorate = await snapshot();
    check(duringDecorate && canonical(duringDecorate.tutorial) === canonical(beforeDecorate.tutorial) && duringDecorate.items_sha256 === beforeDecorate.items_sha256,
      'Visible live tutorial step4 keeps the durable entry-step3 and layout baseline until Apply');
    // #559: in this disposable edit only, the nearer set's visible top lies
    // over the original chair cell. Read both owners, never press Sell.
    // Grab the visible top, not the floor shadow between the table legs.
    await page.mouse.click(615, 392);
    await page.keyboard.press('r');
    await page.keyboard.press('Escape');
    await page.mouse.click(368, 799); // Basic table set in the first shop slot.
    await page.mouse.click(572, 443);
    await page.keyboard.press('Escape');
    await pickSet('overlap-front-top', 572, 413, 280);
    await pickSet('overlap-rear-top', 615, 392, 70);
    // Move a pair against the wall and cover another panel with a tall
    // purchase. The very same pixel must expose Wall only after Store.
    const storeAndReveal = async (name, x, y, price, cropX, storeX) => {
      await page.mouse.click(x, y);
      await visible(name + '-in-front', ['Sell +' + price], [cropX, 624, 74, 27], CUE_MS,
        {pixelScale: 2, exactLabel: true});
      await page.mouse.click(storeX, 640);
      await page.mouse.click(x, y);
      await visible(name + '-behind', ['Wall'], [581, 624, 50, 28], CUE_MS,
        {pixelScale: 2, exactLabel: true});
      await page.keyboard.press('Escape');
    };
    await page.mouse.move(615, 392);
    await page.mouse.down();
    await page.mouse.move(744, 332, {steps: 8});
    await page.mouse.up();
    await page.keyboard.press('Escape');
    await storeAndReveal('table-wall', 745, 327, 70, 715, 683);
    await page.mouse.click(1008, 725); // Decor.
    await page.mouse.click(942, 799); // Bookshelf.
    await page.mouse.click(917, 443); // Placement still uses the floor cell.
    await page.keyboard.press('Escape');
    await storeAndReveal('shelf-wall', 930, 395, 110, 700, 664);
    await page.mouse.click(...stage('return').cancel); // Cancel the entire edit, not just selection.
    await visible('overlap-cancel', [stage('decorate').text], stage('decorate').guide);
    const restored = await waitState('overlap-cancel-saved', s => s.tutorial.step === 3 && s.items_sha256 === beforeDecorate.items_sha256);
    validateProgress(restored, layout, initial);
    await click('decorate');
    await visible('return-after-cancel', [stage('return').text], stage('return').guide);
    await click('return');
    // The first tap belongs to the save reveal, even while its backdrop is
    // fading in and OCR can already read the service card underneath it.
    report.stage = 'saving-reveal';
    const revealDeadline = budget.deadline(CUE_MS);
    await page.waitForFunction(() => window.LittleLeafSaving &&
      document.querySelectorAll('div[aria-hidden="true"] > img[src^="data:image/webp;"]').length >= 2,
    null, {timeout: budget.remaining(revealDeadline)});
    await page.mouse.click(VIEWPORT.width / 2, VIEWPORT.height / 2);
    await page.waitForFunction(() => !window.LittleLeafSaving, null, {timeout: budget.remaining(revealDeadline)});
    const serviceCard = await visible('service-explanation', [stage('order').text], stage('order').guide);
    await visible('service-next-button', ['Next'], completionButtonRegion(stage('order')), CUE_MS,
      {pixelScale: 2, exactLabel: true, cardFrame: serviceCard});
    await waitState('service-explanation-saved', s => s.tutorial.step === 5);
    await compactTip('service');
    await click('order');
    const checkoutCard = await visible('checkout-explanation', [stage('payment').text], stage('payment').guide);
    await visible('checkout-next-button', ['Next'], completionButtonRegion(stage('payment')), CUE_MS,
      {pixelScale: 2, exactLabel: true, cardFrame: checkoutCard});
    await waitState('checkout-explanation-saved', s => s.tutorial.step === 6);
    await compactTip('checkout');
    await click('payment');
    await waitState('guide-ready', s => s.tutorial.step === 7);
    report.completion_deadline_seconds = (budget.startCompletion() - started) / 1000;
    const doneCard = await visible('guide-ready-to-play', [stage('complete').text], stage('complete').guide);
    await visible('completion-done-button', ['Done'], completionButtonRegion(stage('complete')), CUE_MS,
      {pixelScale: 2, exactLabel: true, cardFrame: doneCard});
    await compactTip('done');
    await click('complete');
    const finished = await waitState('tutorial-completed', s => s.tutorial.status === 'completed' && s.tutorial.step === 7);
    // Background service may run while the guide is read. Economic reconciliation
    // rejects any extra tutorial reward without pretending genuine meals freeze.
    validateProgress(finished, layout, initial);
    check(finished.open, 'Completed tutorial leaves the cafe open for ordinary play');
    report.tutorial_completed_seconds = elapsed();
    report.tutorial_completion = {requires_order: false, requires_payment: false, served: finished.served};
    await page.screenshot({path: path.join(output, 'tutorial-completed.png'), timeout: Math.min(10000, budget.remaining())});
    budget.remaining();

    // This separate test must still witness a real seated order and subsequent
    // checkout. It cannot delay the player's Next/Done or synthesize any work.
    const naturalStarted = Date.now();
    report.natural_budget_ms = {order: ORDER_MS, payment: PAYMENT_MS, stall: STALL_MS};
    budget = flowBudget(naturalStarted, Date.now, naturalStarted + ORDER_MS + PAYMENT_MS, ORDER_MS + PAYMENT_MS);
    const order = await waitState('independent-natural-order', s => hasSeatedOrder(s), ORDER_MS);
    check(order.tutorial.status === 'completed', 'Natural-service observation starts after the tutorial is dismissed');
    await page.screenshot({path: path.join(output, 'natural-order-after-tutorial.png'), timeout: Math.min(10000, budget.remaining())});
    const paid = await waitState('natural-payment', paymentObserver(order), PAYMENT_MS);
    validateNaturalPayment(paid, order, layout, initial);
    check(true, 'Independent natural-service gate observed an actual order and genuine payment');
    report.natural_service = {status: 'passed', seconds: (Date.now() - naturalStarted) / 1000,
      ordered_served: order.served, paid_served: paid.served, earned_delta: paid.earned - order.earned};
    report.first_payment_seconds = elapsed();
    await page.screenshot({path: path.join(output, 'natural-payment-after-tutorial.png'), timeout: Math.min(10000, budget.remaining())});
    check(report.errors.length === 0, 'No exported engine or browser errors');
    report.duration_seconds = elapsed();
    await context.close();

    // A new, empty origin profile, after the full pointer and payment gates.
    // Capture the actual rings for review; Enter must activate each named
    // control. The guide text alone cannot prove who received keyboard focus.
    const keys = await freshContext();
    const keyStart = Date.now();
    observations = report.keyboard = {snapshots: [], browser_state_changes: [],
      omitted_browser_state_changes: 0, keys: [], start_seconds: elapsed()};
    initial = undefined; lastRevision = -1; lastBrowserState = null;
    budget = keyboardBudget(keyStart);
    observations.budget_ms = {ui: 4 * CUE_MS, acknowledgement_each: SAVE_MS, hard: 4 * CUE_MS + 3 * SAVE_MS};
    observations.actions = budget.timings;
    await budget.guard(() => navigateFreshGame(page, url + '/index.html'));
    const fresh = await budget.guard(() => page.evaluate(() => JSON.parse(window.__littleLeafVault.bootJson)));
    check(fresh.ok && fresh.source === 'fresh' && fresh.revision === 0 && fresh.payload === null, 'Keyboard route boots from another fresh profile');
    await budget.guard(() => visible('keyboard-closed', ['Tap to open', 'Skip'], stage('open').guide), CUE_MS);
    initial = await budget.guard(() => waitState('keyboard-first-save', s => !s.open && s.tutorial.step === 0), SAVE_MS);
    const canvasFocused = () => page.evaluate(() =>
      document.hasFocus() && document.activeElement === document.getElementById('canvas'));
    const press = async key => {
      await budget.guard(() => page.keyboard.press(key));
      observations.keys.push(key);
      if (key !== 'Enter') check(await budget.guard(canvasFocused), key + ' left browser focus on the game canvas');
    };
    // If the browser starts outside the canvas, tab into it as a player would.
    if (!await budget.guard(canvasFocused)) await press('Tab');
    for (const [name, tabs] of [['open', 1], ['staff', 2], ['staff_done', 1]]) {
      const current = stage(name);
      for (let i = 0; i < tabs; i++) await press('Tab');
      await budget.guard(() => visible('keyboard-focus-' + name, [current.text], current.guide), CUE_MS);
      const before = await budget.guard(() => snapshot(budget.signal));
      check(before?.tutorial.step === current.step, 'Tab alone did not activate ' + name);
      await press('Enter');
      await budget.observe(name, before, current.step, async isAck => {
        const focused = await canvasFocused();
        budget.remaining();
        check(focused, 'Enter left browser focus on the game canvas');
        return waitState('keyboard-activated-' + name, isAck);
      });
    }
    await budget.guard(() => visible('keyboard-after-done', [stage('decorate').text], stage('decorate').guide), CUE_MS);
    check(report.errors.length === 0, 'No exported keyboard or browser errors');
    observations.duration_seconds = (Date.now() - keyStart) / 1000;
    observations.ui_ms = Date.now() - keyStart - observations.actions.reduce((n, a) => n + a.ack_ms - a.enter_ms, 0);
    await keys.close();
    report.status = 'passed'; report.browser_verified = true;
  } catch (error) {
    report.status = 'failed'; report.error = error.stack; process.exitCode = 1;
    if (page && report.startup && !report.startup.native_ready) report.startup.failure_state = await captureStartupState(page);
    if (page && !page.isClosed()) try {await page.screenshot({path: path.join(output, 'failure-state.png'), timeout: 10000});} catch (captureError) {report.failure_capture_error = String(captureError);}
  } finally {
    if (browser) await browser.close();
    if (server) {server.closeAllConnections(); await new Promise(resolve => server.close(resolve));}
    fs.writeFileSync(path.join(output, 'fresh-tutorial-browser.json'), JSON.stringify(report, null, 2) + '\n');
    console.log(JSON.stringify(report, null, 2));
  }
}
if (require.main === module) main();
module.exports = {installStartupTimeline,captureViewport, paymentObserver, ORDER_MS, PAYMENT_MS, validateLayout, validateBinding, summarize, validateProgress, validateNaturalPayment, recognizeCue, completionButtonRegion, cuePixelScale, flowBudget, keyboardBudget, matchesCue, navigateFreshGame, observePageFailures, observeStartup, captureStartupState};
