'use strict';
// Temporary evidence for same-repository PR #651 only. No production runtime hooks.
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const http = require('node:http');
const path = require('node:path');
const cp = require('node:child_process');
const {canonical, hash, normalizedText, verifyExport} = require('../rendering/wall_compatibility_helpers');
const {navigateFreshGame, observePageFailures, recognizeCue} = require('./fresh_tutorial_browser');
const ROOT = path.resolve(__dirname, '../..');
const SHA = '5a0b6eae79673e9a98249d58188e0d72cb8b1e06';
const TREE = '0cf588e52048cb93acad85b663bd7151c0ca2cc2';
const HEAD = '35efb7bbefa6f24ff36d9fc67ffea3e2723dd90b';
const MAIN = 'afe06530434da8593965f92be1a191b6f703d687';
const WRAPPER = new Set(['.github/workflows/focused-tutorial-651-proof.yml',
  'tests/presentation/focused_tutorial_651_browser.js']);
const REL = '8c763dc88421a9f05f05282c0d816f273af54862cc47943b9e3050530aed509b';
const NATIVE = 'cd53a663b1d11b264ecf1014a307edc8ceb5ed993c490c81d075ed7c47bcee86';
const GAME_PCK = '8d4b3547025cb933bb86cfab8dac67bbc823f84c2e91e2e5e6b99f519790b539';
const WASM = '26b61ce95247012ab3dca3ff51e96d1cdbff44ee91a8c20a83e150afca83f1b6';
const SIZE = {width: 1360, height: 880};
const LIVE_HUD = {x: 773, y: 31, width: 34, height: 43};
const DRAFT = {x: 520, y: 363, width: 132, height: 106};
const CHROME = '154.0.8037.97';

function treeDigest(rows) {
  const payload = Buffer.concat(rows.flatMap(([mode, , sha, name]) =>
    [Buffer.from(mode.replace(/^0+/, '') + ' ' + name + '\0'), Buffer.from(sha, 'hex')]));
  return crypto.createHash('sha1').update('tree ' + payload.length + '\0').update(payload).digest('hex');
}

function projectTree(sha, list, exclude) {
  const seen = new Set();
  function walk(ref, prefix = '') {
    const rows = [];
    for (const [mode, kind, id, name] of list(ref)) {
      const key = prefix + name;
      if (exclude.has(key)) {
        assert.equal(kind, 'blob', 'Only intended proof files may be projected out');
        seen.add(key);
      } else {
        const dive = kind === 'tree' && [...exclude].some(p => p.startsWith(key + '/'));
        rows.push([mode, kind, dive ? walk(id, key + '/') : id, name]);
      }
    }
    assert(rows.length, 'Unexpected empty projected directory');
    return treeDigest(rows);
  }
  const tree = walk(sha);
  assert.deepEqual(seen, exclude, 'Both and only exact proof wrapper paths must exist');
  return tree;
}

function verifyCheckout() {
  const git = (...a) => cp.execFileSync('git', a, {cwd: ROOT, encoding: 'utf8'}).trimEnd();
  const head = git('rev-parse', 'HEAD');
  // Raw commit headers retain true parent IDs even in the depth-one checkout.
  const parentLines = git('cat-file', '-p', head).split('\n\n')[0].split('\n')
    .filter(line => line.startsWith('parent '));
  assert.equal(parentLines.length, 2, 'Expected an ordinary PR merge checkout');
  assert.equal(parentLines[0], 'parent ' + MAIN, 'Original reviewed Main must still be the PR merge first parent');
  assert.equal(git('status', '--porcelain', '--untracked-files=no'), '', 'Clean tracked checkout');
  assert.equal(projectTree(head, ref => {
    const raw = cp.execFileSync('git', ['ls-tree', '-z', ref], {cwd: ROOT, encoding: 'utf8'});
    return raw.split('\0').filter(Boolean).map(s => {
      const match = /^([0-7]+) (tree|blob|commit) ([a-f0-9]{40})\t([\s\S]+)$/.exec(s);
      assert(match, 'Unexpected Git tree entry'); return match.slice(1);
    });
  }, WRAPPER), TREE, 'Removing exactly the proof wrapper must reproduce the approved tree');
  return head;
}

function withinFind(root, basename) {
  const found = [];
  for (const name of fs.readdirSync(root, {recursive: true}))
    if (path.basename(name) === basename) found.push(path.join(root, name));
  assert.equal(found.length, 1, 'Missing/duplicated immutable witness ' + basename);
  assert(fs.lstatSync(found[0]).isFile(), 'Witness must be a real regular file');
  return found[0];
}

function frozenInput(input) {
  const folder = type => path.join(input, 'little-leaf-' + type + '-' + SHA + '-1');
  const web = folder('web');
  const native = fs.readFileSync(withinFind(folder('engine-5'), 'test_interactive_tutorial-result.json'));
  assert.equal(hash(native), NATIVE);
  const n = JSON.parse(native);
  assert.equal(n.checks, 405); assert.equal(n.player_save_used, false); assert.deepEqual(n.failures, []);
  assert.deepEqual(n.web_layout.viewport, [1360, 880]);
  const play = folder('browser-play');
  const b = JSON.parse(fs.readFileSync(withinFind(play, 'fresh-tutorial-browser.json')));
  const actual = fs.readFileSync(path.join(web, 'release-manifest.json'));
  assert.equal(hash(actual), REL, 'Frozen release-manifest bytes changed');
  const manifest = verifyExport(web, SHA, {});
  assert.equal(manifest.source_tree, TREE);
  assert.equal(Object.keys(manifest.files).length, 10);
  assert.equal(manifest.files['index.pck'].sha256, GAME_PCK);
  assert.equal(manifest.files['index.wasm'].sha256, WASM);
  assert(b.browser_verified && b.status === 'passed');
  assert.equal(b.binding.source_commit, SHA);
  assert.equal(b.binding.export_manifest_sha256, REL);
  assert.equal(b.binding.layout_sha256, NATIVE);
  assert.equal(b.binding.engine_report_sha256, manifest.test_report_sha256);
  assert.equal(b.browser.version, CHROME);
  const immutable = {source_commit: SHA, original_pr_head: HEAD, original_main: MAIN,
    source_tree: TREE, release_manifest_sha256: REL, native_layout_sha256: NATIVE,
    run: 49967185131, artifacts: [17075963711, 17077180815, 17075849383, 17076112974],
    files: manifest.files};
  return {immutable, web, stages: n.web_layout.stages, play,
    golden: fs.readFileSync(withinFind(play, 'overlap-cancel.png')),
    secondGolden: fs.readFileSync(withinFind(play, 'keyboard-after-done.png')),
    editGolden: fs.readFileSync(withinFind(play, 'return-to-cafe.png'))};
}

function durable(ack) {
  if (!ack?.ok || typeof ack.payload !== 'string') return null;
  const saved = JSON.parse(ack.payload);
  for (const v of [ack.revision, saved.coins, saved.total_wages_paid, saved.total_earned]) assert(Number.isSafeInteger(v));
  assert(Array.isArray(saved.items) && Array.isArray(saved.dining_sets) &&
    typeof saved.operating_open === 'boolean');
  return {revision: ack.revision, tutorial: saved.tutorial, open: saved.operating_open,
    layout_sha256: hash(canonical([saved.items, saved.dining_sets, saved.storage ?? null])),
    net: saved.coins + saved.total_wages_paid - saved.total_earned};
}

function unchanged(actual, original, floor) {
  assert(actual.revision > original.revision && actual.revision >= floor);
  assert.deepEqual(actual.tutorial, {...original.tutorial, status: 'skipped'});
  assert.equal(actual.layout_sha256, original.layout_sha256, 'Cancel persisted a different layout or Storage');
  assert.equal(actual.net, original.net, 'Cancel charged the canceled edit');
  assert.equal(actual.open, original.open, 'Cancel changed the business Open state');
  return actual;
}

function findSkip(tsv, region) {
  const [left, top, width, height] = region;
  const out = [];
  for (const row of tsv.trimEnd().split('\n').slice(1)) {
    const a = row.split('\t'), b = [a[6], a[7], a[8], a[9], a[10]].map(Number);
    if (a.length !== 12 || !b.every(Number.isFinite) || b[4] < 55 || a[11].toLowerCase() !== 'skip') continue;
    const x = b[0] + b[2] / 2, y = b[1] + b[3] / 2;
    if (x >= left && y >= top && x <= left + width && y <= top + height) out.push([x, y]);
  }
  assert.equal(out.length, 1, 'Expected one real Skip label in the source-bound guide');
  return out[0];
}

function ocr(bytes, format, limit) {
  const args = ['stdin', 'stdout', '-l', 'eng', '--psm', '11'];
  if (format === 'tsv') args.push('tsv');
  return cp.execFileSync('tesseract', args, {input: bytes, timeout: limit, encoding: 'utf8',
    env: {...process.env, OMP_THREAD_LIMIT: '1'}, stdio: ['pipe', 'pipe', 'pipe']});
}

function serverFor(web, files) {
  const mime = {'.html': 'text/html', '.js': 'text/javascript', '.wasm': 'application/wasm', '.png': 'image/png'};
  return http.createServer((req, res) => {
    const name = new URL(req.url, 'http://localhost').pathname.slice(1);
    if (name === 'empty') {res.setHeader('Content-Type', 'text/html'); return res.end('<title>Fresh origin</title>');}
    if (name === 'favicon.ico') {res.writeHead(204); return res.end();}
    if (!Object.hasOwn(files, name)) {res.writeHead(404); return res.end();}
    res.setHeader('Content-Type', mime[path.extname(name)] || 'application/octet-stream');
    res.setHeader('Content-Length', files[name].bytes);
    fs.createReadStream(path.join(web, name)).pipe(res);
  });
}

async function decode(page, png, clip = null, twice = false) {
  return page.evaluate(async ({data, clip, twice}) => {
    const bytes = Uint8Array.from(atob(data), c => c.charCodeAt(0));
    const frame = await createImageBitmap(new Blob([bytes], {type: 'image/png'}));
    const src = clip ?? {x: 0, y: 0, width: frame.width, height: frame.height};
    const scale = twice ? 2 : 1;
    const canvas = new OffscreenCanvas(src.width * scale, src.height * scale);
    const ctx = canvas.getContext('2d');
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(frame, src.x, src.y, src.width, src.height, 0, 0, canvas.width, canvas.height);
    frame.close();
    if (twice) return Array.from(new Uint8Array(await (await canvas.convertToBlob({type: 'image/png'})).arrayBuffer()));
    return Array.from(ctx.getImageData(0, 0, canvas.width, canvas.height).data);
  }, {data: Buffer.from(png).toString('base64'), clip, twice});
}

function diff(a, b) {
  assert(a.length > 0 && a.length === b.length && a.length % 4 === 0);
  let total = 0, pixels = 0;
  for (let i = 0; i < a.length; i += 4) {
    const d = [0, 1, 2].map(k => Math.abs(a[i + k] - b[i + k]));
    total += d[0] + d[1] + d[2];
    if (Math.max(...d) > 18) pixels++;
  }
  return {mae: total / (a.length * 3 / 4), pixels};
}

async function focus(input, out) {
  const reviewedCheckout = verifyCheckout();
  const data = frozenInput(input);
  fs.mkdirSync(out, {mode: 0o700});
  const result = {status: 'running', checkout: reviewedCheckout, actual_target_browser_case: false,
    ...data.immutable, player_save_used: false, errors: []};
  const start = Date.now(), end = start + 155000;
  const deadline = limit => Math.min(end, Date.now() + limit);
  const remain = (at = end) => {
    assert(at - Date.now() > 0, 'Focused browser timeout');
    return at - Date.now();
  };
  const server = serverFor(data.web, data.immutable.files);
  let browser, page;
  const snap = (label, clip) => page.screenshot({path: path.join(out, label + '.png'), clip,
    timeout: Math.min(5000, remain())});
  const stages = data.stages;
  const box = (stage) => {
    const [x, y, w, h] = stages[stage].guide;
    return {x: Math.floor(x), y: Math.floor(y), width: Math.ceil(w), height: Math.ceil(h)};
  };
  const read = async () => durable(await page.evaluate(() => JSON.parse(window.__littleLeafVault.bootJson)));
  const waitSaved = async (pred, label) => {
    const at = deadline(30000);
    let row;
    do {
      row = await read();
      if (row && pred(row)) return row;
      await page.waitForTimeout(Math.min(240, remain(at)));
    } while (Date.now() < at);
    throw Error('No acknowledged ' + label + ': ' + JSON.stringify(row));
  };
  const cue = async (stage, ms = 14000) => {
    const at = deadline(ms), file = path.join(out, 'cue-' + stage + '.png');
    do {
      await page.screenshot({path: file, clip: box(stage), timeout: Math.min(4000, remain(at))});
      if (recognizeCue(file, [stages[stage].text], 'tesseract', at).matched) return;
      await page.waitForTimeout(Math.min(180, remain(at)));
    } while (Date.now() < at);
    throw Error('Could not read the rendered stage: ' + stage);
  };
  const live = async (label, golden) => {
    await page.mouse.move(12, 12);
    const at = deadline(22000);
    do {
      const crop = await page.screenshot({clip: LIVE_HUD, timeout: Math.min(4000, remain(at))});
      const measure = diff(golden, await decode(page, crop)).mae;
      if (measure <= 12) {
        const area = await page.screenshot({clip: box('decorate'), timeout: Math.min(4000, remain(at))});
        const chars = normalizedText(ocr(Buffer.from(await decode(page, area, null, true)), '', Math.min(5000, remain(at))));
        assert(!chars.includes(normalizedText(stages.decorate.text)), 'Try Decorate remained visible');
        const png = await snap(label);
        return {live_toolbar_rgb_mae: measure, guide_ocr: chars, sha256: hash(png)};
      }
      await page.waitForTimeout(Math.min(250, remain(at)));
    } while (Date.now() < at);
    throw Error('No recognizable live café toolbar for ' + label);
  };
  try {
    const moduleName = process.env.PLAYWRIGHT_MODULE;
    assert(path.isAbsolute(moduleName || ''), 'An exact installed Playwright path is required');
    assert.equal(require(path.join(moduleName, 'package.json')).version, '1.63.0');
    await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
    const url = 'http://127.0.0.1:' + server.address().port + '/';
    browser = await require(moduleName).chromium.launch({channel: 'chrome', headless: false, chromiumSandbox: true});
    assert.equal(browser.version(), CHROME);
    const context = await browser.newContext({viewport: SIZE, deviceScaleFactor: 1});
    await context.route('**/*', route => route.request().url().startsWith(url) ? route.continue() : route.abort());
    page = await context.newPage();
    page.setDefaultTimeout(15000);
    observePageFailures(page, result.errors);
    await page.goto(url + 'empty', {waitUntil: 'domcontentloaded', timeout: Math.min(15000, remain())});
    assert(await page.evaluate(async () => localStorage.length === 0 && sessionStorage.length === 0 && (await indexedDB.databases()).length === 0));
    const golden = await decode(page, data.golden, LIVE_HUD);
    assert(diff(golden, await decode(page, data.secondGolden, LIVE_HUD)).mae < 1);
    assert(diff(golden, await decode(page, data.editGolden, LIVE_HUD)).mae > 36);
    const approvedPoint = findSkip(ocr(data.editGolden, 'tsv', Math.min(5000, remain())), stages.return.guide);
    await navigateFreshGame(page, url + 'index.html');
    await cue('open');
    await waitSaved(s => !s.open && s.tutorial?.step === 0, 'fresh closed café');
    for (const [a, b] of [['open', 'staff'], ['staff', 'staff_done'], ['staff_done', 'decorate']]) {
      await page.mouse.click(...stages[a].point);
      await cue(b);
      await waitSaved(s => s.tutorial?.step === stages[b].step, b);
    }
    const before = await read();
    assert.equal(before.tutorial.status, 'active');
    assert.equal(before.tutorial.step, 3);
    assert.equal(before.open, true);
    result.before = before;
    await snap('01-before-decorate');
    await page.mouse.click(...stages.decorate.point);
    await cue('return');
    const skipFrame = await snap('02-before-skip');
    const point = findSkip(ocr(skipFrame, 'tsv', Math.min(5000, remain())), stages.return.guide);
    assert(Math.hypot(...point.map((p, i) => p - approvedPoint[i])) <= 8, 'Skip target moved');
    await page.mouse.click(...point);
    await page.mouse.move(814, 52);
    await page.waitForTimeout(160);
    const preEdit = await snap('03-before-rotate', DRAFT);
    // Same frozen previously proven Play viewport/selection, not an injected scene edit.
    await page.mouse.click(615, 392);
    const sell = await page.screenshot({clip: {x: 714, y: 622, width: 82, height: 32}, timeout: Math.min(4000, remain())});
    const selected = ocr(Buffer.from(await decode(page, sell, null, true)), '', Math.min(5000, remain()));
    assert.equal(normalizedText(selected), normalizedText('Sell +70'), 'The actual starter dining set is not selected');
    await page.keyboard.press('r');
    await page.mouse.move(814, 52);
    await page.waitForTimeout(160);
    const postEdit = await snap('04-after-rotate', DRAFT);
    result.visible_draft_pixels = diff(await decode(page, preEdit), await decode(page, postEdit)).pixels;
    assert(result.visible_draft_pixels >= 64, 'No real rendered draft change');
    await page.mouse.click(814, 52);
    const dismissed = s => s.tutorial?.status === 'skipped' && s.revision > before.revision;
    const cancelled = unchanged(await waitSaved(dismissed, 'Skip after Cancel'), before, before.revision + 1);
    result.cancelled = cancelled;
    result.after_cancel_image = await live('05-after-cancel', golden);
    await page.reload({waitUntil: 'commit', timeout: Math.min(15000, remain())});
    await page.waitForFunction(() => document.readyState !== 'loading'
      && !document.getElementById('status') && window.__littleLeafVault?.bootJson,
    null, {timeout: Math.min(60000, remain())});
    assert.equal(new URL(page.url()).origin, new URL(url).origin, 'Reopened a different origin');
    result.reopened = unchanged(await waitSaved(s => dismissed(s) && s.revision >= cancelled.revision,
      'Skip after same-context reopen'), before, cancelled.revision);
    result.after_reopen_image = await live('06-after-reopen', golden);
    assert.deepEqual(result.errors, []);
    result.actual_target_browser_case = true;
    result.status = 'passed';
  } catch (error) {
    result.failure = String(error);
    if (page && !page.isClosed() && end - Date.now() > 1000) {
      try {await snap('failed-review');} catch (_) {}
    }
    throw error;
  } finally {
    result.seconds = (Date.now() - start) / 1000;
    if (browser) await browser.close();
    if (server.listening) {
      server.closeAllConnections();
      await new Promise(resolve => server.close(resolve));
    }
    fs.writeFileSync(path.join(out, 'receipt.json'), JSON.stringify(result, null, 2) + '\n');
  }
}

function selfTest() {
  const sample = {coins: 1200, total_earned: 0, total_wages_paid: 0, operating_open: true,
    tutorial: {step: 3, status: 'active'}, items: [], dining_sets: []};
  const test = (r, s) => durable({revision: r, payload: JSON.stringify(s), ok: true});
  const before = test(5, sample), skip = test(6, {...sample, tutorial: {step: 3, status: 'skipped'}});
  assert.equal(unchanged(skip, before, 6), skip);
  assert.throws(() => unchanged(before, before, 6));
  assert.throws(() => unchanged({...skip, layout_sha256: 'storage mutated'}, before, 6));
  assert.throws(() => unchanged({...skip, net: 1100}, before, 6));
  assert.throws(() => unchanged({...skip, tutorial: {step: 4, status: 'skipped'}}, before, 6));
  const row = [5, 1, 1, 1, 1, 1, 805, 140, 24, 11, 87, 'Skip'].join('\t');
  assert.deepEqual(findSkip('tsv\n' + row, [675, 113, 177, 64]), [817, 145.5]);
  assert.throws(() => findSkip('tsv\n' + row + '\n' + row, [675, 113, 177, 64]));
  assert.throws(() => findSkip('tsv\n' + row, [1, 2, 100, 100]));
  assert.deepEqual(diff([100, 75, 0, 255], [10, 75, 5, 255]), {mae: 95 / 3, pixels: 1});
  const sha = '1'.repeat(40), file = ['100644', 'blob', sha, 'keep'];
  const proof = ['100644', 'blob', sha, 'proof'];
  const rows = ref => ({head: [['040000', 'tree', 'nested', 'tests']], nested: [file, proof]})[ref];
  assert.equal(projectTree('head', rows, new Set(['tests/proof'])),
    treeDigest([['040000', 'tree', treeDigest([file]), 'tests']]));
  assert.throws(() => projectTree('head', rows, new Set(['tests/nonexistent'])));
  console.log('Focused verification helper: 11 offline checks passed. Browser not started.');
}

if (require.main === module) {
  try {
    if (process.argv[2] === '--self-test') selfTest();
    else if (process.argv[2] === '--verify-checkout') console.log('Frozen production tree confirmed at ' + verifyCheckout());
    else {
      assert.equal(process.argv.length, 4, 'Usage: focused_tutorial_651_browser.js ORIGINAL_ARTIFACT_ROOT NEW_EVIDENCE_ROOT');
      focus(path.resolve(process.argv[2]), path.resolve(process.argv[3])).catch(error => {
        console.error(error.stack); process.exitCode = 1;
      });
    }
  } catch (error) { console.error(error.stack); process.exitCode = 1; }
}
module.exports = {selfTest, projectTree, treeDigest, frozenInput, durable, unchanged, diff};
