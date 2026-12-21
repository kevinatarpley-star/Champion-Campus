import fs from 'node:fs';
import path from 'node:path';
import puppeteer from 'puppeteer-core';

const root = path.dirname(new URL(import.meta.url).pathname);
const qa = path.join(root, 'qa');
const chrome = process.env.CHROME_PATH || '/usr/bin/google-chrome';
const browser = await puppeteer.launch({
  executablePath: chrome,
  headless: true,
  protocolTimeout: 240_000,
  args: [
    '--no-sandbox',
    '--disable-dev-shm-usage',
    '--enable-webgl',
    '--ignore-gpu-blocklist',
    '--enable-unsafe-swiftshader',
    '--use-angle=swiftshader',
  ],
});

async function capture(name, viewport) {
  const page = await browser.newPage();
  await page.setViewport(viewport);
  const messages = [];
  page.on('console', message => {
    if (message.type() === 'error' || message.type() === 'warn') messages.push(`${message.type()}: ${message.text()}`);
  });
  const url = `http://127.0.0.1:8765/premium-bay/?proof&lod=${name}`;
  await page.goto(url, {waitUntil: 'networkidle0', timeout: 60_000});
  await page.waitForFunction(() => document.body.dataset.proof === 'captured', {timeout: 180_000});

  const before = await page.evaluate(() => window.previewMetrics.position());
  await page.keyboard.down('KeyW');
  await new Promise(resolve => setTimeout(resolve, 700));
  await page.keyboard.up('KeyW');
  await new Promise(resolve => setTimeout(resolve, 150));
  const after = await page.evaluate(() => window.previewMetrics.position());
  const keyboardDelta = Math.hypot(...after.map((value, index) => value - before[index]));
  const proof = await page.$('#render-proof');
  if (!proof) throw new Error(`${name} proof image is missing`);
  const screenshot = path.join(qa, `interactive-reflection-${name}.jpg`);
  await proof.screenshot({path: screenshot, type: 'jpeg', quality: 94});
  const result = await page.evaluate(() => ({
    metrics: {...window.previewMetrics, position: window.previewMetrics.position()},
    dataset: {...document.body.dataset},
  }));
  result.url = url;
  result.keyboardDelta = keyboardDelta;
  result.consoleMessages = messages;
  result.screenshotBytes = fs.statSync(screenshot).size;
  if (result.metrics.probe !== 'bay-01' || result.dataset.proof !== 'captured') throw new Error(`${name} did not capture the Bay 01 probe`);
  if (keyboardDelta < 0.1) throw new Error(`${name} keyboard walk did not move the camera`);
  if (result.screenshotBytes < 30_000) throw new Error(`${name} screenshot is unexpectedly small`);
  await page.close();
  return result;
}

try {
  const full = await capture('full', {width: 720, height: 467, deviceScaleFactor: 1});
  const mobile = await capture('mobile', {width: 390, height: 844, deviceScaleFactor: 1, isMobile: true, hasTouch: true});
  fs.writeFileSync(path.join(qa, 'interactive-proof.json'), `${JSON.stringify({
    capturedAt: new Date().toISOString(),
    full,
    mobile,
    visualGatePassed: false,
  }, null, 2)}\n`);
  console.log(JSON.stringify({full, mobile}, null, 2));
} finally {
  await browser.close();
}
