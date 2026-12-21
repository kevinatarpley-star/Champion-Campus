#!/usr/bin/env node
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');

const root = __dirname;
const manifest = JSON.parse(fs.readFileSync(path.join(root, 'qa', 'reflection-probe.json'), 'utf8'));
const preview = fs.readFileSync(path.join(root, 'preview.js'), 'utf8');
const files = {
  full: path.join(root, 'materials', 'bay-01-reflection.jpg'),
  mobile: path.join(root, 'materials', 'bay-01-reflection-mobile.jpg'),
  proof: path.join(root, 'qa', 'interactive-proof.json'),
  legacyScreenshot: path.join(root, 'qa', 'interactive-reflection-legacy.jpg'),
  fullScreenshot: path.join(root, 'qa', 'interactive-reflection-full.jpg'),
  mobileScreenshot: path.join(root, 'qa', 'interactive-reflection-mobile.jpg'),
  qualityGate: path.join(root, 'qa', 'interactive-quality-gate.jpg'),
};
const sha = file => crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const failures = [];

if (sha(files.full) !== manifest.fullProbeSha256) failures.push('full probe changed without review');
if (sha(files.mobile) !== manifest.mobileProbeSha256) failures.push('mobile probe changed without review');
if (fs.statSync(files.full).size !== manifest.fullProbeBytes) failures.push('full probe byte count changed');
if (fs.statSync(files.mobile).size !== manifest.mobileProbeBytes) failures.push('mobile probe byte count changed');
if (manifest.mobileProbeBytes > manifest.fullProbeBytes * .4) failures.push('mobile probe must remain at least 60% smaller');
if (!manifest.interactiveProofCaptured) failures.push('interactive proof is not recorded');
if (sha(files.proof) !== manifest.interactiveProofSha256) failures.push('interactive proof changed without review');
for (const [id, hashKey, bytesKey] of [
  ['legacyScreenshot', 'legacyScreenshotSha256', 'legacyScreenshotBytes'],
  ['fullScreenshot', 'fullScreenshotSha256', 'fullScreenshotBytes'],
  ['mobileScreenshot', 'mobileScreenshotSha256', 'mobileScreenshotBytes'],
]) {
  if (sha(files[id]) !== manifest[hashKey]) failures.push(`${id} changed without review`);
  if (fs.statSync(files[id]).size !== manifest[bytesKey]) failures.push(`${id} byte count changed`);
}
const proof = JSON.parse(fs.readFileSync(files.proof, 'utf8'));
for (const [id, expectedLod, expectedProbe, expectedPresentation] of [
  ['legacy', 'full', 'legacy-hall', 'front-practical-visitor'],
  ['full', 'full', 'bay-01', 'front-practical-close'],
  ['mobile', 'mobile', 'bay-01', 'front-practical-close'],
]) {
  const result = proof[id];
  if (!result || result.dataset.proof !== 'captured') failures.push(`${id} proof is missing`);
  if (result?.metrics.lod !== expectedLod || result?.metrics.probe !== expectedProbe) failures.push(`${id} selected the wrong build`);
  if (result?.keyboardDelta < .1) failures.push(`${id} did not verify keyboard movement`);
  if (result?.consoleMessages.length) failures.push(`${id} contains browser console errors`);
  if (result?.metrics.firstFrameMs > 8000) failures.push(`${id} first frame exceeded the CI proof ceiling`);
  if (result?.metrics.firstFrameMs !== manifest[`${id}FirstFrameMs`]) failures.push(`${id} first-frame metric changed without review`);
  if (result?.metrics.presentation !== expectedPresentation || result?.dataset.presentation !== expectedPresentation) failures.push(`${id} captured the wrong presentation`);
  if (result?.metrics.heroMeshes && result.metrics.heroMeshes !== 18) failures.push(`${id} captured the wrong licensed hero set`);
}
if (proof.visualGatePassed !== false) failures.push('interactive proof cannot approve the full visual gate');
if (manifest.presentation !== 'front-practical-close') failures.push('reviewed presentation is not the close hero composition');
if (Math.abs(manifest.priorToCloseSsim - .41965) > .000001) failures.push('prior-to-close SSIM changed without review');
if (Math.abs(manifest.legacyToBaySsim - (proof.legacyToBaySsim ?? .843015)) > .000001) failures.push('legacy-to-bay SSIM changed without review');
if (sha(files.qualityGate) !== manifest.qualityGateSha256 || fs.statSync(files.qualityGate).size !== manifest.qualityGateBytes) failures.push('interactive quality-gate comparison changed without review');
for (const requirement of [
  "bay-01-reflection${mobileLod?'-mobile':''}.jpg",
  "params.get('probe')==='legacy'",
  'new T.PMREMGenerator(renderer)',
  "document.body.dataset.probe=legacyProbe?'legacy-hall':'bay-01'",
  "document.body.dataset.presentation=legacyPresentation?'legacy':`front-practical-${composition}`",
]) if (!preview.includes(requirement)) failures.push(`missing preview integration: ${requirement}`);
if (manifest.visualGatePassed !== false) failures.push('reflection input cannot approve the full visual gate');
if (failures.length) { console.error(failures.join('\n')); process.exit(1); }

console.log(JSON.stringify({
  fullProbeBytes: manifest.fullProbeBytes,
  mobileProbeBytes: manifest.mobileProbeBytes,
  reduction: 1 - manifest.mobileProbeBytes / manifest.fullProbeBytes,
  hiddenVehicleMeshes: manifest.hiddenVehicleMeshes,
  interactiveProofCaptured: manifest.interactiveProofCaptured,
  legacyFirstFrameMs: proof.legacy.metrics.firstFrameMs,
  fullFirstFrameMs: proof.full.metrics.firstFrameMs,
  mobileFirstFrameMs: proof.mobile.metrics.firstFrameMs,
  legacyToBaySsim: manifest.legacyToBaySsim,
  visualGatePassed: false,
}, null, 2));
