const fs = require('node:fs');
const { chromium } = require(process.env.PLAYWRIGHT_MODULE);

async function main({ target, entry }) {
    const firebase = 'https://little-leaf-41e5d.firebaseapp.com';
    const itch = 'https://siowyiyou.itch.io';
    const wrapper = 'https://html-classic.itch.zone';
    const allowed = new Set([firebase, itch, wrapper, 'https://www.gstatic.com']);
    const browser = await chromium.launch();
    try {
        const context = await browser.newContext({ serviceWorkers: 'block' });
        // All saves in this test stay in the empty browser profile. Never contact the live save APIs.
        await context.route('**/*', async route => {
            const request = route.request();
            if (request.method() !== 'GET' || !allowed.has(new URL(request.url()).origin)) {
                await route.abort();
                return;
            }
            await route.continue();
        });
        if (target === 'web-firebase') {
            const page = await context.newPage();
            await page.goto(firebase + '/', { waitUntil: 'domcontentloaded' });
            await page.getByRole('button', { name: 'Sign in with Google' }).waitFor({ timeout: 60000 });
            return { signed_out_startup: 'passed', authenticated_save_reopen: 'unverified' };
        }
        if (target !== 'web-itch' || new URL(entry).origin !== wrapper) {
            throw new Error('Expected the qualified public itch embed');
        }
        async function localGame() {
            const page = await context.newPage();
            await page.goto(itch + '/little-leaf', { waitUntil: 'domcontentloaded' });
            const launch = page.getByText('Run game', { exact: true });
            if (await launch.isVisible()) await launch.click();
            const iframe = await page.waitForEvent('framenavigated', {
                predicate: frame => frame.url() === entry,
                timeout: 60000,
            }).catch(error => {
                const frame = page.frames().find(frame => frame.url() === entry);
                if (!frame) throw error;
                return frame;
            });
            await iframe.locator('#itch-local').click({ timeout: 30000 });
            await iframe.waitForFunction(() => !document.getElementById('status'), null, { timeout: 90000 });
            return { page, iframe };
        }
        const first = await localGame();
        const save = await first.iframe.waitForFunction(() =>
            globalThis.LittleLeafSaveLog?.snapshot().find(event =>
                event.event === 'save_accepted' && event.layer === 'controller' && event.revision > 0),
        null, { timeout: 90000 });
        const { revision } = await save.jsonValue();
        await first.page.close();
        const second = await localGame();
        await second.iframe.waitForFunction(expected =>
            globalThis.LittleLeafSaveLog?.snapshot().some(event =>
                event.event === 'read_accepted' && event.layer === 'controller' && event.revision >= expected),
        revision, { timeout: 90000 });
        return { startup: 'passed', synthetic_local_save: 'passed', cold_reopen: 'passed' };
    } finally {
        await browser.close();
    }
}

main(JSON.parse(fs.readFileSync(0, 'utf8')))
    .then(result => process.stdout.write(JSON.stringify(result)))
    .catch(error => { process.stderr.write(error.name + '\n'); process.exitCode = 1; });
