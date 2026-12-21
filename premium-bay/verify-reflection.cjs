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
};
const sha = file => crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const failures = [];

if (sha(files.full) !== manifest.fullProbeSha256) failures.push('full probe changed without review');
if (sha(files.mobile) !== manifest.mobileProbeSha256) failures.push('mobile probe changed without review');
if (fs.statSync(files.full).size !== manifest.fullProbeBytes) failures.push('full probe byte count changed');
if (fs.statSync(files.mobile).size !== manifest.mobileProbeBytes) failures.push('mobile probe byte count changed');
if (manifest.mobileProbeBytes > manifest.fullProbeBytes * .4) failures.push('mobile probe must remain at least 60% smaller');
for (const requirement of [
  "bay-01-reflection${mobileLod?'-mobile':''}.jpg",
  "params.get('probe')==='legacy'",
  'new T.PMREMGenerator(renderer)',
  "document.body.dataset.probe=legacyProbe?'legacy-hall':'bay-01'",
]) if (!preview.includes(requirement)) failures.push(`missing preview integration: ${requirement}`);
if (manifest.visualGatePassed !== false) failures.push('reflection input cannot approve the full visual gate');
if (failures.length) { console.error(failures.join('\n')); process.exit(1); }

console.log(JSON.stringify({
  fullProbeBytes: manifest.fullProbeBytes,
  mobileProbeBytes: manifest.mobileProbeBytes,
  reduction: 1 - manifest.mobileProbeBytes / manifest.fullProbeBytes,
  hiddenVehicleMeshes: manifest.hiddenVehicleMeshes,
  interactiveProofCaptured: manifest.interactiveProofCaptured,
  visualGatePassed: false,
}, null, 2));
