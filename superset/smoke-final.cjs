// End-to-end test for the isolated, bundled-release installation.
const { chromium } = require('playwright');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');

async function main() {
  const raw = fs.readFileSync(path.join(__dirname, '../data/release/manifest.json'));
  const manifest = JSON.parse(raw);
  const digest = crypto.createHash('sha256').update(raw).digest('hex');
  const state = path.join(process.env.XDG_DATA_HOME || path.join(os.homedir(), '.local/share'),
    'bloomatlas', 'superset-final', digest);
  const password = fs.readFileSync(path.join(state, 'compose.env'), 'utf8')
    .split(/\r?\n/).find(line => line.startsWith('BLOOMATLAS_SUPERSET_PASSWORD='))
    ?.split('=', 2)[1];
  assert.ok(password, 'Generated credentials missing');
  const output = fs.readFileSync(process.argv[2], 'utf8');
  const chartUrl = output.match(/^Open (http:\/\/127\.0\.0\.1:\d+\/explore\/\?slice_id=\d+)\s*$/m)?.[1];
  assert.ok(chartUrl, 'Saved chart URL missing');
  const browser = await chromium.launch({ headless: true });
  try {
    const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
    const login = new URL('/login/', chartUrl).href;
    await page.goto(login);
    await page.locator('input[name=username]').fill('admin');
    await page.locator('input[name=password]').fill(password);
    await page.locator('input[type=submit], button[type=submit]').first().click();
    await page.waitForURL(url => !url.pathname.startsWith('/login/'), { timeout: 30000 });
    await page.goto(chartUrl);
    const region = page.getByRole('region', { name: 'Seasonal Observation Atlas' });
    try {
      await region.waitFor({ timeout: 30000 });
    } catch {
      const run = page.getByRole('button', { name: /^(run|update chart|run query)$/i }).first();
      if (await run.isVisible()) await run.click();
    }
    await region.waitFor({ timeout: 90000 });
    const total = manifest.counts.observations;
    await region.getByText(new RegExp('^' + total.toLocaleString('en-US') + ' recorded observations')).waitFor({ timeout: 60000 });
    await region.getByText(/Developed by Tuğçe Topuz/).waitFor();
    assert.ok(await region.locator('table').isVisible(), 'Chart matrix missing');
    console.log('Browser acceptance: custom chart, ' + total + ' observations and developer attribution rendered.');
  } finally {
    await browser.close();
  }
}
main().catch(error => { console.error(error.message); process.exitCode = 1; });
