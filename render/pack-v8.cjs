// Convert the single PBR mesh in the approved V8 GLB to the small, fixed layout
// used by engine.js. Run from the project root with Node and ImageMagick 7.
const fs=require('node:fs'),{execFileSync}=require('node:child_process'),assert=require('node:assert/strict');
const raw=fs.readFileSync(process.argv[2]),end=20+raw.readUInt32LE(12);
const g=JSON.parse(raw.toString('utf8',20,end)),bin=raw.subarray(end+8);
assert.equal(g.meshes.length,1);
const primitive=g.meshes[0].primitives[0];
const buffer=i=>{const b=g.bufferViews[i];assert(!b.byteStride);return bin.subarray(b.byteOffset,b.byteOffset+b.byteLength)};
function attr(i,Type){
 const a=g.accessors[i];assert(!a.byteOffset);const b=buffer(a.bufferView);
 return new Type(b.buffer,b.byteOffset,b.byteLength/Type.BYTES_PER_ELEMENT)
}
const a=primitive.attributes,p=attr(a.POSITION,Float32Array),n=attr(a.NORMAL,Float32Array),uv=attr(a.TEXCOORD_0,Float32Array);
const tangent=attr(a.TANGENT,Int8Array),indices=attr(primitive.indices,Uint32Array),count=p.length/3;
assert(count<65536&&indices.every(i=>i<count)&&uv.length===count*2&&n.length===count*3&&tangent.length===count*4);
assert(uv.every(x=>x>=0&&x<=1)&&p.every(x=>Math.abs(x)<=.5));
const data=[new Uint32Array([count,indices.length]),new Uint16Array(indices),
 Int16Array.from(p,x=>Math.round(65534*x)),Int16Array.from(n,x=>Math.round(32767*x)),
 Uint16Array.from(uv,x=>Math.round(65535*x)),tangent];
fs.mkdirSync('exhibits',{recursive:true});
fs.writeFileSync('exhibits/v8.bin',Buffer.concat(data.map(a=>Buffer.from(a.buffer,a.byteOffset,a.byteLength))));
for(const [i,name,size,quality] of [[0,'paint',1024,91],[1,'metal',768,88],[2,'normal',1024,94]]){
 const input=buffer(g.images[g.textures[i].source].bufferView);
 execFileSync('magick',['-','-resize',String(size)+'x'+size,'-strip','-sampling-factor','4:4:4','-quality',String(quality),'exhibits/v8-'+name+'.jpg'],{input})
}
