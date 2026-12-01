#!/usr/bin/env node
// Run only against the owner's loopback release instance; write no raw page content.
const fs = require('fs');
const path = require('path');
const root = path.resolve(__dirname, '../..');
const { chromium } = require(path.join(root, 'plugins/tugcetopuz-bloomatlasworld-panel/node_modules/playwright'));
const port = process.env.BLOOMATLAS_GRAFANA_PORT || '3500';
const base = `http://127.0.0.1:${port}`;
const report = process.argv[2];
const results = {};

async function main() {
  let browser;
  try {
    browser = await chromium.launch({ headless: true });
    const page = await browser.newPage();
    page.setDefaultTimeout(12000);
    const check = async (name, action) => {
      try { await action(); results[name] = 'PASS'; }
      catch (error) { results[name] = `FAIL: ${String(error.message).split('\n')[0].slice(0, 140)}`; }
    };
    await check('World render', async () => {
      await page.goto(`${base}/d/bloomatlas-world-preview`, { waitUntil: 'domcontentloaded' });
      await page.getByRole('heading', { name: 'World Explorer' }).waitFor();
      await page.getByRole('heading', { name: 'Observation map' }).waitFor();
      await page.getByRole('heading', { name: 'Observation Trail' }).waitFor();
      await page.getByText('SPECIMEN STAGE', { exact: true }).waitFor();
    });
    await check('Replay Play Pause Resume Reset', async () => {
      const replay = page.getByRole('region', { name: 'Observation replay' });
      await replay.getByRole('button', { name: 'Play' }).click();
      await page.waitForFunction(() => Number(document.querySelector('progress[aria-label="Replay progress"]')?.value) >= 1, null, { timeout: 12000 });
      await replay.getByRole('button', { name: 'Pause' }).click();
      const progress = Number(await replay.getByRole('progressbar').getAttribute('value'));
      await replay.getByRole('button', { name: 'Resume' }).click();
      await page.waitForFunction(x => Number(document.querySelector('progress[aria-label="Replay progress"]')?.value) > x, progress, { timeout: 12000 });
      await replay.getByRole('button', { name: 'Reset' }).click();
      if (await replay.getByRole('progressbar').getAttribute('value') !== '0') throw Error('Reset progress nonzero');
    });
    await check('Filter and Replay cleanup', async () => {
      const filter = page.getByRole('combobox', { name: 'Continent' });
      const choices = await filter.locator('option').evaluateAll(xs => xs.map(x => x.value));
      if (choices.length < 2) throw Error('No continent filter choices');
      await page.getByRole('region', { name: 'Observation replay' }).getByRole('button', { name: 'Play' }).click();
      await filter.selectOption(choices.find(x => x !== '__all__'));
      await page.waitForFunction(() => document.querySelector('section[aria-label="Observation replay"] button')?.disabled === false);
      await page.getByRole('button', { name: 'Reset filters' }).click();
    });
    await check('Map zoom and selection', async () => {
      await page.getByRole('button', { name: 'Zoom in' }).click();
      await page.getByRole('button', { name: 'Pan east' }).click();
      await page.getByRole('button', { name: 'Reset map' }).click();
      const marker = page.locator('svg[aria-label="World observation map"] [role="button"]').first();
      await marker.click();
      await page.getByText('SPECIMEN STAGE', { exact: true }).waitFor();
    });
    await check('Insights and Compare', async () => {
      await page.getByRole('button', { name: 'Insights' }).click();
      await page.getByRole('region', { name: 'Matching observation analytics' }).waitFor();
      await page.getByRole('button', { name: 'Compare' }).click();
      await page.getByRole('region', { name: 'Observation comparison' }).waitFor();
      await page.getByRole('button', { name: 'Explore', exact: true }).click();
    });
    await check('World to Story and back', async () => {
      await page.locator('a[data-ba-story-link]').first().click();
      await page.waitForURL(/bloomatlas-story-preview/, { timeout: 12000 });
      await page.getByText(/Bloom Oracle/i).first().waitFor();
      await page.getByRole('link', { name: /Back to World Explorer/i }).first().click();
      await page.waitForURL(/bloomatlas-world-preview/, { timeout: 12000 });
    });
  } finally {
    if (browser) await browser.close();
    if (report) fs.writeFileSync(report, JSON.stringify(results, null, 2) + '\n', { mode: 0o600 });
  }
  if (Object.values(results).some(x => x !== 'PASS')) process.exitCode = 1;
}
main().catch(e => {
  results['browser startup'] = 'NOT TESTED: ' + String(e.message).split('\n')[0].slice(0, 140);
  if (report) fs.writeFileSync(report, JSON.stringify(results, null, 2) + '\n', { mode: 0o600 });
  process.exitCode = 2;
});
