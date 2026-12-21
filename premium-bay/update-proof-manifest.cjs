#!/usr/bin/env node
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');

const root = __dirname;
const qa = path.join(root, 'qa');
const manifestPath = path.join(qa, 'reflection-probe.json');
const proofPath = path.join(qa, 'interactive-proof.json');
const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
const proof = JSON.parse(fs.readFileSync(proofPath, 'utf8'));
const sha = file => crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');

for (const id of ['legacy', 'full', 'mobile']) {
  const screenshot = path.join(qa, `interactive-reflection-${id}.jpg`);
  manifest[`${id}ScreenshotSha256`] = sha(screenshot);
  manifest[`${id}ScreenshotBytes`] = fs.statSync(screenshot).size;
  manifest[`${id}FirstFrameMs`] = proof[id].metrics.firstFrameMs;
}
manifest.interactiveProofCaptured = true;
manifest.interactiveProofSha256 = sha(proofPath);
manifest.legacyToBaySsim = proof.legacyToBaySsim;
manifest.presentation = proof.full.metrics.presentation;
manifest.heroMeshes = proof.full.metrics.heroMeshes;
manifest.visualGatePassed = false;
fs.writeFileSync(manifestPath, `${JSON.stringify(manifest, null, 2)}\n`);
