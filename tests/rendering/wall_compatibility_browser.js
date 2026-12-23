'use strict';
// Actual, unchanged old/new Web exports. CI only: fresh sandboxed context,
// one loopback origin, synthetic data. Never launch against a user profile.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const http = require('node:http');
const cp = require('node:child_process');
const {installEngineLaunchHook} = require('../tooling/engine_launch_hook');
const {hash, canonical, within, verifyExport, verifyPreflightBinding, verifyCandidateSources, requireVisibleText, requireWallBackText, verifyLayout, selectWallReplacement, progress, assertPreserved, verifyCodecProjection, assertImported, archiveRows, assertOriginalArchived} = require('./wall_compatibility_helpers');
const root = path.resolve(__dirname, '../..');
const fixtureDir = path.join(__dirname, '../fixtures/wall-compatibility');
const contract = JSON.parse(fs.readFileSync(path.join(fixtureDir, 'contract.json')));

// Observation only. Every original storage method and save callback is invoked
// with its original receiver/arguments and its return value is preserved. No
// request, transaction, validator or acknowledgement is replaced or suppressed.
function observeOwnedTestPage() {
  const observation = window.__wallCompatibility = {saveStarts: 0, saves: [], clients: 0, writes: [], transactions: [], launchArgs: null};
  // Only armed around critical, real mouse clicks in Case B. No input handler
  // is wrapped, cancelled or paced by the observer itself.
  window.__wallTestGesture = null;
  for (const type of ['mousedown', 'mouseup']) {
    window.addEventListener(type, event => {
      const gesture = window.__wallTestGesture;
      if (gesture && gesture.length < 4) gesture.push({type, button: event.button, x: event.clientX, y: event.clientY,
        trusted: event.isTrusted, canvas: event.target?.id === 'canvas'});
    }, {capture: true, passive: true});
  }
  const relevant = name => name === 'little-leaf.authoritative.v1' || name === '/userfs';
  for (const method of ['add', 'put', 'delete', 'clear']) {
    const original = IDBObjectStore.prototype[method];
    IDBObjectStore.prototype[method] = function(...args) {
      if (relevant(this.transaction.db.name)) {
        const entry = {database: this.transaction.db.name, store: this.name, method, outcome: 'pending'};
        observation.writes.push(entry);
        this.transaction.addEventListener('complete', () => {entry.outcome = 'committed';}, {once: true});
        this.transaction.addEventListener('abort', () => {entry.outcome = 'aborted';}, {once: true});
      }
      return original.apply(this, args);
    };
  }
  for (const method of ['update', 'delete']) {
    const original = IDBCursor.prototype[method];
    IDBCursor.prototype[method] = function(...args) {
      const store = this.source.objectStore || this.source;
      if (relevant(store.transaction.db.name)) observation.writes.push({database: store.transaction.db.name, store: store.name, method: 'cursor.' + method});
      return original.apply(this, args);
    };
  }
  const transaction = IDBDatabase.prototype.transaction;
  IDBDatabase.prototype.transaction = function(...args) {
    const tx = transaction.apply(this, args);
    if (relevant(this.name) && tx.mode === 'readwrite') {
      const entry = {database: this.name, outcome: 'pending'};
      observation.transactions.push(entry);
      tx.addEventListener('complete', () => {entry.outcome = 'committed';}, {once: true});
      tx.addEventListener('abort', () => {entry.outcome = 'aborted';}, {once: true});
    }
    return tx;
  };
  const remove = IDBFactory.prototype.deleteDatabase;
  IDBFactory.prototype.deleteDatabase = function(name, ...args) {
    if (relevant(name)) observation.writes.push({database: name, method: 'deleteDatabase'});
    return remove.call(this, name, ...args);
  };
  let client;
  Object.defineProperty(window, '__littleLeafVault', {configurable: true, get() {
    // The shell opens the vault before launch. Only Godot's later startup
    // read precedes the first game tick and its dirty-save timer.
    if (observation.launchArgs !== null && observation.startupMs === undefined)
      observation.startupMs = performance.now();
    return client;
  }, set(value) {
    client = value; observation.clients++;
    const save = value.save;
    value.save = function(payload, revision, profileId, callback) {
      observation.saveStarts++;
      return save.call(this, payload, revision, profileId, function(...args) {
        try {
          const result = JSON.parse(args[0]);
          observation.saves.push({ok: result.ok, code: result.code || null, revision: result.revision ?? null,
            durable: result.durable || false, creditedCoins: result.creditedCoins ?? null});
        } catch (_) {
          observation.saves.push({ok: false, observation_error: 'Malformed save acknowledgement'});
        }
        // Even malformed replies still reach the real controller unchanged.
        return callback(...args);
      });
    };
  }});

}

async function readSnapshot(page) {
  return page.evaluate(async () => {
    function encode(value) {
      if (value instanceof Date) return {date: value.toISOString()};
      if (ArrayBuffer.isView(value)) return {type: value.constructor.name, bytes: Array.from(new Uint8Array(value.buffer, value.byteOffset, value.byteLength))};
      if (value instanceof ArrayBuffer) return {type: 'ArrayBuffer', bytes: Array.from(new Uint8Array(value))};
      if (Array.isArray(value)) return value.map(encode);
      if (value && typeof value === 'object') return Object.fromEntries(Object.keys(value).sort().map(key => [key, encode(value[key])]));
      return value;
    }
    async function rows(name, store) {
      const db = await new Promise((resolve, reject) => {
        const q = indexedDB.open(name); q.onerror = () => reject(q.error);
        q.onupgradeneeded = () => {q.transaction.abort(); reject(Error('Expected seeded database is absent'));};
        q.onsuccess = () => resolve(q.result);
      });
      try {
        return await new Promise((resolve, reject) => {
          const tx = db.transaction(store, 'readonly'), keys = tx.objectStore(store).getAllKeys(), values = tx.objectStore(store).getAll();
          tx.oncomplete = () => resolve(keys.result.map((key, i) => [key, encode(values.result[i])]));
          tx.onabort = () => reject(tx.error);
        });
      } finally {db.close();}
    }
    return {authority: await rows('little-leaf.authoritative.v1', 'profiles'), legacy: await rows('/userfs', 'FILE_DATA')};
  });
}
const active = snapshot => snapshot.authority.find(([key]) => key === 'active')[1];
async function observation(page) {return page.evaluate(() => structuredClone(__wallCompatibility));}
const stoppedClockPages = new WeakMap();
const phaseByPage = new WeakMap();
const directPhase = (_name, _ms, run) => run();
const phaseOn = (page, name, ms, run) => (phaseByPage.get(page) || directPhase)(name, ms, run);

// Node host clock only; Playwright page clock never controls these deadlines.
// The fallible operation is not retried after timeout. Journal before issuing
// it so a killed parent still retains the last named in-flight phase.
function createPhaseRunner(writeLine, timeout = setTimeout, cancel = clearTimeout) {
  let next = 0;
  return async (name, ms, run) => {
    const id = ++next;
    const started = process.hrtime.bigint();
    let timer;
    const note = state => writeLine({id, name, state, at: new Date().toISOString(),
      elapsed_ms: Number(process.hrtime.bigint() - started) / 1000000, deadline_ms: ms});
    note('started');
    try {
      const deadline = new Promise((_resolve, reject) => {
        timer = timeout(() => {
          const error = Error('Case B host deadline: ' + name + ' (' + ms + ' ms)');
          error.phaseId = id;
          reject(error);
        }, ms);
      });
      const result = await Promise.race([deadline, Promise.resolve().then(run)]);
      note('completed');
      return result;
    } catch (error) {
      note(error?.phaseId === id ? 'timed-out' : 'failed');
      throw error;
    } finally {cancel(timer);}
  };
}
const nodeWait = ms => new Promise(resolve => setTimeout(resolve, ms));

// Only Case B's exact-input window is clock-stepped. The game still executes
// its real callbacks, but wall time spent on screenshots/OCR cannot trigger
// periodic saving or change the fixture's original R. All save/IDB gates remain.
const CASE_B_MAX_VIRTUAL_MS = 40000;
async function freezeCaseBClock(page, startupMs) {
  assert(Number.isFinite(startupMs) && startupMs >= 0, 'Case B observed Godot startup before reading the fixture');
  const frames = page.context().pages().flatMap(peer => peer.frames());
  const samples = await phaseOn(page, 'clock: sample context wall times', 8000, () => Promise.all(frames.map(frame => frame.evaluate(() => Date.now()))));
  assert(samples.length > 0 && samples.every(Number.isFinite), 'Case B browser clocks have finite wall times');
  const anchor = Math.ceil(Math.max(...samples));
  const before = await phaseOn(page, 'clock: read pre-pause monotonic tick', 8000, () => page.evaluate(() => performance.now()));
  // Playwright applies this clock context-wide, including the loaded old tab.
  // Freeze wall time at a common anchor first: scheduler latency and clock
  // skew cannot turn the pause into a backward fast-forward. Unfix wall time
  // after pausing, without resetting or advancing the real simulation clock.
  await phaseOn(page, 'clock: align wall time', 8000, () => page.clock.setFixedTime(anchor));
  await phaseOn(page, 'clock: pause without jump', 8000, () => page.clock.pauseAt(anchor));
  await phaseOn(page, 'clock: restore wall-time progression while paused', 8000, () => page.clock.setSystemTime(anchor));
  const elapsed = await phaseOn(page, 'clock: read paused monotonic tick', 8000, () => page.evaluate(() => performance.now()));
  assert(Number.isFinite(before) && before >= startupMs && Number.isFinite(elapsed) && elapsed >= before && elapsed - startupMs < CASE_B_MAX_VIRTUAL_MS,
    'Case B loaded inside the controlled pre-autosave window');
  stoppedClockPages.set(page, startupMs);
}
async function settleInput(page, ms, afterMouse = false) {
  if (!stoppedClockPages.has(page)) return page.waitForTimeout(ms);
  const delta = Math.max(34, ms);
  const startupMs = stoppedClockPages.get(page);
  const limit = startupMs + CASE_B_MAX_VIRTUAL_MS;
  const before = await page.evaluate(() => performance.now());
  assert(Number.isFinite(before) && before >= startupMs && before + delta <= limit,
    'Case B exhausted its controlled pre-autosave time before the expected UI appeared');
  let remaining = delta;
  // The real mouse-down and mouse-up have already been dispatched by the
  // browser. Do not burst multiple RAFs even after input: the wall review can
  // need an expensive first redraw. Coalesce each <=100ms quantum into one
  // due RAF; keep actual OCR and durable save acknowledgements authoritative.
  // Keep the same 34ms first quantum after a click; later waits remain
  // below Godot's default 8/60s process-step clamp.
  while (remaining > 0) {
    const step = Math.min(remaining, afterMouse && remaining === delta ? 34 : 100);
    await phaseOn(page, 'clock: settle one due RAF (' + step + ' ms virtual)', 8000, () => page.clock.fastForward(step));
    remaining -= step;
  }
  const after = await page.evaluate(() => performance.now());
  assert(Math.abs(after - before - delta) <= 1 && after <= limit,
    'Case B clock advanced exactly the requested UI settling time');
}
async function settleCaseBTrayOpening(page) {
  assert(stoppedClockPages.has(page), 'Case B tray opening requires controlled game time');
  // The Tables label can be visible while the complete tray still refuses
  // pointer input. Its opening tween restores it only after 0.20s game time.
  // At scale .1 give 2.5s virtual time, in the same bounded RAF quanta as OCR.
  let remaining = 2500;
  while (remaining > 0) {
    const step = Math.min(remaining, 400);
    await phaseOn(page, 'tray opening: settle before category input (' + step + ' ms virtual)',
      13000, () => settleInput(page, step));
    remaining -= step;
  }
}
function assertSingleCanvasGesture(name, point, events) {
  assert(Array.isArray(events) && events.length === 2 &&
    events.every((event, index) => event.type === ['mousedown', 'mouseup'][index] && event.button === 0 &&
      event.trusted === true && event.canvas === true &&
      Math.abs(event.x - point[0]) <= 1 && Math.abs(event.y - point[1]) <= 1),
    'Case B expected one trusted canvas mouse-down/up at the bound ' + name + ' point');
}
async function clickCaseBWallStep(page, click, name, delay) {
  await click(page, 'new', name, delay);
  if (name === 'decorate') await settleCaseBTrayOpening(page);
}
async function resumeCaseBClock(page) {
  await phaseOn(page, 'clock: resume before lifecycle', 8000, () => page.clock.resume());
  stoppedClockPages.delete(page);
}
async function idle(page, minimumSaves = 0) {
  // Apply renders its busy state before it starts saving. An empty queue at
  // that point does not acknowledge the gesture we just dispatched.
  const settled = minimum => {
    const {saveStarts, saves} = window.__wallCompatibility;
    return saveStarts >= minimum && saveStarts === saves.length;
  };
  if (stoppedClockPages.has(page)) {
    // IDB completion is a browser event, not a time-triggered game callback.
    // Poll from Node so a stopped page timer cannot hide a missing acknowledgement.
    for (let i = 0; i < 150; i++) {
      if (await page.evaluate(settled, minimumSaves)) return;
      await nodeWait(100);
    }
    throw Error('Timed out awaiting actual save acknowledgement with the UI clock paused');
  }
  await page.waitForFunction(settled, minimumSaves, {timeout: 15000});
}
async function stableSnapshot(page) {
  let previous = '', count = 0;
  for (let i = 0; i < 50; i++) {
    const snapshot = await readSnapshot(page), serialized = canonical(snapshot);
    count = serialized === previous ? count + 1 : 0; previous = serialized;
    if (count >= 5) return snapshot;
    await page.waitForTimeout(100);
  }
  throw Error('Authority never became quiescent for the boundary snapshot');
}
async function seed(page, oldSource, oldText, newSource, newText) {
  await page.addScriptTag({content: oldSource});
  const first = await page.evaluate(async text => {
    const legacy = JSON.parse(text); legacy.version = 13; delete legacy.layout_motion_format;
    await new Promise((resolve, reject) => {
      const q = indexedDB.open('/userfs', 21);
      q.onupgradeneeded = () => q.result.createObjectStore('FILE_DATA');
      q.onerror = () => reject(q.error);
      q.onsuccess = () => {
        const db = q.result, tx = db.transaction('FILE_DATA', 'readwrite');
        tx.objectStore('FILE_DATA').put({contents: new Int8Array(new TextEncoder().encode(JSON.stringify(legacy)).buffer), mode: 33188, timestamp: new Date(1000)}, '/userfs/synthetic/little_leaf_cafe_v13.json');
        tx.oncomplete = () => {db.close(); resolve();}; tx.onabort = () => {db.close(); reject(tx.error);};
      };
    });
    const client = LittleLeafVault.createClient(), boot = await client.boot();
    if (!boot.ok || boot.source !== 'legacy-v13') throw Error('Old vault must verify signed-byte synthetic legacy');
    const result = await client.commit(text, boot.revision, boot.profileId); client.close(); return result;
  }, oldText);
  assert(first.ok && first.durable && first.creditedCoins === 1000 && first.revision === 1, 'Exact old vault creates durable receipt');
  if (newText) {
    await page.addScriptTag({content: newSource});
    const committed = await page.evaluate(async text => {
      const payload = JSON.parse(text); payload.coins += 1000;
      const client = LittleLeafVault.createClient(), boot = await client.boot();
      const result = await client.commit(JSON.stringify(payload), boot.revision, boot.profileId); client.close(); return result;
    }, newText);
    assert(committed.ok && committed.durable && committed.revision === 2 && committed.creditedCoins === 0);
  }
  return readSnapshot(page);
}

async function main() {
  if (process.argv.includes('--parallel-cases')) {
    return require('./wall_compatibility_parallel').runParallel(process.argv.slice(2));
  }
  const argument = name => {const i = process.argv.indexOf('--' + name); assert(i >= 0 && process.argv[i + 1], '--' + name + ' is required'); return path.resolve(process.argv[i + 1]);};
  const selectedCase = process.argv.includes('--case') ? process.argv[process.argv.indexOf('--case') + 1] : 'all';
  assert(['all', 'old_opened_after_new', 'already_open_old'].includes(selectedCase), 'Unknown compatibility case');
  const oldWeb = argument('old-web'), newWeb = argument('new-web'), oldSourceRoot = argument('old-source');
  const layoutDir = argument('layout-dir'), output = argument('output');
  const tesseract = process.env.TESSERACT_BIN || 'tesseract';
  fs.mkdirSync(output, {recursive: true});
  const report = {status: 'running', browser_verified: false, synthetic_only: true, checks: [], cases: {}, errors: []};
  const check = (ok, label) => {assert(ok, label); report.checks.push(label);};
  let browser, server, forceExit = false;
  const caseB = selectedCase === 'old_opened_after_new' ? directPhase : createPhaseRunner(line =>
    fs.appendFileSync(path.join(output, 'wall-compatibility-phases.jsonl'), JSON.stringify(line) + '\n'));
  try {
    const preflight = JSON.parse(fs.readFileSync(path.join(layoutDir, 'preflight.json')));
    assert.equal(preflight.status, 'passed');
    const newCommit = cp.execFileSync('git', ['rev-parse', 'HEAD'], {cwd: root, encoding: 'utf8'}).trim();
    assert.equal(preflight.new_commit, newCommit); assert.equal(preflight.old_commit, contract.old_commit);
    const manifests = {
      old: verifyExport(oldWeb, contract.old_commit, {'web/little_leaf_vault.js': contract.old_vault_sha256}),
      new: verifyExport(newWeb, newCommit, preflight.production_sha256.new)
    };
    for (const [label, web, source] of [['old', oldWeb, oldSourceRoot], ['new', newWeb, root]]) {
      verifyPreflightBinding(web, source, manifests[label], preflight.production_sha256[label], preflight.export_manifest_sha256[label]);
    }
    verifyCandidateSources(preflight.production_sha256.new, contract.candidate_required_sources);
    assert.equal(canonical(manifests.old.toolchain_receipt), canonical(manifests.new.toolchain_receipt));
    const layouts = {};
    for (const label of ['old', 'new']) {
      const file = fs.readFileSync(path.join(layoutDir, label + '-layout.json'));
      assert.equal(hash(file), preflight.layouts[label].sha256);
      layouts[label] = JSON.parse(file); verifyLayout(layouts[label], label);
    }
    const fixtures = {};
    for (const [name, digest] of Object.entries(contract.fixture_sha256)) {
      const bytes = fs.readFileSync(path.join(fixtureDir, name)); assert.equal(hash(bytes), digest); fixtures[name] = bytes.toString('utf8');
    }
    assert.equal(preflight.layout_fixture_sha256, hash(fs.readFileSync(path.join(root, 'tests/fixtures/wall_compatibility_layout.gd'))), 'Native layout producer is the exact candidate test source');
    for (const [name, fixture] of Object.entries(fixtures)) verifyCodecProjection(layouts.new.codec_fixtures?.[name], fixture);
    verifyCodecProjection(layouts.new.expected_edit, fixtures['old-format1.json']);
    const oldSource = fs.readFileSync(path.join(oldSourceRoot, 'web/little_leaf_vault.js'), 'utf8');
    const newSource = fs.readFileSync(path.join(root, 'platform/web/little_leaf_vault.js'), 'utf8');
    assert.equal(hash(oldSource), contract.old_vault_sha256);
    assert.equal(hash(newSource), preflight.production_sha256.new['web/little_leaf_vault.js']);
    report.inputs = {old_commit: contract.old_commit, new_commit: newCommit, fixture_sha256: contract.fixture_sha256,
      old_vault_sha256: hash(oldSource), new_vault_sha256: hash(newSource),
      export_files: {old: manifests.old.files, new: manifests.new.files}, preflight_sha256: hash(fs.readFileSync(path.join(layoutDir, 'preflight.json')))};
    report.ocr = {version: cp.execFileSync(tesseract, ['--version'], {encoding: 'utf8'}).split('\n')[0],
      wall_back: {psm: 7, scale: 3, thresholding_method: 2, thresholding_mode: 'sauvola'}};
    server = http.createServer((req, res) => {
      try {
        const pathname = decodeURIComponent(new URL(req.url, 'http://127.0.0.1').pathname);
        res.setHeader('Cache-Control', 'no-store');
        if (pathname === '/favicon.ico') {res.writeHead(204); return res.end();}
        if (pathname === '/fixture') {res.setHeader('Content-Type', 'text/html'); return res.end('<title>Disposable wall compatibility fixture</title>');}
        const label = pathname.split('/')[1]; assert(['old', 'new'].includes(label));
        const file = within(label === 'old' ? oldWeb : newWeb, pathname.slice(label.length + 2));
        assert(fs.statSync(file).isFile());
        res.setHeader('Content-Type', ({'.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm', '.png': 'image/png'})[path.extname(file)] || 'application/octet-stream');
        res.end(fs.readFileSync(file));
      } catch (_) {res.writeHead(404); res.end();}
    });
    await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
    const origin = 'http://127.0.0.1:' + server.address().port;
    const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
    const channel = process.env.PLAYWRIGHT_CHROMIUM_CHANNEL || undefined;
    browser = await caseB('Chromium launch', 35000, () => chromium.launch({headless: false, chromiumSandbox: true, channel}));
    report.browser = {channel: channel || 'bundled Chromium', version: browser.version(),
      playwright: require(path.join(process.env.PLAYWRIGHT_MODULE || 'playwright', 'package.json')).version, sandbox: true};
    const createPage = async (context, scale) => {
      const page = await context.newPage();
      await page.addInitScript(observeOwnedTestPage);
      await page.addInitScript(installEngineLaunchHook, {
        args: ['--time-scale', String(scale), '--', '--skip-intro'], reportKey: '__wallCompatibility'});
      page.on('pageerror', error => report.errors.push(String(error)));
      page.on('crash', () => report.errors.push('Exported game page crashed'));
      page.on('console', message => {if (message.type() === 'error' || /SCRIPT ERROR:|^ERROR:|Aborted\(|RuntimeError/.test(message.text())) report.errors.push(message.text());});
      return page;
    };
    const createContext = async () => {
      const context = await browser.newContext({viewport: {width: 1360, height: 880}, deviceScaleFactor: 1, serviceWorkers: 'block'});
      await context.route('**/*', route => {
        if (new URL(route.request().url()).origin === origin) return route.continue();
        report.errors.push('Unexpected non-loopback request blocked in disposable test context');
        return route.abort();
      });
      return context;
    };
    const boot = async (page, label, revision) => {
      await phaseOn(page, label + ' boot: navigate', 35000, () => page.goto(origin + '/' + label + '/index.html'));
      await phaseOn(page, label + ' boot: first rendered frame', 91000, () => page.waitForFunction(() => !document.getElementById('status'), null, {timeout: 90000}));
      await page.waitForTimeout(500);
      // Sample before the harness itself reads the vault. A missing game
      // access must fail Case B rather than start the timer at this probe.
      const started = await observation(page);
      const result = await page.evaluate(() => JSON.parse(__littleLeafVault.bootJson));
      check(result.ok && result.source === 'authority' && result.revision === revision, label + ' actual export reads the expected verified authority revision');
      check(started.launchArgs !== null, label + ' accepts supported runtime launch arguments');
      return started.startupMs;
    };
    const click = async (page, label, name, delay = 250) => {
      const point = layouts[label].points[name]; assert(point && point.length === 2, 'Derived point ' + name);
      const trace = label === 'new' && stoppedClockPages.has(page) && ['segment', 'apply'].includes(name);
      if (trace) await phaseOn(page, 'gesture: arm ' + name, 8000, () => page.evaluate(() => {window.__wallTestGesture = [];}));
      await phaseOn(page, 'input: ' + label + ' ' + name, 8000, () => page.mouse.click(...point));
      if (trace) {
        const events = await phaseOn(page, 'gesture: snapshot ' + name, 8000, () => page.evaluate(() => {
          const seen = window.__wallTestGesture;
          window.__wallTestGesture = null;
          return seen;
        }));
        (report.case_b_gestures ||= []).push({name, point, events});
        assertSingleCanvasGesture(name, point, events);
      }
      await phaseOn(page, 'settle input: ' + label + ' ' + name, 13000, () => settleInput(page, delay, true));
    };
    const screenText = async (page, label, name, phrases) => {
      await page.waitForTimeout(200);
      const screenshot = path.join(output, name + '.png'); await page.screenshot({path: screenshot});
      const crop = path.join(output, name + '-help.png');
      await page.screenshot({path: crop, clip: layouts[label].help_rect});
      const text = cp.execFileSync(tesseract, [crop, 'stdout', '-l', 'eng', '--psm', '6'], {encoding: 'utf8', timeout: 30000, env: {...process.env, OMP_THREAD_LIMIT: '1'}});
      fs.writeFileSync(path.join(output, name + '-ocr.txt'), text);
      requireVisibleText(text, phrases);
      check(true, name + ' rendered Help text verified by local OCR');
    };
    const screenUiText = async (page, name, region, phrases, retryTarget = null) => {
      const regions = (Array.isArray(region) ? region : [region]).map(key => {
        const spec = layouts.new.regions?.[key];
        assert(spec && spec.width > 0 && spec.height > 0, 'Derived UI region ' + key);
        return {key, ...spec};
      });
      const deadline = Date.now() + 45000;
      let lastError;
      do {
        // Build category selection is idempotent. The real tray disables input
        // during its opening tween, so a slow exported frame may ignore the
        // first click even after a fixed wall-clock delay. Never retry payment.
        if (retryTarget) await click(page, 'new', retryTarget, 0);
        await phaseOn(page, 'OCR: settle ' + name, 13000, () => settleInput(page, 400));
        await phaseOn(page, 'OCR: screenshot ' + name, 10000, () => page.screenshot({path: path.join(output, name + '.png'), timeout: 9500}));
        const texts = [];
        for (const spec of regions) {
          const {x, y, width, height} = spec;
          const crop = path.join(output, name + '-' + spec.key + '-crop.png');
          const png = await phaseOn(page, 'OCR: crop ' + name + '/' + spec.key, 10000, () => page.screenshot({path: crop, clip: {x, y, width, height}, timeout: 9500}));
          let input = crop;
          if (spec.scale > 1) {
            // Preserve raw evidence. This separate OCR input repeats each
            // original pixel exactly, using an unattached canvas. It does not
            // change the game canvas, DOM, storage, or production code.
            const bytes = await page.evaluate(async ({base64, scale}) => {
              const raw = Uint8Array.from(atob(base64), character => character.charCodeAt(0));
              const bitmap = await createImageBitmap(new Blob([raw], {type: 'image/png'}));
              const canvas = new OffscreenCanvas(bitmap.width * scale, bitmap.height * scale);
              const context = canvas.getContext('2d'); context.imageSmoothingEnabled = false;
              context.drawImage(bitmap, 0, 0, canvas.width, canvas.height); bitmap.close();
              const blob = await canvas.convertToBlob({type: 'image/png'});
              return Array.from(new Uint8Array(await blob.arrayBuffer()));
            }, {base64: png.toString('base64'), scale: spec.scale});
            input = path.join(output, name + '-' + spec.key + '-ocr-input.png');
            fs.writeFileSync(input, Buffer.from(bytes));
          }
          // The complete back button includes its illustrated border. Use a
          // fixed local threshold mode for that crop only, never looser text.
          const threshold = spec.key === 'wall_back' ? ['-c', 'thresholding_method=2'] : [];
          texts.push(cp.execFileSync(tesseract, [input, 'stdout', '-l', 'eng', '--psm', String(spec.psm || 6), ...threshold],
            {encoding: 'utf8', timeout: Math.max(1000, Math.min(30000, deadline - Date.now())),
              env: {...process.env, OMP_THREAD_LIMIT: '1'}}));
        }
        const text = texts.join('\n');
        fs.writeFileSync(path.join(output, name + '-ocr.txt'), text);
        try {
          const backIndex = regions.findIndex(spec => spec.key === 'wall_back');
          if (backIndex >= 0) requireWallBackText(texts[backIndex]);
          requireVisibleText(text, phrases);
          check(true, name + ' rendered UI state verified before the next action');
          return;
        } catch (error) {lastError = error;}
      } while (Date.now() < deadline);
      throw lastError;
    };
    const assertUnchanged = async (page, baseline, name) => {
      const after = await stableSnapshot(page);
      check(canonical(after) === canonical(baseline), name + ': all authority/identity/previous/receipt and legacy bytes unchanged');
      const observed = await observation(page);
      check(observed.writes.length === 0, name + ': zero old-client authority or legacy mutation calls');
      return {before_sha256: hash(canonical(baseline)), after_sha256: hash(canonical(after)), observation: observed};
    };
    const verifyNewReload = async (context, baseline, name, importedFixture = null) => {
      const page = await createPage(context, 0);
      await page.bringToFront();
      await boot(page, 'new', active(baseline).revision);
      const starts = (await observation(page)).saveStarts;
      await click(page, 'new', 'business');
      await click(page, 'new', 'decorate');
      check((await observation(page)).saveStarts === starts, name + ': operating toggle and Decorate entry stay dirty without an operation save');
      await click(page, 'new', 'apply'); await idle(page, starts + 1);
      const observed = await observation(page);
      check(observed.saveStarts === starts + 1 && observed.saves.length === starts + 1 && observed.saves.at(-1).ok && observed.saves.at(-1).durable,
        name + ': actual reloaded new controller accepts model and completes an immediate Apply save');
      const after = await readSnapshot(page);
      if (importedFixture) {
        assertImported(active(baseline), active(after), fixtures[importedFixture], layouts.new.codec_fixtures[importedFixture]);
        assertOriginalArchived(baseline, after);
      } else {
        assertPreserved(active(baseline), active(after));
        check(canonical(archiveRows(after)) === canonical(archiveRows(baseline)), name + ': original archive bytes retained across reload');
      }
      check(canonical(after.legacy) === canonical(baseline.legacy), name + ': legacy bytes retained');
      await page.screenshot({path: path.join(output, name + '.png')});
      // A normal operating-open toggle is deliberately not part of the preserved
      // wall/wallet/receipt projection. Lifecycle saves may advance revision.
      return {revision_before: active(baseline).revision, revision_after: active(after).revision,
        preserved_progress_sha256: hash(canonical(progress(active(after))))};
    };

    // Case A: real old engine rejects a format it cannot understand. Scale 1
    // allows a full >15-second autosave interval while recovery pauses service.
    if (selectedCase === 'all' || selectedCase === 'old_opened_after_new') {
      const context = await createContext();
      try {
        const fixture = await context.newPage(); await fixture.goto(origin + '/fixture');
        const baseline = await seed(fixture, oldSource, fixtures['old-format1.json'], newSource, fixtures['new-format2.json']);
        const page = await createPage(context, 1); await page.bringToFront(); await boot(page, 'old', active(baseline).revision);
        await screenText(page, 'old', 'case-a-old-recovery', ['Invalid saved wall or finish data', 'original progress is unchanged']);
        for (let i = 0; i < 2; i++) {
          const clients = (await observation(page)).clients;
          await click(page, 'old', 'retry');
          await page.waitForFunction(previous => __wallCompatibility.clients > previous, clients);
          await screenText(page, 'old', 'case-a-retry-' + (i + 1), ['Invalid saved wall or finish data']);
        }
        await page.keyboard.press('Escape');
        await click(page, 'old', 'business'); await click(page, 'old', 'decorate');
        await page.waitForTimeout(16500);
        await page.keyboard.press('F1');
        await screenText(page, 'old', 'case-a-after-autosave', ['Invalid saved wall or finish data', 'original progress is unchanged']);
        report.cases.old_opened_after_new = await assertUnchanged(page, baseline, 'Case A');
        report.cases.old_opened_after_new.reload = await verifyNewReload(context, baseline, 'case-a-new-restored', 'new-format2.json');
      } finally {await context.close();}
    }
    // Case B: the old engine stays genuinely loaded throughout the real new UI
    // edit. Its scale 0 prevents unrelated old autosaves. With new scale .1,
    // controlled browser time keeps UI tweens working without spending the
    // 50-second dirty-save interval while the host processes OCR evidence.
    if (selectedCase === 'all' || selectedCase === 'already_open_old') {
      const context = await caseB('create isolated context', 12000, createContext);
      try {
        const fixture = await caseB('fixture: open seed page', 15000, async () => {
          const page = await context.newPage(); await page.goto(origin + '/fixture'); return page;
        });
        const seeded = await caseB('fixture: seed historical authority', 15000, () => seed(fixture, oldSource, fixtures['old-format1.json']));
        const [oldPage, newPage] = await caseB('create old and new test pages', 15000, async () =>
          [await createPage(context, 0), await createPage(context, .1)]);
        phaseByPage.set(oldPage, caseB); phaseByPage.set(newPage, caseB);
        await caseB('old boot: foreground', 8000, () => oldPage.bringToFront());
        await caseB('old boot: verify historical export', 115000, () => boot(oldPage, 'old', active(seeded).revision));
        // Prove the real old controller accepted its model, then restore the
        // operating state. A vault-only boot result is not engine acceptance.
        await click(oldPage, 'old', 'business'); await idle(oldPage);
        await click(oldPage, 'old', 'business'); await idle(oldPage);
        const acceptedOld = await observation(oldPage);
        check(acceptedOld.saves.length === 2 && acceptedOld.saves.every(result => result.ok && result.durable),
          'Actual old engine accepts format 1 and durably saves ordinary UI actions');
        // Let an ordinary page-hide save settle BEFORE the new engine loads R.
        await caseB('old lifecycle: hide and settle', 18000, async () => {await newPage.bringToFront(); await idle(oldPage);});
        const baseline = await stableSnapshot(fixture), revision = active(baseline).revision;
        const oldBoot = await oldPage.evaluate(() => JSON.parse(__littleLeafVault.bootJson));
        check(oldBoot.revision === revision && JSON.parse(oldBoot.payload).wall_format === 1, 'Genuinely loaded old engine and authority share revision R');
        // Start observation at R, before the new engine opens. Never clear a
        // post-commit old mutation, even if it happened on a focus transition.
        await oldPage.evaluate(() => {__wallCompatibility.writes = []; __wallCompatibility.transactions = []; __wallCompatibility.saves = []; __wallCompatibility.saveStarts = 0;});
        await caseB('clock: install before new navigation', 8000, () => newPage.clock.install());
        const startupMs = await caseB('new boot: verify shared authority R', 115000, () => boot(newPage, 'new', revision));
        await freezeCaseBClock(newPage, startupMs);
        report.case_b_clock = {startup_ms: startupMs, virtual_ms_at_freeze: (await newPage.evaluate(() => performance.now())) - startupMs,
          virtual_ms_limit: CASE_B_MAX_VIRTUAL_MS, scale: .1};
        await selectWallReplacement(
          (name, delay) => clickCaseBWallStep(newPage, click, name, delay),
          (name, region, phrases, retryTarget) => screenUiText(newPage, name, region, phrases, retryTarget),
          Object.hasOwn(layouts.new.points, 'build_next'));
        const captureConfirmFailure = async (evidence, screenshotName) => {
          // Failure-only reads preserve the original boundary observation before
          // context.close() discards it. No input, save, retry or timer is changed.
          try {evidence.authority_after = await readSnapshot(fixture);}
          catch (error) {evidence.authority_read_error = String(error);}
          for (const [label, page] of [['old', oldPage], ['new', newPage]]) {
            try {evidence[label + '_diagnostics'] = await page.evaluate(() => ({
              observation: structuredClone(__wallCompatibility),
              save_log: globalThis.LittleLeafSaveLog?.snapshot() || [],
              visibility: document.visibilityState, focused: document.hasFocus(),
              timestamp: new Date().toISOString()}));}
            catch (error) {evidence[label + '_diagnostic_error'] = String(error);}
          }
          try {await newPage.screenshot({path: path.join(output, screenshotName)});}
          catch (error) {evidence.screenshot_error = String(error);}
        };
        const confirmStartedAt = new Date().toISOString();
        const beforeConfirm = await observation(newPage);
        if (beforeConfirm.saveStarts !== 0) {
          const evidence = report.pre_confirm_failure = {synthetic_only: true,
            before: beforeConfirm, authority_before: baseline,
            started_at: confirmStartedAt, observed_at: new Date().toISOString(),
            pending_confirm_point: layouts.new.points.segment};
          await captureConfirmFailure(evidence, 'case-b-before-confirm-failure.png');
        }
        check(beforeConfirm.saveStarts === 0, 'New tray and product actions cause no save before the segment click');
        await click(newPage, 'new', 'segment'); await idle(newPage);
        const afterConfirm = await observation(newPage);
        const confirmFinishedAt = new Date().toISOString();
        if (afterConfirm.saveStarts !== 0) {
          const evidence = report.confirm_failure = {synthetic_only: true,
            before: beforeConfirm, after: afterConfirm, authority_before: baseline,
            started_at: confirmStartedAt, finished_at: confirmFinishedAt,
            derived_point: layouts.new.points.segment};
          await captureConfirmFailure(evidence, 'case-b-confirm-failure.png');
        }
        check(afterConfirm.saveStarts === 0, 'Segment click changes only the Decorate draft before Apply');
        check(canonical(await readSnapshot(fixture)) === canonical(baseline), 'Unapplied wall edit preserves every durable authority, wallet and ownership byte');
        await click(newPage, 'new', 'apply');
        await caseB('Apply: durable real IndexedDB acknowledgement', 17000, () => idle(newPage, afterConfirm.saveStarts + 1));
        const committed = await readSnapshot(fixture), payload = JSON.parse(active(committed).payload);
        report.new_ui_edit = {revision_before: revision, revision_after: active(committed).revision,
          building_format: payload.building_format, wall_format: payload.wall_format, target: layouts.new.expected_target, expected_segment: layouts.new.expected_segment,
          actual_segment: payload.built_walls?.find(wall => wall.axis === 'x' && wall.x === 2 && wall.z === 0) || null};
        check(active(committed).revision === revision + 1, 'Normal new UI edit commits exactly R+1');
        check(payload.building_format === 'little_leaf.grid_building.v2' && payload.wall_format === 4 && canonical(report.new_ui_edit.actual_segment) === canonical(layouts.new.expected_segment), 'Real new UI commits the expected one-tile centered grid wall edit');
        assertImported(active(baseline), active(committed), fixtures['old-format1.json'], layouts.new.expected_edit, layouts.new.expected_cost);
        assertOriginalArchived(baseline, committed);
        check(payload.coins === JSON.parse(active(baseline).payload).coins - layouts.new.expected_cost, 'Real new UI charges the expected wall price once');
        check(canonical(payload.wall_attachments) === canonical(JSON.parse(layouts.new.codec_fixtures['old-format1.json'].converted_payload).wall_attachments), 'Real new UI retains paid wide door geometry and ownership');
        check(canonical(active(committed).campaigns) === canonical(active(baseline).campaigns), 'New commit retains compensation receipt without a second grant');
        const newObserved = await observation(newPage);
        check(newObserved.saveStarts === 1 && newObserved.saves.length === 1 && newObserved.saves[0].ok && newObserved.saves[0].durable && newObserved.saves[0].revision === revision + 1 && newObserved.saves[0].creditedCoins === 0, 'Actual new controller receives durable R+1 acknowledgement');
        await caseB('Apply: committed screenshot', 10000, () => newPage.screenshot({path: path.join(output, 'case-b-new-committed.png'), timeout: 9500}));
        report.case_b_clock.virtual_ms_at_apply_ack = (await newPage.evaluate(() => performance.now())) - startupMs;
        await resumeCaseBClock(newPage);
        await caseB('new lifecycle: hide and settle', 18000, async () => {await oldPage.bringToFront(); await idle(newPage);});
        // Settle and close the successful new writer before testing forbidden
        // old writes. Otherwise a later foreground switch can legitimately
        // trigger another new page-hide save and muddy the byte-equality check.
        await newPage.close();
        const protectedSnapshot = await stableSnapshot(fixture);
        assertPreserved(active(committed), active(protectedSnapshot));
        check(canonical(archiveRows(protectedSnapshot)) === canonical(archiveRows(committed)), 'Page-hide lifecycle retains exact original archive bytes');
        await click(oldPage, 'old', 'business'); await idle(oldPage);
        let observed = await observation(oldPage);
        check(observed.saves.length === 1 && observed.saves[0].ok === false && observed.saves[0].code === 'REVISION_CONFLICT', 'Actual stale old UI save receives REVISION_CONFLICT from real IndexedDB CAS');
        await oldPage.keyboard.press('F1');
        await screenText(oldPage, 'old', 'case-b-old-conflict', ['Saving is paused to protect your progress', 'Another tab saved newer progress']);
        await oldPage.keyboard.press('Escape');
        await click(oldPage, 'old', 'business'); await click(oldPage, 'old', 'decorate');
        // Normal visibility transitions also request save through the engine.
        await fixture.bringToFront(); await oldPage.bringToFront(); await idle(oldPage);
        observed = await observation(oldPage);
        check(observed.saves.length === 1 && observed.saveStarts === 1, 'Repeated old UI/lifecycle attempts are suppressed by the faulted controller');
        report.cases.already_open_old = await assertUnchanged(oldPage, protectedSnapshot, 'Case B');
        report.cases.already_open_old.revision_r = revision;
        report.cases.already_open_old.edit_revision = active(committed).revision;
        report.cases.already_open_old.lifecycle_revision = active(protectedSnapshot).revision;
        const reloadBaseline = await stableSnapshot(fixture);
        assertPreserved(active(protectedSnapshot), active(reloadBaseline));
        await boot(oldPage, 'old', active(reloadBaseline).revision);
        await screenText(oldPage, 'old', 'case-b-old-reloaded', ['Invalid saved wall or finish data', 'original progress is unchanged']);
        await assertUnchanged(oldPage, reloadBaseline, 'Case B old reload');
        report.cases.already_open_old.reload = await verifyNewReload(context, reloadBaseline, 'case-b-new-restored');
      } finally {await caseB('close isolated context', 8000, () => context.close());}
    }
    check(report.errors.length === 0, 'Both actual exports run without unexpected script/browser errors');
    report.status = 'passed'; report.browser_verified = true;
  } catch (error) {
    report.status = 'failed'; report.error = error.stack; process.exitCode = 1;
  } finally {
    if (browser) {
      try {await caseB('close Chromium', 8000, () => browser.close());}
      catch (error) {report.errors.push('Browser cleanup: ' + String(error)); report.status = 'failed'; report.browser_verified = false; process.exitCode = 1; forceExit = true;}
    }
    if (server) {server.closeAllConnections(); await new Promise(resolve => server.close(resolve));}
    fs.writeFileSync(path.join(output, 'wall-compatibility-browser.json'), JSON.stringify(report, null, 2) + '\n');
    console.log(JSON.stringify(report, null, 2));
    if (forceExit) process.exit(1);
  }
}
if (require.main === module) main().catch(error => {console.error(error); process.exitCode = 1;});
module.exports = {observeOwnedTestPage, readSnapshot, freezeCaseBClock, settleInput, resumeCaseBClock, createPhaseRunner, clickCaseBWallStep, assertSingleCanvasGesture};
