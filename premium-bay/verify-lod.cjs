#!/usr/bin/env node
const crypto = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const {auditGlb} = require('./audit-glb.cjs');

const root = __dirname;
const manifest = JSON.parse(fs.readFileSync(path.join(root, 'qa', 'mobile-lod.json'), 'utf8'));
const fullPath = path.join(root, 'assets', 'garage-a-bay-01.glb');
const mobilePath = path.join(root, 'assets', 'garage-a-bay-01.mobile.glb');
const fullRender = path.join(root, 'qa', 'bay-01-material-check.jpg');
const mobileRender = path.join(root, 'qa', 'bay-01-mobile-lod.jpg');
const full = auditGlb(fullPath), mobile = auditGlb(mobilePath), failures = [];
const sha = file => crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');

for (const [label, file, expected] of [
  ['full asset', fullPath, manifest.fullAssetSha256],
  ['mobile asset', mobilePath, manifest.mobileAssetSha256],
  ['full render', fullRender, manifest.fullRenderSha256],
  ['mobile render', mobileRender, manifest.mobileRenderSha256],
]) if (sha(file) !== expected) failures.push(`${label} hash changed without a new eye-level review`);

if (mobile.bytes > full.bytes * .9) failures.push('mobile bytes must be at least 10% lower');
if (mobile.triangles > full.triangles * .8) failures.push('mobile triangles must be at least 20% lower');
if (mobile.primitives > full.primitives * .65) failures.push('mobile draw primitives must be at least 35% lower');
if (mobile.meshes > full.meshes * .4) failures.push('mobile mesh objects must be at least 60% lower');
if (mobile.materials !== full.materials) failures.push('safe LOD must preserve the reviewed material set');
if (mobile.normalMappedMaterials !== full.normalMappedMaterials) failures.push('safe LOD must preserve normal-mapped materials');
if (manifest.identicalCameraSsim < .9) failures.push('identical-camera SSIM must remain at least 0.9');
if (!manifest.visualReview?.trim()) failures.push('missing visual review');
if (manifest.visualGatePassed !== false) failures.push('mobile optimization cannot approve the full visual gate');
if (failures.length) {console.error(failures.join('\n'));process.exit(1)}

console.log(JSON.stringify({
  bytes: {full: full.bytes, mobile: mobile.bytes, reduction: 1-mobile.bytes/full.bytes},
  triangles: {full: full.triangles, mobile: mobile.triangles, reduction: 1-mobile.triangles/full.triangles},
  primitives: {full: full.primitives, mobile: mobile.primitives, reduction: 1-mobile.primitives/full.primitives},
  meshes: {full: full.meshes, mobile: mobile.meshes, reduction: 1-mobile.meshes/full.meshes},
  identicalCameraSsim: manifest.identicalCameraSsim,
  visualGatePassed: false,
}, null, 2));
