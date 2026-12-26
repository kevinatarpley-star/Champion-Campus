// Packs a finished model for the walk and for the offline pictures: one .bin with the shape, one WebP per picture.
import fs from 'fs';import path from 'path';
import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import {dequantize,weld,simplify,flatten,join,prune,dedup} from '@gltf-transform/functions';
import {MeshoptDecoder,MeshoptSimplifier} from 'meshoptimizer';import sharp from 'sharp';
await MeshoptDecoder.ready;await MeshoptSimplifier.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder});
export async function writePack(out,name,parts,info){
  let lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];for(const p of parts)for(let i=0;i<p.position.length;i++){lo[i%3]=Math.min(lo[i%3],p.position[i]);hi[i%3]=Math.max(hi[i%3],p.position[i])}
  const mid=lo.map((v,i)=>(v+hi[i])/2),half=Math.max(...lo.map((v,i)=>(hi[i]-v)/2))||1,chunks=[];let at=0;
  const put=a=>{const b=Buffer.from(a.buffer,a.byteOffset,a.byteLength),o=at;chunks.push(b);at+=b.length;if(at%4){const p=4-at%4;chunks.push(Buffer.alloc(p));at+=p}return o};
  const list=[];let tri=0;
  for(const [k,p] of parts.entries()){
    const n=p.position.length/3,P=new Int16Array(n*4),N=new Int8Array(n*4);
    for(let i=0;i<n;i++)for(let c=0;c<3;c++){P[i*4+c]=Math.round((p.position[i*3+c]-mid[c])/half*32767);N[i*4+c]=Math.round(p.normal[i*3+c]*127)}
    const I=n>65535?Uint32Array.from(p.index):Uint16Array.from(p.index);tri+=I.length/3;
    const e={v:n,i:I.length,wide:n>65535,position:put(P),normal:put(N),uv:put(Float32Array.from(p.uv)),index:put(I)};
    for(const m of ['color','bumps','orm'])if(p[m]){const f=name+'-'+k+'-'+m+'.webp';let s=sharp(p[m]);const meta=await s.metadata();if(p.size&&meta.width>p.size)s=s.resize(p.size,p.size,{fit:'fill'});await s.webp({quality:m==='color'?84:m==='bumps'?86:78,alphaQuality:90,effort:5}).toFile(path.join(out,f));e[m]=f}
    for(const m of ['cut','both','rough','metal','tint'])if(p[m]!==undefined)e[m]=p[m];
    list.push(e)
  }
  fs.writeFileSync(path.join(out,name+'.bin'),Buffer.concat(chunks));
  const file=path.join(out,'props.json'),all=fs.existsSync(file)?JSON.parse(fs.readFileSync(file)):{};
  all[name]={mid:mid.map(v=>+v.toFixed(5)),half:+half.toFixed(5),size:hi.map((v,i)=>+(v-lo[i]).toFixed(3)),triangles:tri,parts:list,...info};
  fs.writeFileSync(file,JSON.stringify(all,null,1));
  const kb=fs.readdirSync(out).filter(f=>f.startsWith(name+'.')||f.startsWith(name+'-')).reduce((s,f)=>s+fs.statSync(path.join(out,f)).size,0)/1024;
  console.log(name.padEnd(14),String(tri).padStart(6),'triangles',list.length,'parts',Math.round(kb)+' KB','size',all[name].size.join(' x '))
}
if(process.argv[1].endsWith('pack.mjs')){
  const [src,out]=process.argv.slice(2),lic=JSON.parse(fs.readFileSync(path.join(src,'..','library.json')));
  const credits=Object.fromEntries(fs.readFileSync(path.join(src,'..','LICENSES.md'),'utf8').split('\n').filter(l=>/^\| [a-z]+\./.test(l)).map(l=>{const c=l.split('|').map(s=>s.trim());return [c[1],{author:c[3],source:c[4],licence:'CC0 1.0'}]}));
  const list=[['sofa','sofa.two-seat',3000,1024],['lounge-chair','chair.lounge-midcentury',4600,1024],['armchair','chair.arm-modern',5000,1024],['ottoman','ottoman.round',2400,1024],['chair','chair.dining',2600,1024],['school-chair','chair.shell-stacking',2400,1024],['coffee-table','table.coffee-round',2200,1024],['side-table','table.coffee-industrial',3600,1024],['plant-tall','plant.floor-tall-lite',9000,1024,'plant.floor-tall'],['plant-low','plant.floor-02-lite',9000,1024,'plant.floor-02'],['plant-small','plant.table-lite',3000,512,'plant.table'],['cabinet','cabinet.wood-modern',4200,1024],['terrace-set','outdoor.table-set',5200,1024],['planter','planter.box-long',2400,1024],['books','decor.books-lite',3600,512,'decor.books']];
  for(const [name,file,max,size,pictures] of list){
    const read=async f=>io.readBinary(new Uint8Array(Buffer.from(fs.readFileSync(path.join(src,f+'.js'),'utf8').match(/["'`]([A-Za-z0-9+/=]{200,})["'`]/)[1],'base64')));
    const doc=await read(file),rich=pictures?await read(pictures):doc;
    await doc.transform(dequantize(),flatten(),join(),weld());
    let total=0;for(const m of doc.getRoot().listMeshes())for(const p of m.listPrimitives())total+=p.getIndices().getCount()/3;
    if(total>max)await doc.transform(simplify({simplifier:MeshoptSimplifier,ratio:max/total,error:.012,lockBorder:false}));
    const parts=[],richMats=rich.getRoot().listMaterials();
    for(const node of doc.getRoot().listNodes()){const mesh=node.getMesh();if(!mesh)continue;const w=node.getWorldMatrix();
      for(const p of mesh.listPrimitives()){
        const A=k=>p.getAttribute(k),pos=A('POSITION'),nor=A('NORMAL'),uv=A('TEXCOORD_0'),n=pos.getCount(),P=new Float32Array(n*3),N=new Float32Array(n*3),U=new Float32Array(n*2),v=[0,0,0];
        for(let i=0;i<n;i++){
          pos.getElement(i,v);for(let c=0;c<3;c++)P[i*3+c]=w[c]*v[0]+w[4+c]*v[1]+w[8+c]*v[2]+w[12+c];
          nor.getElement(i,v);const q=[0,1,2].map(c=>w[c]*v[0]+w[4+c]*v[1]+w[8+c]*v[2]),l=Math.hypot(...q)||1;for(let c=0;c<3;c++)N[i*3+c]=q[c]/l;
          if(uv){const t=[0,0];uv.getElement(i,t);U[i*2]=t[0];U[i*2+1]=t[1]}
        }
        let m=p.getMaterial();const r=richMats.find(x=>x.getName()===m.getName())||m,g=t=>t?Buffer.from(t.getImage()):undefined;
        parts.push({position:P,normal:N,uv:U,index:p.getIndices().getArray(),size,color:g(r.getBaseColorTexture()),bumps:g(r.getNormalTexture()),orm:g(r.getMetallicRoughnessTexture()),cut:m.getAlphaMode()==='OPAQUE'?undefined:(m.getAlphaCutoff()||.5),both:m.getDoubleSided()||undefined,rough:m.getRoughnessFactor(),metal:m.getMetallicFactor()})
      }}
    await writePack(out,name,parts,credits[pictures||file])
  }
}
