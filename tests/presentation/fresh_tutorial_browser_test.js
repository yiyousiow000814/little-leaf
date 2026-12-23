'use strict';
const {sourcePath}=require('../tooling/source_paths.js');
// Fast, browser-free contract checks. Actual rendered gameplay is a separate CI gate.
const assert = require('node:assert/strict');
const {captureViewport, paymentObserver, ORDER_MS, PAYMENT_MS, validateLayout, validateBinding, summarize, validateProgress, validateNaturalPayment, recognizeCue, completionButtonRegion, cuePixelScale, flowBudget, keyboardBudget, matchesCue, navigateFreshGame, observePageFailures, observeStartup, captureStartupState} = require('./fresh_tutorial_browser');
const {hash, canonical} = require('../rendering/wall_compatibility_helpers');
const stages = Object.fromEntries(Object.entries({open: 0, staff: 1, staff_done: 2, decorate: 3, return: 4, order: 5, payment: 6, complete: 7})
  .map(([name, step]) => [name, {step, text: name, point: [100, 150], guide: [50, 100, 200, 64]}]));
stages.return.cancel = [150, 150];
const receipt = {checks: 10, failures: [], player_save_used: false,
  web_layout: {viewport: [1360, 880], initial_coins: 1200, meal_payment: 200, stages}};
const layout = validateLayout(receipt);
for (const mutate of [
  r => r.failures.push('failed engine test'),
  r => r.player_save_used = true,
  r => r.web_layout.viewport[0] = 390,
  r => r.web_layout.stages.open.point[0] = -1,
  r => r.web_layout.stages.staff.guide[2] = 1400,
  r => r.web_layout.stages.complete.step = 6,
  r => delete r.web_layout.stages.return,
  r => delete r.web_layout.stages.return.cancel,
  r => r.web_layout.stages.return.cancel = r.web_layout.stages.return.point,
  r => r.web_layout.stages.return.cancel = [1360, 52],
]) {
  const bad = structuredClone(receipt); mutate(bad);
  assert.throws(() => validateLayout(bad));
}
const payload = {coins: 1200, served: 0, total_earned: 0, total_wages_paid: 0, operating_open: false,
  tutorial: {format: 1, status: 'active', step: 0, baseline_served: 0}, first_guest_pending: true,
  items: [{id: 1, kind: 'table'}], runtime: {customers: [], service: {records: []}}};
const ack = {ok: true, revision: 1, payload: JSON.stringify(payload), inbox: {paid: []}};
const initial = summarize(ack);
assert.equal(initial.items_sha256, hash(canonical(payload.items)));
assert.equal(summarize({ok: true, payload: null}), null);
assert.equal(summarize({ok: false}), null);
validateProgress(initial, layout);
const ordered = {...initial, open: true, tutorial: {...initial.tutorial, step: 6},
  guests: [{id: 1, seated: true, phase: 'cooking'}], orders: [1]};
validateProgress(ordered, layout, initial);
const paid = {...ordered, served: 1, earned: 200, coins: 1350, wages: 50, tutorial: {...ordered.tutorial, step: 7}};
validateProgress(paid, layout, initial);
validateProgress({...paid, tutorial: {...paid.tutorial, status: 'completed'}}, layout, initial);
for (const mutate of [
  s => s.coins += 1000,
  s => s.earned += 200,
  s => s.served = 0,
  s => s.tutorial.baseline_served = 1,
  s => s.tutorial.status = 'skipped',
  s => s.items_sha256 = 'changed layout',
  s => s.paid_campaigns.push({coins: 1000}),
]) {
  const bad = structuredClone(paid); mutate(bad);
  assert.throws(() => validateProgress(bad, layout, initial));
}
validateProgress({...initial, tutorial: {...initial.tutorial, step: 7}}, layout, initial);
const explained = {...initial, tutorial: {...initial.tutorial, status: 'completed', step: 7}};
validateProgress(explained, layout, initial); // Done is independent of any order/payment.
const actualOrder = {...ordered, tutorial: explained.tutorial};
validateNaturalPayment({...paid, tutorial: explained.tutorial}, actualOrder, layout, initial);
assert.throws(() => validateNaturalPayment(explained, actualOrder, layout, initial), /genuine payment/);
assert.throws(() => validateNaturalPayment({...paid, tutorial: explained.tutorial}, {...actualOrder, orders: []}, layout, initial), /actual seated order/);
assert.throws(() => validateNaturalPayment({...paid, tutorial: explained.tutorial}, {...actualOrder, guests: []}, layout, initial), /actual seated order/);
assert.throws(() => validateNaturalPayment({...paid, tutorial: explained.tutorial}, {...actualOrder, guests: [{id: 2, seated: true}]}, layout, initial), /actual seated order/);
assert.throws(() => validateProgress({...initial, tutorial: {...initial.tutorial, status: 'completed'}}, layout, initial));
const orderAck = structuredClone(ack), orderPayload = structuredClone(payload);
orderPayload.runtime.customers = [{id: 1, phase: 'cooking', seated: true, elapsed: 12.5, duration: 45}];
orderPayload.runtime.service.records = [{guest_id: 1, order_done: true}, {guest_id: 2, order_done: false}];
orderAck.payload = JSON.stringify(orderPayload);
assert.deepEqual(summarize(orderAck).orders, [1]);
assert.deepEqual(summarize(orderAck).guests, [{id: 1, phase: 'cooking', seated: true, elapsed: 12.5, duration: 45}]);
// Exercise the exact production binding function against disposable fake
// export/report receipts. Only git's readonly answers are stubbed; source files
// are genuinely hashed and are never changed by this test.
const fs = require('node:fs'), os = require('node:os'), path = require('node:path'), cp = require('node:child_process');
const root = path.resolve(__dirname, '../..'), temp = fs.mkdtempSync(path.join(os.tmpdir(), 'fresh-tutorial-binding-'));
const exec = cp.execFileSync;
// Exercise the same phase/step budget and exact OCR used by the browser with a
// deterministic clock. Synthetic recognition proves timing, not real gameplay.
const realNow = Date.now;
try {
  const started = 100000;
  let now = started;
  Date.now = () => now;
  const budget = flowBudget(started);
  const end = started + ORDER_MS + PAYMENT_MS;
  const natural = flowBudget(started, () => now, end, ORDER_MS + PAYMENT_MS);
  assert.equal(natural.deadline(999999), started + 420000);
  const sample = elapsed => ({served: 0, guests: [{id: 12, seated: true, phase: 'cooking', elapsed}], orders: [12]});
  let clock = 0;
  const observe = paymentObserver(sample(0), () => clock);
  clock = 140000;
  assert(!observe(sample(30)));
  clock = 210000;
  assert(observe({...sample(30), served: 1}));
  const stalled = paymentObserver(sample(30), () => clock);
  clock += 149999;
  assert(!stalled({...sample(30), revision: 42}));
  clock++;
  assert.throws(() => stalled(sample(30)), /No guest progress/);
  assert.throws(() => stalled({...sample(30), served: 1}), /No guest progress/);
  assert.throws(() => flowBudget(started, () => end, end, ORDER_MS + PAYMENT_MS).remaining(), /deadline exceeded/);
  assert.equal(budget.deadline(25000), started + 25000, 'Opening cue retains its own limit');
  assert.equal(budget.deadline(30000), started + 30000, 'Saved-state waits retain their own limit');
  now = started + 80759;
  assert.equal(budget.deadline(45000), now + 45000, 'Arrival/order allowance is unchanged');
  assert.equal(budget.deadline(20000), now + 20000, 'Meal cue allowance is unchanged');
  const paymentDeadline = budget.deadline(150000);
  assert.equal(paymentDeadline, started + 220000, 'Payment cannot borrow completion time');
  now = started + 211731; // Exact late-but-valid payment time in failed CI #157.
  assert.equal(budget.remaining(paymentDeadline), 8269);
  const completionDeadline = budget.startCompletion();
  assert.equal(completionDeadline, now + 25000 + 25000 + 30000);
  let calls = 0;
  cp.execFileSync = () => {calls++; return 'First order complete!';};
  assert(recognizeCue('completion-title.png', ['First order complete!'], 'tesseract', budget.deadline(25000)).matched);
  now += 12000; // Title/evidence work has crossed the old 220-second ceiling.
  const doneDeadline = budget.deadline(25000);
  assert.equal(doneDeadline, now + 25000, 'Done receives its bounded OCR window after late payment');
  cp.execFileSync = () => {calls++; return 'Done\n';};
  const done = recognizeCue('completion-action-2x.png', ['Done'], 'tesseract', doneDeadline, true);
  assert(done.matched && done.attempts.length > 0, 'Late valid payment must permit actual exact Done OCR attempts');
  assert.equal(calls, 2);
  budget.remaining(); // The real click is allowed only inside completion time.
  now += 5000;
  const saveDeadline = budget.deadline(30000);
  now += 20000;
  assert(budget.remaining(saveDeadline) > 0, 'A normal completed autosave fits after the final click');
  assert.throws(() => budget.startCompletion(), /cannot be restarted/);
  now = completionDeadline;
  assert.throws(() => budget.remaining(), /completion.*deadline exceeded/);

  for (const overdue of [220000, 220001, 299999]) {
    now = started + overdue;
    const expiredService = flowBudget(started);
    assert.throws(() => expiredService.remaining(paymentDeadline), /service.*deadline exceeded/);
    assert.throws(() => expiredService.startCompletion(), /service.*deadline exceeded/,
      'An expired payment observation cannot unlock completion grace');
  }
  now = started + 100000;
  const stepLimited = flowBudget(started), stepDeadline = stepLimited.deadline(30000);
  now = stepDeadline;
  assert.throws(() => stepLimited.remaining(stepDeadline), /service.*deadline exceeded/,
    'A matching save observed after its local wait expired must also fail');

  for (const phrase of ['First order complete!', 'Done']) {
    now = started + 219999;
    const missing = flowBudget(started), end = missing.startCompletion();
    assert.equal(end, started + 299999, 'Even the latest valid payment stays below the fixed 300s cap');
    const cueDeadline = missing.deadline(25000);
    cp.execFileSync = () => {now += 5000; return 'Unrelated scene text';};
    while (now < cueDeadline) {
      assert(!recognizeCue('missing-completion.png', [phrase], 'tesseract', cueDeadline, phrase === 'Done').matched,
        'Missing completion content cannot pass within the extra allowance');
    }
    assert.throws(() => missing.remaining(cueDeadline), /completion.*deadline exceeded/);
    now = started + 300000;
    assert.throws(() => missing.remaining(), /completion.*deadline exceeded/);
    assert.throws(() => missing.startCompletion(), /cannot be restarted/);
    calls = 0;
    cp.execFileSync = () => {calls++; return phrase;};
    assert(!recognizeCue('too-late.png', [phrase], 'tesseract', missing.deadline(25000), phrase === 'Done').matched);
    assert.equal(calls, 0, 'Missing completion cannot cause OCR to run beyond the overall cap');
  }
} finally {Date.now = realNow; cp.execFileSync = exec;}
let dirty = false;
try {
  const commit = 'a'.repeat(40);
  cp.execFileSync = (command, args) => {
    assert.equal(command, 'git');
    return args[0] === 'rev-parse' ? commit : dirty ? ' M tests/presentation/fresh_tutorial_browser.js' : '';
  };
  const sourceNames = ['tests/presentation/test_interactive_tutorial.gd', 'tests/run_integration_candidate.py', 'tests/presentation/fresh_tutorial_browser.js', 'tests/presentation/loading_visual_observer.js', 'tests/rendering/wall_compatibility_helpers.js', 'project.godot'];
  const engineName = name => path.relative(root, sourcePath(root, name)).split(path.sep).join('/');
  const engine = {source_commit: commit, status: 'passed', source_sha256: Object.fromEntries(sourceNames.map(name => [engineName(name), hash(fs.readFileSync(sourcePath(root,name)))])),
    records: [{test: 'test_interactive_tutorial', exit_code: 0, failures: [], result_sha256: hash(JSON.stringify(receipt))}]};
  const production = {'project.godot': engine.source_sha256[engineName('project.godot')]};
  const manifest = {source_commit: commit, toolchain_verification: 'checksum-pinned-official-archives', packed_smoke: 'passed', production_sha256: production};
  const layoutFile = path.join(temp, 'layout.json'), engineFile = path.join(temp, 'engine.json');
  const write = (mutateEngine = () => {}, html = '<title>Ordinary Web</title>') => {
    fs.writeFileSync(layoutFile, JSON.stringify(receipt));
    const current = structuredClone(engine); mutateEngine(current);
    fs.writeFileSync(engineFile, JSON.stringify(current));
    fs.writeFileSync(path.join(temp, 'index.html'), html);
    fs.writeFileSync(path.join(temp, 'release-manifest.json'), JSON.stringify({...manifest,
      test_report_sha256: hash(fs.readFileSync(engineFile)), files: {'index.html': {bytes: Buffer.byteLength(html), sha256: hash(html)}}}));
  };
  const verify = () => validateBinding(temp, layoutFile, engineFile);
  write(); assert.equal(verify().source_commit, commit);
  fs.appendFileSync(layoutFile, ' '); assert.throws(verify, /Coordinate receipt/);
  write(); fs.appendFileSync(engineFile, ' '); assert.throws(verify, /Exact full engine report/);
  write(e => {e.source_commit = 'b'.repeat(40);}); assert.throws(verify);
  write(e => {e.records[0].result_sha256 = 'c'.repeat(64);}); assert.throws(verify, /Coordinate receipt/);
  write(e => {e.records.push(structuredClone(e.records[0]));}); assert.throws(verify);
  write(e => {e.records[0].failures.push('fixture failed');}); assert.throws(verify);
  write(e => {e.source_sha256['tests/presentation/fresh_tutorial_browser.js'] = 'd'.repeat(64);}); assert.throws(verify, /Exact tested harness/);
  write(e => {e.source_sha256['tests/presentation/loading_visual_observer.js'] = 'd'.repeat(64);}); assert.throws(verify, /Exact tested harness/);
  write(e => {e.source_sha256[engineName('project.godot')] = 'e'.repeat(64);}); assert.throws(verify, /Production source passed/);
  write(() => {}, '<script>LittleLeafPlatform</script>'); assert.throws(verify, /Ordinary Web export/);
  write(); fs.appendFileSync(path.join(temp, 'index.html'), '!'); assert.throws(verify, /size/);
  write(); dirty = true; assert.throws(verify, /Clean tracked source/);
} finally {
  cp.execFileSync = exec;
  fs.rmSync(temp, {recursive: true, force: true});
}
// The fallback must inspect the same image and retain the same exact phrases.
try {
  const calls = [];
  cp.execFileSync = (command, args) => {
    calls.push(args);
    assert.equal(command, 'tesseract');
    assert.equal(args[0], 'same-captured-frame.png');
    assert.equal(args[args.indexOf('--psm') + 1], '11');
    return args.includes('thresholding_method=2') ? 'Tap to open\nSkip & open\n' : 'Unrelated scene text';
  };
  const result = recognizeCue('same-captured-frame.png', ['Tap to open', 'Skip'], 'tesseract', Date.now() + 10000);
  assert(result.matched);
  assert.deepEqual(result.attempts.map(a => a.mode), ['sparse', 'sparse-sauvola']);
  assert.equal(calls.length, 2);
  const absent = recognizeCue('same-captured-frame.png', ['First order complete'], 'tesseract', Date.now() + 10000);
  assert(!absent.matched, 'Fallback must not loosen the requested visible text');
  calls.length = 0;
  assert(!recognizeCue('same-captured-frame.png', ['Tap'], 'tesseract', Date.now() + 500).matched);
  assert.equal(calls.length, 0, 'Do not start OCR with a subsecond remaining budget');
  for (const wrong of ['Dor', 'Dene', 'Undone', 'Done later', 'First order complete!']) {
    cp.execFileSync = () => wrong;
    assert(!recognizeCue('same-captured-frame.png', ['Done'], 'tesseract', Date.now() + 10000, true).matched,
      'Exact button label rejects ' + wrong);
  }
  for (const wrong of ['Mealontheway', 'Meal on the wax', 'Meal on the wayward', 'Premeal on the way', 'Meal on way', 'Meals on the way']) {
    cp.execFileSync = () => wrong;
    assert(!recognizeCue('same-captured-frame.png', ['Meal on the way'], 'tesseract', Date.now() + 10000).matched,
      'Exact spaced cue rejects ' + wrong);
  }
  for (const correct of ['Meal on the way', 'Meal\non the way', '5/6\nMeal on the way.\nSkip']) {
    cp.execFileSync = () => correct;
    assert(recognizeCue('same-captured-frame.png', ['Meal on the way'], 'tesseract', Date.now() + 10000).matched);
  }
  for (const phrase of ['Your team cooks and serves meals.', 'Guests pay at checkout.', 'Next']) {
    cp.execFileSync = () => phrase;
    assert(recognizeCue('same-captured-frame.png', [phrase], 'tesseract', Date.now() + 10000, phrase === 'Next').matched);
  }
  cp.execFileSync = () => 'Done\n';
  assert(recognizeCue('same-captured-frame.png', ['Done'], 'tesseract', Date.now() + 10000, true).matched);
  cp.execFileSync = () => {throw Object.assign(new Error('Synthetic OCR timeout'), {code: 'ETIMEDOUT'});};
  assert.throws(() => recognizeCue('same-captured-frame.png', ['Tap'], 'tesseract', Date.now() + 10000),
    error => error.ocr_evidence.attempts[0].mode === 'sparse' && /timeout/.test(error.ocr_evidence.attempts[0].error));
} finally {cp.execFileSync = exec;}
assert.equal(cuePixelScale(null), 2, 'Every moving full-frame cue receives exact 2x pixels');
assert.equal(cuePixelScale(undefined), 2);
assert.equal(cuePixelScale([10, 10, 100, 64]), 1, 'Existing native-bound card evidence remains unchanged');
assert.equal(cuePixelScale([10, 10, 44, 44], 2), 2, 'Done uses the same nearest-neighbor scaling');
assert.throws(() => cuePixelScale(null, 3), /exact 2x/);
const browserSource = fs.readFileSync(path.join(__dirname, 'fresh_tutorial_browser.js'), 'utf8');
const cueCapture = browserSource.slice(browserSource.indexOf('const visible = async'), browserSource.indexOf('const compactTip = async'));
assert.equal(cueCapture.match(/captureViewport\(/g)?.length, 1);
assert(cueCapture.includes('evidence.attempts === 1 && options.cardFrame'));
for (const card of ['service', 'checkout', 'done']) assert(browserSource.includes('exactLabel: true, cardFrame: ' + card + 'Card'));
assert(cueCapture.includes('await cuePixels(frame, clip, pixelScale)'));
assert(cueCapture.includes("fs.writeFileSync(path.join(output, name + '.png'), frame)"), 'Retain the exact scanned frame');
assert(browserSource.includes('const pixelScale = cuePixelScale(region, options.pixelScale ?? 1)'));
assert(browserSource.includes('if (pixelScale === 2)'));
assert(browserSource.includes('context.imageSmoothingEnabled = false'));
assert(browserSource.includes('new OffscreenCanvas(bitmap.width * 2, bitmap.height * 2)'));
assert(browserSource.indexOf("await click('complete')") < browserSource.indexOf("await waitState('natural-payment'"),
  'Tutorial Done is tested before the independent natural payment wait');
assert(!browserSource.includes('observeMovingCues'), 'No moving guest cue can delay Next');
for (const name of ['service-next-button', 'checkout-next-button']) {
  assert(browserSource.includes("await visible('" + name + "', ['Next'], completionButtonRegion"),
    'Each Next button has its own exact-label 2x OCR gate');
}
for (const guard of [
  'Browser profile and origin contain no existing saves or seeded fixtures',
  'Independent natural-service gate requires a new genuine payment',
  'Completed tutorial leaves the cafe open for ordinary play',
  "await click('order')", "await click('payment')", "await click('complete')",
  "await waitState('natural-payment'", 'validateNaturalPayment(paid, order, layout, initial)',
  'Exact tested harness source ', 'Exact exported production source ',
]) assert(browserSource.includes(guard), 'Preserve short tutorial, genuine service and source binding: ' + guard);

// New regression PNGs contain only RGB pixels and dimensions, without metadata.
// Keep the raw capture and verify that the distinct OCR input duplicates every
// pixel exactly, matching the detached browser canvas with smoothing disabled.
function retainedRgb(file) {
  const bytes = fs.readFileSync(file), data = [];
  assert(bytes.subarray(0, 8).equals(Buffer.from([137, 80, 78, 71, 13, 10, 26, 10])));
  let offset = 8, width, height;
  while (offset < bytes.length) {
    const length = bytes.readUInt32BE(offset), kind = bytes.toString('ascii', offset + 4, offset + 8);
    assert(offset + length + 12 <= bytes.length);
    const body = bytes.subarray(offset + 8, offset + 8 + length);
    assert(['IHDR', 'IDAT', 'IEND'].includes(kind), 'No retained-image metadata');
    if (kind === 'IHDR') {
      width = body.readUInt32BE(0); height = body.readUInt32BE(4);
      assert.deepEqual([...body.subarray(8)], [8, 2, 0, 0, 0]);
    } else if (kind === 'IDAT') data.push(body);
    offset += length + 12;
  }
  const stride = width * 3, scanlines = require('node:zlib').inflateSync(Buffer.concat(data));
  assert.equal(scanlines.length, (stride + 1) * height);
  const pixels = Buffer.alloc(stride * height);
  for (let y = 0; y < height; y++) {
    assert.equal(scanlines[y * (stride + 1)], 0);
    scanlines.copy(pixels, y * stride, y * (stride + 1) + 1, (y + 1) * (stride + 1));
  }
  return {width, height, pixels};
}
const retainedFolder = path.join(__dirname, '../fixtures/tutorial-ocr');
for (const name of ['opening-card-compact', 'staff-card', 'staff-done-card', 'decorate-card', 'return-card', 'completion-title']) {
  retainedRgb(path.join(retainedFolder, name + '.png'));
}
for (const name of ['arrival-frame', 'meal-frame', 'arrival-frame-alternate', 'meal-frame-alternate', 'completion-action']) {
  const raw = retainedRgb(path.join(retainedFolder, name + '.png'));
  const scaled = retainedRgb(path.join(retainedFolder, name + '-2x.png'));
  assert.deepEqual([scaled.width, scaled.height], [raw.width * 2, raw.height * 2]);
  assert.deepEqual([raw.width, raw.height], name === 'completion-action' ? [45, 45] : [1360, 880]);
  for (let y = 0; y < raw.height; y++) {
    const repeated = Buffer.alloc(raw.width * 6);
    for (let x = 0; x < raw.width; x++) {
      const pixel = raw.pixels.subarray((y * raw.width + x) * 3, (y * raw.width + x + 1) * 3);
      pixel.copy(repeated, x * 6); pixel.copy(repeated, x * 6 + 3);
    }
    for (const row of [2 * y, 2 * y + 1]) {
      assert(scaled.pixels.subarray(row * scaled.width * 3, (row + 1) * scaled.width * 3).equals(repeated),
        name + ' OCR input contains only exact 2x repeated source pixels');
    }
  }
}
const completeTarget = {point: [765.5, 145.1084], guide: [558.5, 113.1084, 243, 64]};
completionButtonRegion(completeTarget).forEach((value, index) =>
  assert(Math.abs(value - [743.5, 123.1084, 44, 44][index]) < 1e-8));
assert.throws(() => completionButtonRegion({...completeTarget, point: [550, 145]}), /fully within/);
assert.throws(() => completionButtonRegion({...completeTarget, point: [765.5, 113]}), /fully within/);
if (process.argv.includes('--ocr-fixtures')) {
  const folder = path.join(__dirname, '../fixtures/tutorial-ocr');
  const fixtures = JSON.parse(fs.readFileSync(path.join(folder, 'provenance.json'), 'utf8'));
  // Retain the existing provenance-bound fixtures; append the new generic pixel cases.
  fixtures.images.push(
    {file: 'opening-card-compact.png', phrases: ['Tap to open', 'Skip']},
    {file: 'staff-card.png', phrases: ['Meet your team']},
    {file: 'staff-done-card.png', phrases: ['Ready? Tap Done']},
    {file: 'decorate-card.png', phrases: ['Try Decorate']},
    {file: 'return-card.png', phrases: ['Back to café']},
    {file: 'arrival-frame-2x.png', raw_fixture: 'arrival-frame.png', phrases: ['Your waiter takes the order']},
    {file: 'meal-frame-2x.png', raw_fixture: 'meal-frame.png', phrases: ['Meal on the way']},
    {file: 'arrival-frame-alternate-2x.png', raw_fixture: 'arrival-frame-alternate.png', phrases: ['Your waiter takes the order']},
    {file: 'meal-frame-alternate-2x.png', raw_fixture: 'meal-frame-alternate.png', phrases: ['Meal on the way']},
    {file: 'completion-title.png', phrases: ['First order complete!']},
    {file: 'completion-action-2x.png', raw_fixture: 'completion-action.png', phrases: ['Done'], exact_label: true},
    {file: 'arrival-frame-2x.png', phrases: ['Meal on the way'], expected_match: false},
    {file: 'meal-frame-2x.png', phrases: ['Your waiter takes the order'], expected_match: false},
    {file: 'staff-card.png', phrases: ['Try Decorate'], expected_match: false},
    {file: 'decorate-card.png', phrases: ['Back to café'], expected_match: false},
    {file: 'return-card.png', phrases: ['First order complete!'], expected_match: false},
    {file: 'completion-title.png', phrases: ['Done'], exact_label: true, expected_match: false},
    {file: 'completion-action-2x.png', phrases: ['Skip'], exact_label: true, expected_match: false},
  );
  const tesseract = process.env.TESSERACT_BIN || 'tesseract';
  const results = fixtures.images.map(fixture => {
    const file = path.join(folder, fixture.file);
    const before = hash(fs.readFileSync(file));
    const rawFile = fixture.raw_fixture && path.join(folder, fixture.raw_fixture);
    const rawBefore = rawFile && hash(fs.readFileSync(rawFile));
    if (fixture.sha256) assert.equal(before, fixture.sha256, 'Captured OCR fixture bytes are unchanged');
    if (fixture.raw_sha256) assert.equal(rawBefore, fixture.raw_sha256,
      'Enlarged OCR input retains its unmodified raw screenshot');
    const result = recognizeCue(file, fixture.phrases, tesseract, Date.now() + 15000, fixture.exact_label === true);
    assert.equal(hash(fs.readFileSync(file)), before, 'OCR never mutates its input');
    if (rawFile) assert.equal(hash(fs.readFileSync(rawFile)), rawBefore, 'Raw regression frame remains untouched');
    assert.equal(result.matched, fixture.expected_match !== false,
      fixture.file + ' must preserve the positive/negative visible label expectation: ' + JSON.stringify(result));
    return {file: fixture.file, ...result};
  });
  console.log(JSON.stringify({ocr_fixture_checks: 'passed', images_unmodified: true, browser_runtime_exercised: false,
    tesseract: cp.execFileSync(tesseract, ['--version'], {encoding: 'utf8'}).split('\n')[0], results}, null, 2));
}
async function checkStartupNavigation() {
  const header = Buffer.alloc(24);
  header.writeUInt32BE(1360, 16);
  header.writeUInt32BE(880, 20);
  const session = {send: async (method, params) => {
    assert.equal(method, 'Page.captureScreenshot');
    assert.deepEqual(params, {format: 'png', fromSurface: true, captureBeyondViewport: false});
    return {data: header.toString('base64')};
  }};
  assert.deepEqual(await captureViewport(session, 1000), header);
  header.writeUInt32BE(390, 16);
  await assert.rejects(captureViewport(session, 1000), /full desktop viewport/);
  await assert.rejects(captureViewport({send: () => new Promise(() => {})}, 5), {code: 'ETIMEDOUT'});
  const calls = [], url = 'http://127.0.0.1:1234/index.html';
  const page = {
    goto: async (target, options) => {calls.push(['navigate', target, options]); return {ok: () => true};},
    waitForFunction: async (ready, argument, options) => {
      calls.push(['ready', argument, options]);
      const saved = {document: global.document, window: global.window};
      try {
        global.document = {readyState: 'interactive', getElementById: () => ({})};
        global.window = {__littleLeafVault: {bootJson: 'fresh'}};
        assert(!ready(), 'Visible loading shell cannot pass actual readiness');
        global.document = {readyState: 'interactive', getElementById: () => null};
        global.window = {};
        assert(!ready(), 'Missing production vault cannot pass actual readiness');
        global.window = {__littleLeafVault: {bootJson: ''}};
        assert(!ready(), 'Uninitialized production vault cannot pass actual readiness');
        global.window.__littleLeafVault.bootJson = 'fresh';
        assert(ready(), 'Parsed document and original native/vault readiness condition pass');
        global.document.readyState = 'loading';
        assert(!ready(), 'HTTP commit alone cannot pass before the document is parsed');
      } finally {
        for (const [name, value] of Object.entries(saved)) {
          if (value === undefined) delete global[name]; else global[name] = value;
        }
      }
    }
  };
  await navigateFreshGame(page, url);
  assert.deepEqual(calls, [
    ['navigate', url, {waitUntil: 'commit', timeout: 15000}],
    ['ready', null, {timeout: 60000}]
  ], 'HTTP navigation and actual startup keep their original separate caps');
  // The ordinary shell synchronously checks WebGL inside its final inline
  // script, before DOMContentLoaded and before the first WASM/PCK request.
  // Model that ordering, not a network delay: engine work owns the startup cap.
  const shell = fs.readFileSync(sourcePath(root, 'web/little_leaf_shell.html'), 'utf8');
  const featureCheck = shell.indexOf('Engine.getMissingFeatures');
  assert(featureCheck >= 0 && featureCheck < shell.indexOf('window.__littleLeafVault.boot()'));
  const delayedStartup = async (transportMs, engineMs) => {
    let committed = false, checked = false;
    await navigateFreshGame({
      goto: async (_url, options) => {
        const elapsed = transportMs + (options.waitUntil === 'commit' ? 0 : engineMs);
        assert(elapsed < options.timeout, 'HTTP navigation deadline');
        committed = true; return {ok: () => true};
      },
      waitForFunction: async (_ready, _argument, options) => {
        assert(committed, 'Engine readiness follows the successful HTTP response');
        assert(engineMs < options.timeout, 'Engine startup deadline');
        checked = true;
      },
    }, url);
    assert(checked, 'A slow parser-blocking capability probe cannot skip actual readiness');
  };
  await delayedStartup(13, 16000);
  await assert.rejects(delayedStartup(15001, 1), /HTTP navigation deadline/);
  await assert.rejects(delayedStartup(13, 60001), /Engine startup deadline/);
  let readinessCalls = 0;
  for (const response of [null, {ok: () => false}]) {
    await assert.rejects(navigateFreshGame({goto: async () => response,
      waitForFunction: async () => {readinessCalls++;}}, url), /entry.*successfully/);
  }
  assert.equal(readinessCalls, 0, 'Failed entry response never enters startup checks');
  await assert.rejects(navigateFreshGame({...page, goto: async () => {throw Error('navigation deadline');}}, url), /navigation deadline/);
  await assert.rejects(navigateFreshGame({...page, waitForFunction: async () => {throw Error('startup deadline');}}, url), /startup deadline/);
  const observed = new (require('node:events').EventEmitter)(), errors = [];
  observePageFailures(observed, errors);
  observed.emit('pageerror', Error('unhandled rejection'));
  observed.emit('crash');
  observed.emit('requestfailed', {url: () => url + '?private=omitted', failure: () => ({errorText: 'net::ERR_FAILED'})});
  observed.emit('response', {url: () => url + '?private=omitted', status: () => 404});
  observed.emit('console', {text: () => 'SCRIPT ERROR: fixture'});
  assert.equal(errors.length, 5, 'Unhandled, crash, transport, HTTP and engine errors remain fatal evidence');
  assert(errors.some(error => error.includes('net::ERR_FAILED')));
  assert(errors.some(error => error.includes('HTTP 404')));
  assert(errors.every(error => !error.includes('private=')), 'Request diagnostics omit query data');
  observed.emit('requestfailed', {url: () => 'https://unexpected.invalid/asset', failure: () => ({errorText: 'net::ERR_ABORTED'})});
  assert.equal(errors.length, 6, 'The ordinary loopback-only page has no permitted optional external fetch');
  observed.emit('response', {url: () => url, status: () => 200});
  observed.emit('console', {text: () => 'ordinary startup output'});
  assert.equal(errors.length, 6, 'Successful requests and ordinary output are not errors');

  let now = 1000;
  const evidence = {}, stop = observeStartup(observed, url, evidence, () => now);
  const request = {url: () => url + '?private=omitted', resourceType: () => 'document'};
  observed.emit('request', request);
  now += 5; observed.emit('response', {request: () => request, status: () => 200});
  now += 10; observed.emit('requestfinished', request);
  now += 5; observed.emit('domcontentloaded');
  const external = {url: () => 'https://private.invalid/secret?token=omitted', resourceType: () => 'script'};
  observed.emit('request', external);
  now += 4; observed.emit('requestfailed', {...external, failure: () => ({errorText: 'blocked'})});
  // Request identity, rather than URL, associates each transfer with its result.
  observed.emit('requestfailed', Object.assign(external, {failure: () => ({errorText: 'blocked'})}));
  assert.deepEqual(evidence.requests, [
    {path: '/index.html', type: 'document', request_ms: 0, status: 200, response_ms: 5, finished_ms: 15},
    {path: '<external>', type: 'script', request_ms: 20, failed_ms: 24},
  ]);
  assert.equal(evidence.dom_content_loaded_ms, 20);
  now += 1; observed.emit('load'); assert.equal(evidence.load_ms, 25);
  for (let i = 0; i < 30; i++) observed.emit('request', request);
  assert.equal(evidence.requests.length, 24, 'Diagnostic memory is bounded');
  assert.equal(evidence.omitted_requests, 8);
  const errorListeners = observed.listenerCount('requestfailed');
  stop(); assert.equal(evidence.observation_stopped_ms, 25);
  assert.equal(observed.listenerCount('request'), 0);
  assert.equal(observed.listenerCount('requestfailed'), errorListeners - 1, 'Fatal failure observer remains installed');
  now++; observed.emit('domcontentloaded'); assert.equal(evidence.dom_content_loaded_ms, 20, 'Startup observer releases all listeners');
  assert(!JSON.stringify(evidence).includes('private') && !JSON.stringify(evidence).includes('secret'));

  const saved = {document: global.document, window: global.window, performance: global.performance};
  try {
    global.document = {readyState: 'loading', getElementById: () => ({dataset: {mode: 'progress'}})};
    global.window = {Engine() {}, __littleLeafVault: {bootJson: 'private save contents'}};
    global.performance = {getEntriesByType: kind => {assert.equal(kind, 'navigation');
      return [{responseStart: 3, responseEnd: 7, domInteractive: 0, domContentLoadedEventStart: 0,
        domContentLoadedEventEnd: 0, loadEventStart: 0, loadEventEnd: 0, name: url + '?private=omitted'}];}};
    const state = await captureStartupState({evaluate: async read => read()});
    assert.deepEqual(state, {ready_state: 'loading', status_present: true, status_mode: 'progress',
      engine_available: true, vault_booted: true, navigation_ms: {responseStart: 3, responseEnd: 7,
        domInteractive: 0, domContentLoadedEventStart: 0, domContentLoadedEventEnd: 0, loadEventStart: 0, loadEventEnd: 0}});
    assert(!JSON.stringify(state).includes('private'), 'State evidence includes no URL, profile, save payload or headers');
    assert.deepEqual(await captureStartupState({evaluate: async () => {throw Error('private renderer error');}}),
      {unavailable: 'renderer observation failed'}, 'Diagnostic failure cannot replace the original gate failure');
  } finally {
    for (const [name, value] of Object.entries(saved)) global[name] = value;
  }
  const savedTimers = {setTimeout: global.setTimeout, clearTimeout: global.clearTimeout};
  let cleared = false;
  try {
    global.setTimeout = (callback, limit) => {assert.equal(limit, 1000); queueMicrotask(callback); return 'diagnostic timer';};
    global.clearTimeout = timer => {assert.equal(timer, 'diagnostic timer'); cleared = true;};
    assert.deepEqual(await captureStartupState({evaluate: () => new Promise(() => {})}),
      {unavailable: 'renderer observation deadline'}, 'Stalled renderer cannot stall failure evidence indefinitely');
    assert(cleared);
  } finally {Object.assign(global, savedTimers);}
}
async function checkKeyboardDeadlines() {
  let clock = 0;
  const make = () => {clock = 0; return keyboardBudget(0, () => clock);};
  const state = step => ({open: step > 0, revision: step + 1, tutorial: {step}});
  const names = ['open', 'staff', 'staff_done'];
  const record = (b, n, elapsed, mutate) => b.observe(names[n], state(n), n, async isAck => {
    clock += elapsed;
    const candidate = state(n + 1);
    if (mutate) mutate(candidate);
    assert.equal(isAck(candidate), !mutate);
    return candidate;
  });
  let b = make();
  clock = 40000; await record(b, 0, 10000);
  clock += 20000; await record(b, 1, 10000);
  clock += 9000; assert.equal(clock, 89000);
  await record(b, 2, 17000); // Would fall outside former route-wide 100s.
  assert.equal(clock, 106000); assert.equal(b.remaining(), 31000);
  assert.deepEqual(b.timings.map(x => [x.enter_ms, x.ack_ms, x.status]), [
    [40000, 50000, 'passed'], [70000, 80000, 'passed'], [89000, 106000, 'passed']]);
  await assert.rejects(record(b, 2, 0), /repeated/);
  b = make(); await assert.rejects(record(b, 1, 0), /repeated/);
  for (const bad of [s => s.revision = 1, s => s.open = false, s => s.tutorial.step = 0, s => s.tutorial.step = 2]) {
    b = make(); await assert.rejects(record(b, 0, 1, bad), /durable/);
    assert.throws(() => b.remaining()); // No retries after a failed real input.
  }
  b = make(); await assert.rejects(record(b, 0, 30000), /deadline/);
  b = make(); await assert.rejects(record(b, 0, 30001), /deadline/);
  b = make(); await record(b, 0, 1); clock = 100001;
  await assert.rejects(b.guard(() => {throw Error('work after UI deadline');}), /UI deadline/);
  b = make(); clock = 99990;
  assert.equal(b.deadline(25000), 100000); // OCR local cap is nested, not added.
  for (let i = 0; i < 3; ++i) await record(b, i, 29999);
  assert.equal(clock, 189987);
  assert.equal(b.remaining(), 10); // Only actual ack time credited, not a reusable 90s pool.
  clock = 190000;
  assert.throws(() => b.remaining(), /UI deadline/);
  // Never-resolving renderer promises: both phases must time out without needing
  // a new poll or returning a state. Fake timer fires at its requested deadline.
  const old = {setTimeout: global.setTimeout, clearTimeout: global.clearTimeout};
  try {
    let limit, clears;
    global.setTimeout = (fire, ms) => {assert.equal(ms, limit); queueMicrotask(() => {clock += ms; fire();}); return 'timer';};
    global.clearTimeout = id => {assert.equal(id, 'timer'); clears++;};
    for (const phase of ['UI', 'acknowledgement']) {
      b = make(); clears = 0; clock = 95000; limit = phase === 'UI' ? 5000 : 30000;
      const hang = () => new Promise(() => {});
      await assert.rejects(phase === 'UI' ? b.guard(hang, 25000) : b.observe('open', state(0), 0, hang), /deadline/);
      assert.equal(clears, 1); assert(b.signal.aborted); assert.throws(() => b.remaining());
    }
  } finally {Object.assign(global, old);}
  console.log('Keyboard per-action durable state, stuck UI/ack and 190s upper bound passed');
}

// Browser-free capture contract; never write a screenshot into the artifact.
async function checkLoadingObserver() {
  const {watch,observe,match,validFrame}=require('./loading_visual_observer');
  const {EventEmitter}=require('node:events');
  const doc=global.document, win=global.window, top=global.top, loc=global.location;
  let title='Loading game files…',detail='1.0 MB of 2.0 MB',status={dataset:{mode:'progress'}},leaf=null;
  try {
    global.window=global.top={};global.location={hostname:'127.0.0.1',pathname:'/index.html',search:'',hash:''};
    global.document={getElementById:id=>({status,'status-label':{textContent:title},'status-detail':{textContent:detail},'status-progress':{hasAttribute:()=>true,value:123,max:140}}[id]),querySelector:()=>leaf};
    const before=observe();assert.deepEqual(before,{stage:'transfer',title,detail,progress:[123,140]});
    assert(match(before,observe()));
    for (const size of ['999 B', '1.0 KB', '1.3 GB']) {detail=size+' received';assert.equal(observe().stage,'transfer');}
    title='Game files received';detail='896.2 MB of 896.2 MB';assert.equal(observe().stage,'transfer');
    detail='1.0 MiB received';assert.equal(observe(),null);
    title='Preparing café artwork…';detail='1 of 2 groups ready';assert.equal(observe().stage,'artwork');assert(!match(before,observe()));
    status.dataset.mode='notice';assert.equal(observe(),null);status.dataset.mode='progress';
    detail='1 of 2 groups ready · Fallback artwork in use.';assert.equal(observe().stage,'artwork');
    detail='private profile';assert.equal(observe(),null);detail='Next: prepare artwork.';assert.equal(observe(),null);
    title='account@example.test';detail='';assert.equal(observe(),null);
    global.location.search='?x';assert.equal(observe(),null);global.location.search='';
    status=null;const w={tagName:'DIV',childElementCount:0,textContent:'Welcome to',style:{display:'',opacity:''}};
    let ghost=null;
    leaf={style:{display:'',transform:'translate3d(1px,2px,0)',opacity:'1'},parentElement:{style:{visibility:'visible'},children:[w],querySelector:()=>ghost}};
    assert.equal(observe(),null);w.style.opacity='1';assert.deepEqual(observe(),{stage:'welcome'});
    w.style.opacity='.5';assert.deepEqual(observe(),{stage:'fade'});ghost={};assert.equal(observe(),null);ghost=null;
    w.style.display='none';assert.deepEqual(observe(),{stage:'flight'});
    assert(!validFrame(Buffer.alloc(64)));
    const directory=fs.mkdtempSync(path.join(os.tmpdir(),'ll-observer-'));
    try {
      let count=0,detach=0,snap=0,resolve;
      const page=new EventEmitter(),origin='http://127.0.0.1:19200', frame={url:()=>origin+'/index.html'};
      page.mainFrame=()=>frame;page.isClosed=()=>false;page.context=()=>({newCDPSession:async()=>({send:async()=>{count++;return {data:Buffer.from('invalid').toString('base64')};},detach:async()=>{detach++;}})});page.evaluate=async()=>{snap++;return before;};
      const seen=watch({page,origin,output:directory,route:'fresh'});page.emit('framenavigated',{url:()=>origin+'/index.html'});assert(!count,'skip subframes');
      page.emit('framenavigated',frame);await new Promise(r=>setImmediate(r));seen.finish();assert.equal(count,1);assert.equal(snap,2);assert.equal(detach,1);assert.deepEqual(fs.readdirSync(directory),[]);assert.equal(seen.report.not_captured.length,8);
      const hold=watch({page,origin,output:directory,route:'restored-save'});page.evaluate=()=>new Promise(r=>{resolve=r});page.emit('framenavigated',frame);await new Promise(r=>setImmediate(r));hold.finish();resolve(before);await new Promise(r=>setImmediate(r));assert.equal(count,1,'no capture after teardown');assert.equal(hold.report.not_captured.length,5);
      // Use an existing PNG only to test byte preservation, never as Loading evidence.
      const png=fs.readFileSync(path.join(__dirname,'../fixtures/tutorial-ocr/arrival-frame.png'));assert(validFrame(png));
      page.context=()=>({newCDPSession:async()=>({send:async()=>({data:png.toString('base64')}),detach:async()=>{}})});
      for (const stable of [false,true]) {
        let reads=0;page.evaluate=async()=>reads++===0 || stable?before:{stage:'scene'};
        const capture=watch({page,origin,output:directory,route:'fresh'});page.emit('framenavigated',frame);
        await new Promise(r=>setImmediate(r));capture.finish();
        assert.equal(Boolean(capture.report.frames.transfer),stable);
        if (stable) {
          assert.deepEqual(fs.readFileSync(path.join(directory,'loading-fresh-transfer.png')),png);
          assert.equal(capture.report.frames.transfer.sha256,hash(png));
        } else assert.deepEqual(fs.readdirSync(directory),[]);
      }
      assert(match(before,{...before,detail:'1.1 MB of 2.0 MB',progress:[124,140]}));
      assert(!match(before,{stage:'files',title:'Loading game files…'}));
      assert.throws(()=>watch({page,origin,output:directory,route:'private/path'}));
    } finally {fs.rmSync(directory,{recursive:true,force:true});}
  } finally {global.document=doc;global.window=win;global.top=top;global.location=loc;}
}

checkStartupNavigation().then(checkKeyboardDeadlines).then(checkLoadingObserver).then(() => {
  console.log('Fresh tutorial browser contract, source-binding and startup checks passed (browser runtime not exercised)');
}).catch(error => {console.error(error); process.exitCode = 1;});

// Private bounded telemetry only. No browser, network, player data or production hook in this fixture.
{
  const {installStartupTimeline,observeStartup}=require('./fresh_tutorial_browser'), vm=require('node:vm'), {EventEmitter}=require('node:events');
  const origin='http://127.0.0.1:44111';const key='__llOrdinaryPlayTimelineV1';let n=0;const expect=(a,b)=>{assert.deepEqual(a,b);n++;};
  function make({pathname='/index.html',hash='',search='',child=false,rows=[],configured=true,forbid=false,long=[]}={}) {
    let now=1;const hooks=[],subs={}, nodes={status:{isConnected:true},'status-label':{textContent:'Opening your café…'},'status-detail':{textContent:''},canvas:{}};
    const root={style:{visibility:'hidden'},isConnected:true},ctx={location:{hostname:'127.0.0.1',origin,pathname,hash,search},
      performance:{now:()=>now,getEntriesByName(name){if(forbid)throw Error();return rows.filter(r=>r.name===name);}},
      PerformanceObserver:class {static supportedEntryTypes=['longtask'];observe(){}disconnect(){}takeRecords(){return long.splice(0)}},
      MutationObserver:class {constructor(f){this.f=f;hooks.push(this)}observe(target){if(!(this.targets??=[]).includes(target))this.targets.push(target)}disconnect(){this.targets=[]}},
      document:{body:{},getElementById:k=>nodes[k],querySelector:()=>({parentElement:root}),addEventListener:(k,f)=>subs[k]=f,removeEventListener:(k,f)=>{if(subs[k]===f)delete subs[k]}}};
    ctx.window=ctx;ctx.top=child?{}:ctx;if(configured)ctx.GODOT_CONFIG={fileSizes:{'index.pck':858525416,'index.wasm':37700666}};
    vm.runInNewContext('('+installStartupTimeline.toString()+')('+JSON.stringify(origin)+')',ctx);
    return {read:()=>ctx[key]?JSON.parse(JSON.stringify(ctx[key]())):null,ctx,subs,root,nodes,now:x=>now=x,
      mutate:t=>hooks.filter(x=>x.targets?.includes(t)).forEach(x=>x.f())};
  }
  const row={name:origin+'/index.pck',startTime:2,responseStart:3,responseEnd:5,transferSize:80,encodedBodySize:65,decodedBodySize:120,responseStatus:200,workerStart:0,redirectStart:0,redirectEnd:0};
  const f=make({rows:[row]});f.now(6);f.nodes['status-label'].textContent='Preparing café artwork…';f.nodes['status-detail'].textContent='1 of 2 groups ready';f.mutate(f.nodes['status-label']);
  f.now(8);f.nodes.status.isConnected=false;f.mutate(f.ctx.document.body);f.now(9);f.root.style.visibility='visible';f.mutate(f.root);
  f.now(10);f.root.isConnected=false;f.mutate(f.ctx.document.body);
  f.now(11);f.subs.pointerdown({isTrusted:false,target:f.nodes.canvas});f.subs.pointerdown({isTrusted:true,target:{}});expect(f.read().cutoff_basis,'observation_only');
  f.now(12);f.subs.pointerdown({isTrusted:true,target:f.nodes.canvas});f.now(14);const d=f.read();
  expect(d.cutoff_ms,12);expect(d.ms_after_unique_pck_response_end,{artwork_label:1,art_counts_label:1,loading_overlay_removed:3,intro_visible_style:4,intro_root_removed:5,first_trusted_canvas_pointerdown:7});
  expect(d.resources['index.pck'].entries[0].classification,'reported_network');expect(d.configured_file_bytes['index.pck'],858525416);expect(d.resources['index.pck'].entries[0].transfer_size,80);
  const slow=make({rows:[row],long:[{startTime:1,duration:50,name:'do not expose'}, {startTime:54,duration:50},{startTime:110,duration:220}]});slow.now(64);
  slow.subs.pointerdown({target:slow.nodes.canvas,isTrusted:true});slow.now(125);
  const block=slow.read().long_tasks_after_pck;expect(block.reported_count,2);expect(block.observed_overlap_ms,56);
  expect(block.largest,[[1,50,46],[54,50,10]]);expect(JSON.stringify(block).includes('do not expose'),false);
  const phases=make();phases.nodes['status-label'].textContent='Game files received';phases.now(7);phases.mutate(phases.nodes['status-label']);
  phases.nodes['status-progress']={dataset:{stage:'scene'}};phases.nodes['status-detail'].textContent='Fallback artwork in use · Waiting for the first scene to draw.';phases.now(9);phases.mutate(phases.nodes['status-detail']);
  expect(phases.read().milestones.engine_files_reported_received,7);expect(phases.read().milestones.art_terminal_label,9);expect(phases.read().milestones.art_fallback_label,9);
  const classify=x=>{const f=make({rows:[{...row,...x}]});f.now(15);return f.read().resources['index.pck'].entries[0];};
  expect(classify({transferSize:0}).classification,'local_cache_shaped');expect(classify({transferSize:300}).classification,'revalidation_shaped');
  expect(classify({responseStatus:304}).classification,'revalidation_shaped');expect(classify({workerStart:1}).classification,'service_worker');
  expect(classify({responseStatus:404}).classification,'response_error');expect(classify({redirectStart:1}).classification,'unknown');
  expect(classify({transferSize:0,encodedBodySize:0,decodedBodySize:0}).classification,'unknown');expect(classify({transferSize:undefined}).transfer_size,null);
  expect(classify({responseEnd:0}).response_end_ms,null);expect(classify({responseEnd:24}).transfer_size,null);
  const multi=make({rows:[...Array(18).fill(row),{...row,name:origin+'/index.pck?private=yes'},{...row,name:'https://outside.invalid/index.pck'}]});multi.now(12);
  const m=multi.read();expect(m.resources['index.pck'].entries.length,16);expect(m.resources['index.pck'].omitted,2);expect(m.ms_after_unique_pck_response_end,{});
  expect(m.resources['index.wasm'].entries,[]);expect(JSON.stringify(m).includes('private'),false);
  const absent=make({forbid:true,configured:false}).read();expect(absent.resources['index.pck'],{observable:false,entries:[]});expect(absent.configured_file_bytes,{});
  for(const opt of [{child:true},{hash:'#x'},{search:'?x=1'},{pathname:'/other'}])expect(make(opt).read(),null);
  const emitter=new EventEmitter(), evidence={};let clock=0;const stop=observeStartup(emitter,origin,evidence,()=>clock);
  const req={url:()=>origin+'/index.pck',resourceType:()=> 'fetch'};emitter.emit('request',req);clock=1;emitter.emit('response',{request:()=>req,status:()=>200});clock=5;emitter.emit('requestfinished',req);
  emitter.emit('console',{text:()=> 'NATIVE_READY children=3 ui=2 unapproved text'});expect(evidence.main_ready_console_ms,undefined);
  clock=12;emitter.emit('console',{text:()=> 'NATIVE_READY children=3 ui=2'});clock=13;emitter.emit('console',{text:()=> 'NATIVE_READY children=8 ui=9'});stop();
  expect(evidence.main_ready_after_pck_requestfinished_ms,7);expect(evidence.main_ready_console_ms,12);expect(JSON.stringify(evidence).includes('children='),false);
  console.log('Ordinary startup report diagnostic: '+n+' offline checks passed');
}
