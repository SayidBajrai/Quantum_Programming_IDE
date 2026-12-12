/**
 * Capture README screenshots at 1440×900 (dark theme).
 * Requires the app on http://127.0.0.1:5010 and Playwright under test case/node_modules.
 *
 *   cd "test case"
 *   node ../resources/_capture_readme_shots.mjs
 */
import { chromium } from '../test case/node_modules/playwright/index.mjs';
import path from 'path';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const base = 'http://127.0.0.1:5010';
const viewport = { width: 1440, height: 900 };

async function setDark(page) {
  await page.evaluate(() => localStorage.setItem('theme', 'dark'));
  await page.reload({ waitUntil: 'networkidle' });
  await page.waitForTimeout(900);
}

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage({ viewport });

await page.goto(`${base}/home`, { waitUntil: 'networkidle' });
await setDark(page);
await page.screenshot({ path: path.join(__dirname, 'home.png') });
console.log('wrote home.png');

await page.goto(`${base}/compiler?example=bell.qasm&lang=openqasm3`, { waitUntil: 'networkidle' });
await setDark(page);
await page.waitForSelector('.monaco-editor', { timeout: 25000 });
await page.waitForTimeout(1500);
await page.locator('button.right-tab[data-tab="circuit"]').click().catch(() => {});
await page.waitForTimeout(1000);
await page.screenshot({ path: path.join(__dirname, 'compiler.png') });
console.log('wrote compiler.png');

await page.locator('button.right-tab[data-tab="output"]').click();
await page.waitForTimeout(300);
const responsePromise = page.waitForResponse(
  (res) => res.url().includes('/compile') && res.request().method() === 'POST',
  { timeout: 90000 }
);
await page.locator('#ideRunBtnTop').click();
await responsePromise;
await page.waitForFunction(() => {
  const body = document.getElementById('countsTableBody');
  const display = document.getElementById('resultsDisplay');
  return display && !display.classList.contains('hidden') && body?.querySelectorAll('tr').length >= 1;
}, { timeout: 30000 });
await page.waitForTimeout(700);
await page.screenshot({ path: path.join(__dirname, 'results.png') });
console.log('wrote results.png');

await page.goto(`${base}/circuit`, { waitUntil: 'networkidle' });
await setDark(page);
await page.locator('[data-ide-panel="gates"]').first().click().catch(() => {});
await page.waitForTimeout(300);
const bell = page.locator('button:has-text("Bell pair")').first();
if (await bell.count()) await bell.click();
await page.waitForTimeout(600);
await page.locator('button:has-text("Generated QASM")').first().click().catch(() => {});
await page.waitForTimeout(400);
await page.screenshot({ path: path.join(__dirname, 'circuit.png') });
console.log('wrote circuit.png');

await browser.close();
console.log('done');
