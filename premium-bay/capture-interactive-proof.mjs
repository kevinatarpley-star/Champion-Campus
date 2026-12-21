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

async function capture(id, lod, viewport, probe = 'bay-01') {
  const page = await browser.newPage();
  await page.setViewport(viewport);
  const messages = [];
  page.on('console', message => {
    if (message.type() === 'error' || message.type() === 'warn') messages.push(`${message.type()}: ${message.text()}`);
  });
  const url = `http://127.0.0.1:8765/premium-bay/?proof&lod=${lod}${probe === 'legacy-hall' ? '&probe=legacy' : ''}`;
  await page.goto(url, {waitUntil: 'networkidle0', timeout: 60_000});
  await page.waitForFunction(() => document.body.dataset.proof === 'captured', {timeout: 180_000});

  const before = await page.evaluate(() => window.previewMetrics.position());
  await page.keyboard.down('KeyW');
  let after = before, keyboardDelta = 0;
  const movementDeadline = Date.now() + 6_000;
  while (keyboardDelta < 0.1 && Date.now() < movementDeadline) {
    await new Promise(resolve => setTimeout(resolve, 500));
    after = await page.evaluate(() => window.previewMetrics.position());
    keyboardDelta = Math.hypot(...after.map((value, index) => value - before[index]));
  }
  await page.keyboard.up('KeyW');
  await new Promise(resolve => setTimeout(resolve, 150));
  const proof = await page.$('#render-proof');
  if (!proof) throw new Error(`${id} proof image is missing`);
  const screenshot = path.join(qa, `interactive-reflection-${id}.jpg`);
  await proof.screenshot({path: screenshot, type: 'jpeg', quality: 94});
  const result = await page.evaluate(() => ({
    metrics: {...window.previewMetrics, position: window.previewMetrics.position()},
    dataset: {...document.body.dataset},
  }));
  result.url = url;
  result.keyboardDelta = keyboardDelta;
  result.consoleMessages = messages;
  result.screenshotBytes = fs.statSync(screenshot).size;
  if (result.metrics.probe !== probe || result.dataset.proof !== 'captured') throw new Error(`${id} did not capture the requested probe`);
  if (probe === 'bay-01' && keyboardDelta < 0.1) throw new Error(`${id} keyboard walk did not move the camera`);
  if (result.screenshotBytes < 30_000) throw new Error(`${id} screenshot is unexpectedly small`);
  if (messages.length) throw new Error(`${id} reported browser-console errors: ${messages.join('; ')}`);
  await page.close();
  return result;
}

try {
  const legacy = await capture('legacy', 'full', {width: 720, height: 467, deviceScaleFactor: 1}, 'legacy-hall');
  const full = await capture('full', 'full', {width: 720, height: 467, deviceScaleFactor: 1});
  const mobile = await capture('mobile', 'mobile', {width: 390, height: 844, deviceScaleFactor: 1, isMobile: true, hasTouch: true});
  fs.writeFileSync(path.join(qa, 'interactive-proof.json'), `${JSON.stringify({
    capturedAt: new Date().toISOString(),
    legacy,
    full,
    mobile,
    visualGatePassed: false,
  }, null, 2)}\n`);
  console.log(JSON.stringify({legacy, full, mobile}, null, 2));
} finally {
  await browser.close();
}
