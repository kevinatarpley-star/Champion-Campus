#!/usr/bin/env node
const fs = require('node:fs');
const path = require('node:path');

const manifestPath = process.argv[2] || path.join(__dirname, 'qa', 'asset-intake.json');
const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
const allowedLicenses = new Set(['CC0-1.0', 'CC-BY-4.0']);
const allowedDecisions = new Set(['reject', 'benchmark-only', 'eligible-for-visual-review']);
const failures = [];

for (const candidate of manifest.candidates || []) {
  const prefix = candidate.id || '<missing id>';
  if (!candidate.id) failures.push(`${prefix}: missing id`);
  if (!candidate.sourceUrl?.startsWith('https://')) failures.push(`${prefix}: sourceUrl must be HTTPS`);
  if (!candidate.licenseUrl?.startsWith('https://')) failures.push(`${prefix}: licenseUrl must be HTTPS`);
  if (!allowedLicenses.has(candidate.license)) failures.push(`${prefix}: unsupported license ${candidate.license}`);
  if (!allowedDecisions.has(candidate.decision)) failures.push(`${prefix}: invalid decision ${candidate.decision}`);
  if (!candidate.audit?.sha256?.match(/^[a-f0-9]{64}$/)) failures.push(`${prefix}: missing audited SHA-256`);
  if (!Number.isInteger(candidate.audit?.triangles) || candidate.audit.triangles < 1) failures.push(`${prefix}: invalid triangle count`);
  if (!Number.isInteger(candidate.audit?.bytes) || candidate.audit.bytes < 1) failures.push(`${prefix}: invalid byte count`);
  if (!candidate.eyeLevelReview?.trim()) failures.push(`${prefix}: missing eye-level review`);
  if (!candidate.decisionReason?.trim()) failures.push(`${prefix}: missing decision reason`);

  if (candidate.role === 'hero-vehicle') {
    const advancedMaterialExtensions = (candidate.audit.extensionsUsed || []).filter(extension =>
      ['KHR_materials_clearcoat', 'KHR_materials_specular', 'KHR_materials_transmission'].includes(extension)
    ).length;
    const materiallyDetailed = candidate.audit.nodes >= 10 && candidate.audit.meshes >= 10 &&
      candidate.audit.materials >= 5 && candidate.audit.normalMappedMaterials >= 1 &&
      (candidate.audit.occlusionMappedMaterials >= 1 || advancedMaterialExtensions >= 2);
    if (!materiallyDetailed && candidate.decision !== 'reject') {
      failures.push(`${prefix}: simplified hero vehicle must remain rejected`);
    }
  }

  // Numbers can qualify an asset for review, never approve it. A human eye-level
  // comparison remains mandatory before the viewer or production campus can use it.
  if (candidate.decision === 'eligible-for-visual-review' && candidate.visualGatePassed !== false) {
    failures.push(`${prefix}: intake cannot mark the visual gate passed`);
  }
}

if (!manifest.candidates?.length) failures.push('manifest has no candidates');
if (failures.length) {
  console.error(failures.join('\n'));
  process.exit(1);
}

const counts = manifest.candidates.reduce((result, candidate) => {
  result[candidate.decision] = (result[candidate.decision] || 0) + 1;
  return result;
}, {});
console.log(JSON.stringify({verified: manifest.candidates.length, decisions: counts, visualGatePassed: false}, null, 2));
