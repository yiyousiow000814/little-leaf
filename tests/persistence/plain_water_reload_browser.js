'use strict';
/** Ordinary Chromium recovery supplement; the host owns the browser and server. */
const assert = require('node:assert/strict');
const fs = require('node:fs'), path = require('node:path'), crypto = require('node:crypto');
const {installEngineLaunchHook} = require('../tooling/engine_launch_hook');
const {watch: watchLoading} = require('../presentation/loading_visual_observer');
const sha = value => crypto.createHash('sha256').update(value).digest('hex');
const signedHash = '30a94941f29fe3b9b3707e812d195861fa43ea817cae800ee45c37abf0ed7f78';
const legacyHash = '7abfd5202779b101ede4479fd4e4c54c5cc54f8aebdf0a4d3adfb5c25db5dd1a';
const bank = 'assets/furniture/plain_water_t0.frames';

function fixtures() {
  const signed = fs.readFileSync(path.join(__dirname, '../fixtures/plain-water-table-custody-v15.json'));
  assert.equal(sha(signed), signedHash);
  assert(signed.subarray(16666, 16712).includes(Buffer.from('"1:1:6"')));
  const legacy = Buffer.concat([signed.subarray(0, 16666), signed.subarray(16712)]);
  assert.equal(sha(legacy), legacyHash);
  return [signed.toString('utf8'), legacy.toString('utf8')];
}
function custody(payload, signed) {
  const value = JSON.parse(payload), service = value.runtime.service;
  const customer = value.runtime.customers.find(row => row.id === 1);
  const row = service.records.find(entry => entry.guest_id === 1);
  assert(customer && row);
  assert.deepEqual([value.version, customer.table_id, row.token, row.drink_target_id, row.drink_station_id, row.drink_staff_index,
    row.drink_owner, row.plate_owner, row.plate_target_id, row.dishes_collected, row.drink_done, row.drink_ready],
    [15, 6, 1, 6, -1, -1, 'table', 'table', 6, false, true, true]);
  if (signed) assert.deepEqual(service.plain_water_glasses, ['1:1:6']);
  else assert(!Object.hasOwn(service, 'plain_water_glasses'));
  return [value.coins, value.served, value.total_earned];
}
function authority(page) {
  return page.evaluate(async () => {
    const db = await new Promise((ok, bad) => {
      const req = indexedDB.open(LittleLeafVault.DB_NAME);
      req.onupgradeneeded = () => req.transaction.abort();
      req.onsuccess = () => ok(req.result); req.onerror = () => bad(req.error);
    });
    try {
      const result = await new Promise((ok, bad) => {
        const tx = db.transaction('profiles', 'readonly');
        const store = tx.objectStore('profiles'), active = store.get('active'), identity = store.get('identity');
        tx.oncomplete = () => ok({record: active.result, identity: identity.result});
        tx.onabort = tx.onerror = () => bad(tx.error);
      });
      await LittleLeafAuthorityCodec.verifyRecord(result.record);
      if (result.record.previous) await LittleLeafAuthorityCodec.verifyRecord(result.record.previous);
      return result;
    } finally {db.close();}
  });
}
async function runWaterReload({browser, origin, vault, layout, output, manifest, sourceCommit}) {
  // This maintained test suite also runs at unchanged historical source elsewhere.
  const production = manifest.production_sha256 ?? {};
  const turns = [0, 1, 2, 3].map(turn => bank.replace('t0', 't' + turn));
  const present = turns.filter(name => Object.hasOwn(production, name));
  if (!present.length) {
    assert(!Object.hasOwn(production, 'scripts/rendering/asset_plain_water.gd'), 'Water provider exported without banks');
    return {status: 'not_applicable', reason: 'this exact export has no Water provider'};
  }
  assert.equal(present.length, 4, 'partial Water banks');
  assert.equal(manifest.source_commit, sourceCommit);
  const pair = fixtures(), report = [];
  for (const signed of [true, false]) {
    const label = signed ? 'signed' : 'legacy', payload = pair[signed ? 0 : 1];
    const oldEconomy = custody(payload, signed); assert.equal(oldEconomy[0], 1150);
    const ctx = await browser.newContext({viewport: layout.web_viewport, deviceScaleFactor: 1, serviceWorkers: 'block'});
    const outside = [], errors = [];
    try {
      await ctx.route('**/*', route => {
        if (new URL(route.request().url()).origin === origin) return route.continue();
        outside.push('non-loopback request'); return route.abort();
      });
      const observer = await ctx.newPage();
      await observer.goto(origin + '/fixture');
      await observer.addScriptTag({content: vault});
      const seeded = await observer.evaluate(async data => {
        const boot = await __littleLeafVault.boot();
        if (boot.source !== 'fresh' || boot.revision !== 0) throw Error('fresh isolated vault required');
        const result = await __littleLeafVault.commit(data, 0, boot.profileId, 'import');
        __littleLeafVault.close(); return result;
      }, payload);
      assert(seeded.ok && seeded.durable && seeded.revision === 1);
      const initial = await authority(observer);
      assert.equal(initial.record.payload, payload);
      let restoredLoading;
      const open = async (expected, captureRestored = false) => {
        const page = await ctx.newPage(); page.on('pageerror', () => errors.push('page error'));
        page.on('console', message => {if (message.text().includes('SCRIPT ERROR')) errors.push('game script error');});
        await page.addInitScript(installEngineLaunchHook, {
          args: ['--time-scale', '0', '--', '--skip-intro'], reportKey: '__waterReloadBrowser'
        });
        if (captureRestored) restoredLoading = watchLoading({page,origin,output,route:'restored-save'});
        await page.goto(origin + '/index.html');
        await page.waitForFunction(() => !document.getElementById('status') &&
          globalThis.LittleLeafSaveLog?.snapshot().some(e => e.layer === 'controller' && e.event === 'read_accepted') &&
          globalThis.__littleLeafLifecycleV1?.current, null, {timeout: 60000});
        const accepted = await page.evaluate(() => ({
          read: LittleLeafSaveLog.snapshot().find(e => e.event === 'read_accepted' && e.layer === 'controller'),
          boot: JSON.parse(__littleLeafVault.bootJson),
          engineLaunches: __waterReloadBrowser.launchCalls
        }));
        restoredLoading?.finish();
        assert.equal(accepted.engineLaunches, 1);
        assert.deepEqual([accepted.read.source, accepted.read.revision, accepted.boot.profileId, accepted.boot.payload],
          ['authority', expected.revision, expected.profileId, expected.payload]);
        assert.match(accepted.read.profile, /^[0-9a-f]{8}$/);
        await page.bringToFront();
        await page.waitForFunction(() => document.visibilityState === 'visible');
        await page.locator('#canvas').waitFor({state: 'visible'});
        const box = await page.locator('#canvas').boundingBox();
        assert.deepEqual([box.width, box.height], [layout.web_viewport.width, layout.web_viewport.height]);
        return {page, profile: accepted.read.profile};
      };
      const first = await open(initial.record);
      const before = await first.page.screenshot({path: path.join(output, 'water-' + label + '-before.png')});
      assert(before.length > 32000, 'unpainted game capture');
      const baseline = await authority(observer); assert.deepEqual(baseline, initial);
      // Match the existing production lifecycle test without relying on window focus.
      await first.page.evaluate(() => window.dispatchEvent(new Event('pagehide')));
      await first.page.waitForFunction(revision => LittleLeafSaveLog.snapshot().some(e =>
        e.layer === 'controller' && e.event === 'save_accepted' && e.revision === revision), seeded.revision + 1, {polling: 100, timeout: 30000});
      const events = await first.page.evaluate(() => LittleLeafSaveLog.snapshot());
      assert(!events.some(e => ['save_failure', 'save_queued', 'read_failure'].includes(e.event)));
      let sequence = 0;
      for (const [layer, event] of [['controller', 'save_requested'], ['controller', 'save_validated'], ['controller', 'save_submitted'],
        ['vault', 'save_confirmed'], ['controller', 'save_accepted']]) {
        const found = events.find(e => e.layer === layer && e.event === event && e.sequence > sequence && e.profile === first.profile);
        assert(found, layer + '/' + event); sequence = found.sequence;
      }
      const committed = await authority(observer);
      assert.deepEqual(committed.identity, baseline.identity);
      assert.equal(committed.record.revision, seeded.revision + 1);
      assert.deepEqual(committed.record.previous, {...baseline.record, previous: null});
      assert.deepEqual(custody(committed.record.payload, signed), oldEconomy);
      await first.page.close();
      assert.deepEqual(await authority(observer), committed);
      const cold = await open(committed.record, signed); assert.equal(cold.profile, first.profile);
      const after = await cold.page.screenshot({path: path.join(output, 'water-' + label + '-cold.png')});
      assert(after.length > 32000, 'unpainted cold game capture');
      assert.deepEqual(outside, []); assert.deepEqual(errors, []);
      report.push({label, before: sha(before), cold: sha(after), ...(restoredLoading?{restored_loading:restoredLoading.report}:{}), source_revision: seeded.revision,
        cold_revision: committed.record.revision, payload_sha256: sha(committed.record.payload)});
    } finally {await ctx.close();}
  }
  return {status: 'authority_and_cold_reload_passed', exact_browser: browser.version(),
    visual_scope: 'four actual native-resolution screenshots retained; optical cup recognition requires independent same-scene review', arms: report};
}
module.exports = {runWaterReload, fixtures, custody};
