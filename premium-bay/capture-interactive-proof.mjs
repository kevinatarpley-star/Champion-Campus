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
  // Preserve the reviewed camera label with each immutable WebGL proof.
  const page = await browser.newPage();
  await page.setViewport(viewport);
  const messages = [];
  page.on('console', message => {
    if (message.type() === 'error' || message.type() === 'warn') {
      const entry = `${message.type()}: ${message.text()}`;
      messages.push(entry);
      console.error(`${id} ${entry}`);
    }
  });
  page.on('pageerror', error => {const entry=`pageerror: ${error.stack || error.message}`;messages.push(entry);console.error(`${id} ${entry}`)});
  page.on('requestfailed', request => {const entry=`requestfailed: ${request.url()} ${request.failure()?.errorText || ''}`;messages.push(entry);console.error(`${id} ${entry}`)});
  const url = `http://127.0.0.1:8765/premium-bay/?proof&lod=${lod}${probe === 'legacy-hall' ? '&probe=legacy&composition=visitor' : '&composition=close'}`;
  await page.goto(url, {waitUntil: 'networkidle0', timeout: 60_000});
  try {
    await page.waitForFunction(() => document.body.dataset.proof === 'captured', {timeout: 75_000});
  } catch (error) {
    const state = await page.evaluate(() => ({dataset: {...document.body.dataset}, status: document.querySelector('#status')?.textContent, readout: document.querySelector('#readout')?.textContent}));
    throw new Error(`${id} proof timeout: ${JSON.stringify(state)}; ${messages.join('; ') || error.message}`);
  }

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
  const expectedPresentation = probe === 'legacy-hall' ? 'front-practical-visitor' : 'front-practical-close';
  if (result.metrics.presentation !== expectedPresentation || result.dataset.presentation !== expectedPresentation) throw new Error(`${id} did not capture ${expectedPresentation}`);
  if (result.metrics.heroMeshes !== 18) throw new Error(`${id} expected 18 licensed Malibu meshes, received ${result.metrics.heroMeshes}`);
  if (probe === 'bay-01' && keyboardDelta < 0.1) throw new Error(`${id} keyboard walk did not move the camera`);
  if (result.screenshotBytes < 30_000) throw new Error(`${id} screenshot is unexpectedly small`);
  if (messages.length) throw new Error(`${id} reported browser-console errors: ${messages.join('; ')}`);
  await page.close();
  return result;
}

async function compareSsim(leftPath, rightPath) {
  const page = await browser.newPage();
  const source = file => `data:image/jpeg;base64,${fs.readFileSync(file).toString('base64')}`;
  await page.setContent(`<img id="left" src="${source(leftPath)}"><img id="right" src="${source(rightPath)}">`);
  const score = await page.evaluate(async () => {
    const images = [document.querySelector('#left'), document.querySelector('#right')];
    await Promise.all(images.map(image => image.decode()));
    const width = 180, height = 117, canvas = document.createElement('canvas');
    canvas.width = width;canvas.height = height;
    const context = canvas.getContext('2d', {willReadFrequently: true});
    const samples = images.map(image => {
      context.clearRect(0, 0, width, height);context.drawImage(image, 0, 0, width, height);
      const pixels = context.getImageData(0, 0, width, height).data, luminance = new Float64Array(width * height);
      for (let pixel = 0, sample = 0; pixel < pixels.length; pixel += 4, sample++) luminance[sample] = .2126 * pixels[pixel] + .7152 * pixels[pixel + 1] + .0722 * pixels[pixel + 2];
      return luminance;
    });
    const count = samples[0].length;
    let leftMean = 0, rightMean = 0;
    for (let index = 0; index < count; index++) {leftMean += samples[0][index];rightMean += samples[1][index]}
    leftMean /= count;rightMean /= count;
    let leftVariance = 0, rightVariance = 0, covariance = 0;
    for (let index = 0; index < count; index++) {const left = samples[0][index] - leftMean, right = samples[1][index] - rightMean;leftVariance += left * left;rightVariance += right * right;covariance += left * right}
    leftVariance /= count - 1;rightVariance /= count - 1;covariance /= count - 1;
    const c1 = (2.55 ** 2), c2 = (7.65 ** 2);
    return ((2 * leftMean * rightMean + c1) * (2 * covariance + c2)) / ((leftMean ** 2 + rightMean ** 2 + c1) * (leftVariance + rightVariance + c2));
  });
  await page.close();
  return Number(score.toFixed(6));
}

try {
  const legacy = await capture('legacy', 'full', {width: 720, height: 467, deviceScaleFactor: 1}, 'legacy-hall');
  const full = await capture('full', 'full', {width: 720, height: 467, deviceScaleFactor: 1});
  const mobile = await capture('mobile', 'mobile', {width: 390, height: 844, deviceScaleFactor: 1, isMobile: true, hasTouch: true});
  const legacyToBaySsim = await compareSsim(path.join(qa, 'interactive-reflection-legacy.jpg'), path.join(qa, 'interactive-reflection-full.jpg'));
  fs.writeFileSync(path.join(qa, 'interactive-proof.json'), `${JSON.stringify({
    capturedAt: new Date().toISOString(),
    legacy,
    full,
    mobile,
    legacyToBaySsim,
    visualGatePassed: false,
  }, null, 2)}\n`);
  console.log(JSON.stringify({legacy, full, mobile, legacyToBaySsim}, null, 2));
} finally {
  await browser.close();
}