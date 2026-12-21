#!/usr/bin/env node
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const {auditGlb} = require('./audit-glb.cjs');

const root = __dirname;
const manifest = JSON.parse(fs.readFileSync(path.join(root, 'qa', 'cabin-pass.json'), 'utf8'));
const fullPath = path.join(root, 'assets', 'garage-a-bay-01.glb');
const mobilePath = path.join(root, 'assets', 'garage-a-bay-01.mobile.glb');
const sha = file => crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const readJsonChunk = file => {
  const bytes = fs.readFileSync(file), jsonLength = bytes.readUInt32LE(12);
  if (bytes.toString('ascii', 0, 4) !== 'glTF') throw new Error(`${file} is not a GLB`);
  return JSON.parse(bytes.subarray(20, 20 + jsonLength).toString());
};

const full = auditGlb(fullPath), mobile = auditGlb(mobilePath), failures = [];
if (full.sha256 !== manifest.fullAssetSha256) failures.push('full cabin asset changed without review');
if (mobile.sha256 !== manifest.mobileAssetSha256) failures.push('mobile cabin asset changed without review');
if (mobile.bytes > full.bytes * .9) failures.push('mobile cabin package must remain at least 10% smaller');
if (manifest.sourceVehicle.license !== 'CC-BY-4.0') failures.push('licensed source attribution is missing');
for (const [filename, expected] of Object.entries(manifest.authoredTextureSha256)) {
  const file = path.join(root, 'materials', filename);
  if (!fs.existsSync(file) || sha(file) !== expected) failures.push(`${filename} changed without review`);
}
for (const [label, file] of [['full', fullPath], ['mobile', mobilePath]]) {
  const names = new Set((readJsonChunk(file).materials || []).map(material => material.name));
  for (const required of manifest.requiredMaterials) if (!names.has(required)) failures.push(`${label} asset is missing ${required}`);
}
if (!manifest.visualReview?.trim()) failures.push('cabin eye-level review status is missing');
if (manifest.visualGatePassed !== false) failures.push('the cabin pass cannot approve the complete bay visual gate');
if (failures.length) { console.error(failures.join('\n')); process.exit(1); }
console.log(JSON.stringify({
  full: {bytes: full.bytes, triangles: full.triangles},
  mobile: {bytes: mobile.bytes, triangles: mobile.triangles},
  mobileByteReduction: Number((1 - mobile.bytes / full.bytes).toFixed(4)),
  requiredMaterials: manifest.requiredMaterials.length,
  visualGatePassed: false
}, null, 2));
