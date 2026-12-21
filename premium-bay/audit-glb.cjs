#!/usr/bin/env node
const fs = require('node:fs');
const crypto = require('node:crypto');

const file = process.argv[2];
if (!file) throw new Error('Usage: node premium-bay/audit-glb.cjs MODEL.glb');
const bytes = fs.readFileSync(file);
if (bytes.toString('ascii', 0, 4) !== 'glTF') throw new Error('Not a binary glTF');
const jsonLength = bytes.readUInt32LE(12);
const gltf = JSON.parse(bytes.subarray(20, 20 + jsonLength).toString());

let triangles = 0;
let vertices = 0;
for (const mesh of gltf.meshes || []) {
  for (const primitive of mesh.primitives || []) {
    const position = gltf.accessors[primitive.attributes.POSITION];
    vertices += position.count;
    triangles += primitive.indices == null
      ? position.count / 3
      : gltf.accessors[primitive.indices].count / 3;
  }
}
const materials = gltf.materials || [];
const report = {
  file,
  bytes: bytes.length,
  sha256: crypto.createHash('sha256').update(bytes).digest('hex'),
  nodes: (gltf.nodes || []).length,
  meshes: (gltf.meshes || []).length,
  primitives: (gltf.meshes || []).reduce((n, mesh) => n + mesh.primitives.length, 0),
  vertices,
  triangles: Math.round(triangles),
  materials: materials.length,
  textures: (gltf.textures || []).length,
  images: (gltf.images || []).length,
  normalMappedMaterials: materials.filter(material => material.normalTexture).length,
  occlusionMappedMaterials: materials.filter(material => material.occlusionTexture).length,
  emissiveMappedMaterials: materials.filter(material => material.emissiveTexture).length,
};
console.log(JSON.stringify(report, null, 2));
