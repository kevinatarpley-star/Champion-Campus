// Developer build only. Run node render/export.cjs. No WebGL or UI is involved.
const fs=require('node:fs'), path=require('node:path');
const {createCanvas,GlobalFonts,loadImage}=require('@napi-rs/canvas');
const out=path.join(__dirname,'exported');
fs.mkdirSync(out,{recursive:true});
// Skia's bare "sans-serif" fallback can be a serif face on Linux.
// Use the same Arial substitute as the browser where installed.
const fonts=GlobalFonts.families.map(f=>f.family);
const sans=['Arial','Liberation Sans','Nimbus Sans','Noto Sans','DejaVu Sans'].find(f=>fonts.includes(f));
function canvasElement(){
 const canvas=createCanvas(1,1),ctx=canvas.getContext('2d');
 const prop=Object.getOwnPropertyDescriptor(Object.getPrototypeOf(ctx),'font');
 if(sans&&prop?.set)Object.defineProperty(ctx,'font',{
   get:prop.get,set(v){prop.set.call(this,v.replace(/(?:Arial(?:,\s*sans-serif)?|sans-serif)$/i,sans))}
 });
 return canvas
}
globalThis.document={createElement:canvasElement};
globalThis.matchMedia=()=>({matches:false});
async function main(){
 // Kev's own logo for every sign that carries it (stamp and plate in studio.js).
 globalThis.crestImage=await loadImage(path.join(__dirname,'..','brand','crest.webp'));
 // Pictures out of mats/ that stand on a texture (picture in studio.js).
 globalThis.campusPictures={};for(const f of ['circuit.webp','scans/clay.webp'])if(fs.existsSync(path.join(__dirname,'..','mats',f)))globalThis.campusPictures[f]=await loadImage(path.join(__dirname,'..','mats',f));
 const [{studio},{environment},{createCarFactory},{buildCommons},{hangout},{buildGarages},{buildTrack},{buildLandscape}]=await Promise.all(
 ['studio','atmosphere','cars','commons','hangout','garages','track','landscape'].map(n=>import('../'+n+'.js')));
 const renderer={capabilities:{getMaxAnisotropy:()=>8}},api=studio(renderer),{scene,T}=api;
 // Keep actual objects, exclude the raster-only lights, sprites and contact shadows.
 api.shadow=api.glow=()=>null;
 const factory=createCarFactory(api),cars=new Set();
 api.car=(...args)=>{const car=factory(...args);cars.add(car);return car};
 environment(api,renderer); const {curve}=buildTrack(api); const {hero}=buildCommons(api);hangout(api);
 (await import('../plaza.js')).buildPlaza(api);
 api.staticDoors=true;
 const lifts=buildGarages(api);
 (await import('../lecture.js')).buildLecture(api);
 (await import('../headquarters.js')).buildHQ(api);
 const academy=(await import('../academy.js')).buildAcademy(api);
 (await import('../stairs.js')).buildStairs(api,academy);
 (await import('../pavilion.js')).buildPavilion(api);
 const plant=buildLandscape(api)||{};
 (await import('../approach.js')).buildApproach(api,plant);
 (await import('../track-strip.js')).buildStrip(api,plant);
 const trail=(await import('../landscape-trail.js')).buildTrail(api);
 // The ground of the 4x4 area ('4x4 earth') is mixed in the walk's own shader. Its pictures go out by themselves:
 // trail-where.png says what lies where (red clay, green sand, blue wet), trail-shade.png is the shade on it. Both
 // cover x 213 to 287 and z 207 to 379, north at the top. trail-clay.png and trail-sand.png repeat every 3.4 and 3 m.
 for(const [name,t] of Object.entries(trail.pictures))fs.writeFileSync(path.join(out,'trail-'+name+'.png'),t.image.toBuffer('image/png'));
 (await import('../facades.js')).buildFacades(api,academy);
 // Match the precise starting pose in campus.js drive() before any time step.
 const lap=.965,length=curve.getLength(),f=curve.getTangentAt(lap);
 const pace=new T.Group();scene.add(pace);pace.position.copy(curve.getPointAt(lap));
 pace.rotation.y=Math.atan2(f.x,f.z);
 const eye=curve.getPointAt((lap+1-7.75/length)%1),aim=curve.getPointAt((lap+6.6/length)%1);
 eye.y+=3.07;aim.y+=.88;
 console.log('Race start, Three.js coordinates',{position:pace.position.toArray(),eye:eye.toArray(),aim:aim.toArray(),forward:f.toArray()});
 scene.updateMatrixWorld(true);
 console.log('Built',lifts.length,'bays and',cars.size,'cars');
 // Finished pieces and trees are not in the scene file: render/pano.py stands them up itself, from
 // exhibits/props, at the places written here.
 const list=api.placed.map(({name,zone,g})=>({name,zone,at:g.matrixWorld.toArray()}));
 fs.writeFileSync(path.join(out,'props.json'),JSON.stringify({props:list,trees:[]}));
 console.log('Pieces',list.length,'trees in the woods of the walk',api.wood.length);
 // These stone surfaces share a browser material with the gallery plinths.
 // Split the lounge and treads for the offline renderer. Only give them a
 // fallback planar UV if the original material does not already have a map.
 const floorMaterials=new Map();
 scene.traverseVisible(o=>{
   if(!o.isMesh||!o.material.color)return;
   const m=o.material,r=o.geometry.parameters;
   if(m.color.getHex()===0x3a4146 && o.matrixWorld.elements[13]<=0){
     if(!floorMaterials.has(m)){
       const floor=m.clone();floor.name=m.name||'Lounge floor';floorMaterials.set(m,floor);
     }
     o.material=floorMaterials.get(m);
   }
   if(o.geometry.isRingGeometry||o.geometry.type==='RingGeometry'){
     if(r.innerRadius===8.13&&r.outerRadius===16.9&&!m.name)m.name='Terrazzo';
   }
 });
 const g={asset:{version:'2.0',generator:'Champion campus offline scene'},scene:0,scenes:[{nodes:[]}],nodes:[],meshes:[],materials:[],textures:[],images:[],samplers:[],bufferViews:[],accessors:[],buffers:[]};
 let offset=0,triangles=0;const chunks=[];
 function view(data,target){
  const b=Buffer.isBuffer(data)?data:Buffer.from(data.buffer,data.byteOffset,data.byteLength);
  const n=g.bufferViews.push({buffer:0,byteOffset:offset,byteLength:b.length,target})-1;
  chunks.push(b);offset+=b.length;
  if(offset%4){const pad=4-offset%4;chunks.push(Buffer.alloc(pad));offset+=pad} return n
 }
 function acc(a,k,min,max){
   const index=a instanceof Uint32Array;
   return g.accessors.push({bufferView:view(a,index?34963:34962),componentType:index?5125:5126,count:a.length/k,type:k===1?'SCALAR':'VEC'+k,min,max})-1
 }
 const images=new Map(),materials=new Map(),textures=new Map(),samplers=new Map();
 function tex(t,alpha){
  const src=t.image;
  if(!images.has(src)){
    let c=src;
    if(alpha){
      c=createCanvas(src.width,src.height);
      const ctx=c.getContext('2d');ctx.drawImage(src,0,0);
      const buf=ctx.getImageData(0,0,src.width,src.height),p=buf.data;
      for(let i=0;i<p.length;i+=4){p[i+3]=p[i+1];p[i]=p[i+1]=p[i+2]=255}
      ctx.putImageData(buf,0,0);
    }
    const b=c.toBuffer('image/png'),name='Campus_'+String(g.images.length).padStart(3,'0');
    fs.writeFileSync(path.join(out,name+'.png'),b);
    images.set(src,g.images.push({name,bufferView:view(b),mimeType:'image/png'})-1);
  }
  const wrap=w=>w===T.RepeatWrapping?10497:w===T.MirroredRepeatWrapping?33648:33071;
  const wrapS=wrap(t.wrapS),wrapT=wrap(t.wrapT),key=wrapS+'-'+wrapT;
  if(!samplers.has(key))samplers.set(key,g.samplers.push({wrapS,wrapT})-1);
  const source=images.get(src),sampler=samplers.get(key),id=source+'-'+sampler;
  if(!textures.has(id))textures.set(id,g.textures.push({source,sampler})-1);
  return {index:textures.get(id)}
 }
 function material(m,car){
   if(materials.has(m))return materials.get(m);
   const color=m.color.toArray(),lit=m.isMeshBasicMaterial&&!m.alphaTest&&!m.alphaMap;
   const p={baseColorFactor:[...color,m.opacity],metallicFactor:m.metalness??0,roughnessFactor:m.roughness??.65};
   if(m.map||m.alphaMap)p.baseColorTexture=tex(m.map||m.alphaMap,!m.map);
   let kind=car?(lit?'Car lights':m.transparent?'Car glass':m.metalness>.6?'Car alloy':
     m.clearcoat||m.color.getHex()!==0xffffff?'Car paint':m.metalness?'Car lens':'Car interior'):
     m.alphaMap?'Tire marks':lit?(m.map?'Sign':'LED'):m.transparent?'Glass':m.bumpMap?'Block wall':m.map?'Surface':'Finish';
   const name=(m.name||kind)+' '+m.color.getHexString()+' '+g.materials.length;
   const spec={name,pbrMetallicRoughness:p,doubleSided:m.side===T.DoubleSide};
   if(m.alphaTest){spec.alphaMode='MASK';spec.alphaCutoff=m.alphaTest}
   else if(m.transparent)spec.alphaMode='BLEND';
   if(lit){spec.emissiveFactor=color;if(m.map)spec.emissiveTexture=p.baseColorTexture}
   else if(m.emissive)spec.emissiveFactor=m.emissive.toArray().map(v=>Math.min(1,v*m.emissiveIntensity));
   if(m.clearcoat){
     g.extensionsUsed=['KHR_materials_clearcoat'];
     spec.extensions={KHR_materials_clearcoat:{clearcoatFactor:m.clearcoat,clearcoatRoughnessFactor:m.clearcoatRoughness}};
   }
   const id=g.materials.push(spec)-1;materials.set(m,id);return id
 }
 const groups=new Map();
 scene.traverseVisible(o=>{
   if(!o.isMesh)return;
   if(o.isInstancedMesh||Array.isArray(o.material))throw Error('Unexpected batched mesh '+o.name);
   if(o.material.isShaderMaterial||!o.material.visible)return;
   let car=o.parent;while(car&&!cars.has(car))car=car.parent;
   const m=o.material,mat=material(m,car),key=car||m;
   if(!groups.has(key))groups.set(key,{name:car?((car.parent===hero?'Hero ':'')+car.name+' '+groups.size):g.materials[mat].name,parts:new Map()});
   const parts=groups.get(key).parts;
   if(!parts.has(mat))parts.set(mat,[]);
   parts.get(mat).push(o);
 });
 const v=new T.Vector3(),uv=new T.Vector2(),nm=new T.Matrix3();
 function primitive(meshes,mat){
  let nv=0,ni=0;
  for(const {geometry:a} of meshes){nv+=a.attributes.position.count;ni+=a.index?.count??a.attributes.position.count}
  const m=meshes[0].material,t=m.map||m.alphaMap;
  if(t?.matrixAutoUpdate)t.updateMatrix();
  const P=new Float32Array(nv*3),N=new Float32Array(nv*3),C=m.vertexColors?new Float32Array(nv*3):null,
    U=t||m.name==='Lounge floor'?new Float32Array(nv*2):null,I=new Uint32Array(ni);
  const min=[Infinity,Infinity,Infinity],max=[-Infinity,-Infinity,-Infinity];
  let off=0,j=0;
  for(const o of meshes){
    const a=o.geometry,attr=a.attributes,world=o.matrixWorld;
    if(!attr.normal)a.computeVertexNormals();
    nm.getNormalMatrix(world);
    const back=m.side===T.BackSide,reverse=back!==(world.determinant()<0);
    for(let i=0;i<attr.position.count;i++){
      const k=(i+off)*3;
      v.fromBufferAttribute(attr.position,i).applyMatrix4(world).toArray(P,k);
      for(let c=0;c<3;c++){min[c]=Math.min(min[c],P[k+c]);max[c]=Math.max(max[c],P[k+c])}
      v.fromBufferAttribute(attr.normal,i).applyNormalMatrix(nm);
      if(!v.lengthSq())v.set(0,1,0);
      if(back)v.negate();v.toArray(N,k);
      if(C){if(attr.color)v.fromBufferAttribute(attr.color,i);else v.set(1,1,1);v.toArray(C,k)}
      if(U){
        if(t){
          uv.fromBufferAttribute(attr.uv,i).applyMatrix3(t.matrix);
          if(t.flipY)uv.y=1-uv.y;
        }else uv.set(P[k]/4,P[k+2]/4);
        uv.toArray(U,(i+off)*2);
      }
    }
    const n=a.index?.count??attr.position.count;
    for(let i=0;i<n;i+=3){
     for(const l of reverse?[0,2,1]:[0,1,2])I[j++]=off+(a.index?a.index.getX(i+l):i+l)
    }
    off+=attr.position.count;
  }
  if(j!==ni||!min.concat(max).every(Number.isFinite)||!I.every(i=>i<nv)||
     ![N,C,U].every(a=>!a||a.every(Number.isFinite)))throw Error('Invalid geometry '+mat);
  triangles+=ni/3;
  const attributes={POSITION:acc(P,3,min,max),NORMAL:acc(N,3)};
  if(C)attributes.COLOR_0=acc(C,3);
  if(U)attributes.TEXCOORD_0=acc(U,2);
  return {attributes,indices:acc(I,1),material:mat}
 }
 for(const {name,parts} of groups.values()){
   const primitives=[];for(const [mat,meshes] of parts)primitives.push(primitive(meshes,mat));
   const mesh=g.meshes.push({name,primitives})-1;
   g.scenes[0].nodes.push(g.nodes.push({name,mesh})-1);
 }
 g.buffers.push({byteLength:offset});
 const json=Buffer.from(JSON.stringify(g)),pad=Buffer.alloc((4-json.length%4)%4,32);
 function words(...values){const b=Buffer.alloc(values.length*4);values.forEach((n,i)=>b.writeUInt32LE(n,i*4));return b}
 const len=json.length+pad.length,size=28+len+offset;
 const file=path.join(out,'campus.glb'),fd=fs.openSync(file+'.part','w');
 for(const b of [words(0x46546c67,2,size,len,0x4e4f534a),json,pad,words(offset,0x004e4942),...chunks])fs.writeFileSync(fd,b);
 fs.closeSync(fd);fs.renameSync(file+'.part',file);
 console.log({file,size,triangles,objects:g.nodes.length,materials:g.materials.length,images:g.images.length});
}
main().catch(e=>{console.error(e);process.exitCode=1})
