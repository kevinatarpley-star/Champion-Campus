import * as T from './three.module.js';
export function studio(renderer) {
 const scene=new T.Scene(), solids=[], cache=new Map(), textures=new Map(), materials=new Map(), unit=new T.BoxGeometry();
 const mat=(color,roughness=.65,metalness=.06)=>{
   if(color?.isMaterial)return color;
   const key=[color,roughness,metalness].join(':');
   if(!materials.has(key)) materials.set(key,new T.MeshStandardMaterial({color,roughness,metalness}));
   return materials.get(key)
 };
 function mesh(parent,geo,material,x,y,z,rot=0){
   const o=new T.Mesh(geo,mat(material));o.position.set(x,y,z);o.rotation.y=rot;parent.add(o);return o
 }
 function box(p,x,y,z,w,h,d,m,r=0){let o=mesh(p,unit,m,x,y,z,r);o.scale.set(w,h,d);return o}
 function cyl(p,x,y,z,rt,rb,h,m,n=20){
   let radius=Math.max(rt,rb),key='c'+[rt/radius,rb/radius,n].join('_');
   if(!cache.has(key))cache.set(key,new T.CylinderGeometry(rt/radius,rb/radius,1,n));
   let o=mesh(p,cache.get(key),m,x,y,z);o.scale.set(radius,h,radius);return o
 }
 function block(parent,x,z,w,d){
   parent.updateWorldMatrix(true,false);
   let p=new T.Vector3(x,0,z).applyMatrix4(parent.matrixWorld),e=parent.matrixWorld.elements;
   let a=(Math.abs(e[0])*w+Math.abs(e[8])*d)*.5,b=(Math.abs(e[2])*w+Math.abs(e[10])*d)*.5;
   solids.push([p.x-a,p.z-b,p.x+a,p.z+b])
 }
 function texture(w,h,draw){
   let c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d',{willReadFrequently:true}),w,h);
   let t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());return t
 }
 const plane=new T.PlaneGeometry(1,1);
 function label(parent,text,x,y,z,w,h,r=0,opt={}){
   const key=JSON.stringify([text,w/h,opt]);if(!textures.has(key)){
    let ratio=w/h,W=Math.min(2048,Math.max(128,Math.ceil(ratio*112))),H=Math.max(32,Math.round(W/ratio));
    let map=texture(W,H,(c,w,h)=>{
      if(opt.background){c.fillStyle=opt.background;c.fillRect(0,0,w,h)}
      c.font=opt.font||'bold '+Math.round(h*.88)+'px Arial, sans-serif';c.fillStyle=opt.color||'#ffffff';c.textAlign='center';c.textBaseline='middle';
      c.fillText(text,w/2,h*.535,w*.98);
    });
    textures.set(key,new T.MeshBasicMaterial({map,transparent:true,depthWrite:false,toneMapped:false,side:T.FrontSide}));
   }
   let o=mesh(parent,plane,textures.get(key),x,y,z,r);o.scale.set(w,h,1);o.renderOrder=3;return o
 }
 const radial=texture(128,128,c=>{let g=c.createRadialGradient(64,64,0,64,64,64);for(let [r,a] of [[0,1],[.25,.83],[.48,.49],[.72,.19],[1,0]])g.addColorStop(r,'rgba(255,255,255,'+a+')');c.fillStyle=g;c.fillRect(0,0,128,128)});
 function glow(parent,x,y,z,w,h,color=0xffcd91,opacity=.25){
   const key='g'+color+':'+opacity;
   if(!textures.has(key))textures.set(key,new T.SpriteMaterial({map:radial,color,transparent:true,opacity,depthWrite:false,blending:T.AdditiveBlending}));
   let o=new T.Sprite(textures.get(key));o.position.set(x,y,z);o.scale.set(w,h,1);parent.add(o);return o
 }
 // A car has a broad, flat underbody and four separate tire contact patches.
 // Keep the penumbra on the deck even on devices without real-time shadows.
 const footprint=texture(192,320,(c,w,h)=>{
   const buf=c.createImageData(w,h);
   for(let j=0;j<h;j++) for(let i=0;i<w;i++){
     const x=Math.abs((i+.5)/w-.5)*3.62,z=Math.abs((j+.5)/h-.5)*6.35;
     const falloff=(a,b)=>Math.exp(-a*a-b*b);
     const pan=falloff(Math.max(0,x-.64)/.61,Math.max(0,z-1.74)/.77);
     const patch=falloff((x-.813)/.252,(z-1.38)/.364);
     const k=4*(j*w+i);
     buf.data[k]=buf.data[k+1]=buf.data[k+2]=255;
     buf.data[k+3]=Math.round(255*Math.min(1,.885*pan+.32*patch));
   }
   c.putImageData(buf,0,0);
 });
 function shadow(parent,x,z,w,d,opacity=.55,y=.016){
   const vehicle=d>=6.2&&d<7&&w<4;
   const key=(vehicle?'car':'s')+opacity;
   if(!textures.has(key))textures.set(key,new T.MeshBasicMaterial({color:0x040608,map:vehicle?footprint:radial,opacity:vehicle?Math.min(.98,opacity+.18):opacity,transparent:true,depthWrite:false}));
   const o=mesh(parent,plane,textures.get(key),x,y,z);o.rotation.x=-Math.PI/2;o.scale.set(w,d,1);return o
 }
 // Finished pieces with photographed surfaces: furniture, plants and trees (exhibits/props/props.json
 // lists them with their source and licence). A module says where a piece stands. The walk loads
 // the pieces after its first frame (loadProps below), and the offline export writes the places down.
 const placed=[];
 function prop(parent,name,x,y,z,turn=0,scale=1,zone='commons'){
   const g=new T.Group();g.name='Prop '+name;g.position.set(x,y,z);g.rotation.y=turn;g.scale.setScalar(scale);parent.add(g);
   placed.push({name,zone,g});return g
 }
 function batch(root=scene){
   root.updateWorldMatrix(true,true);
   if(root===scene)for(const p of placed)p.at=p.g.matrixWorld.clone();
   const inv=root.matrixWorld.clone().invert(),groups=new Map(),dynamic=[];
   function collect(o){
     if(o!==root&&o.userData.dynamic){dynamic.push(o);return}
     // The campus origin never moves. Keep its matrix and those of fixed
     // scenery from updateWorldMatrix above. A live root owns its entire
     // subtree, including the shadow that changes scale as a lift rises.
     if(root===scene && (o===scene || o.isGroup || (o.isMesh&&!o.isSkinnedMesh&&!o.isInstancedMesh&&!o.morphTargetInfluences))
        && !o.userData.liveInstances)o.matrixAutoUpdate=false;
     if(o.isMesh&&!o.isInstancedMesh&&!o.isSkinnedMesh&&!Array.isArray(o.material)&&o.visible){
       const key=o.geometry.uuid+o.material.uuid+':'+o.renderOrder;
       if(!groups.has(key))groups.set(key,[]);groups.get(key).push(o)
     }
     for(const ch of o.children)collect(ch)
   }
   collect(root);
   for(const a of groups.values()){
     let s=a[0],m=s.material;
     let casts=!m.isShaderMaterial&&!m.transparent&&!m.isMeshBasicMaterial&&m.opacity>.8;
     if(a.length<2){s.castShadow=casts;s.receiveShadow=true;continue}
     const out=new T.InstancedMesh(s.geometry,m,a.length);out.renderOrder=s.renderOrder;
     // The instance buffer holds every local transform. Leave world updates
     // enabled so this identity container still follows a moving parent.
     out.matrixAutoUpdate=false;out.matrixWorldNeedsUpdate=true;
     for(let i=0;i<a.length;i++){out.setMatrixAt(i,new T.Matrix4().multiplyMatrices(inv,a[i].matrixWorld));a[i].removeFromParent()}
     out.castShadow=casts;out.receiveShadow=true;root.add(out);
   }
   for(let d of dynamic)batch(d);
   for(let i=root.children.length-1;i>=0;i--){let e=root.children[i];if(e.isGroup&&!e.children.length&&!e.userData.dynamic)e.removeFromParent()}
 }
 return {T,scene,mat,mesh,box,cyl,block,texture,label,shadow,glow,solids,batch,prop,placed,planted:[]}
}

// Loads the finished pieces, four kinds at a time, and stands every copy of a kind in one draw call for
// each zone. A zone is only drawn while the visitor is near it. On a phone the pictures are halved.
const ZONES={commons:[0,1.5,0,34],hq1:[0,9.8,-42.7,26],hq2:[0,14.5,-42.7,26],c1:[-42.7,9.8,0,26],c2:[0,9.8,42.7,26],c3:[42.7,9.8,0,26],grounds:[0,2,0,75]};
export async function loadProps({T,scene,placed},sets,{coarse=false,refresh=()=>{}}={}){
 const base='./exhibits/props/';
 const answer=await fetch(base+'props.json');if(!answer.ok)throw Error('No list of pieces');
 const list=await answer.json(),pictures=new Map();
 async function picture(file,colour){
   if(!pictures.has(file))pictures.set(file,(async()=>{
     const blob=await (await fetch(base+file)).blob();let image=await createImageBitmap(blob,{premultiplyAlpha:'none'});
     if(coarse&&image.width>512)image=await createImageBitmap(image,{resizeWidth:512,resizeHeight:512,premultiplyAlpha:'none'});
     const t=new T.Texture(image);t.flipY=false;t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=4;if(colour)t.colorSpace=T.SRGBColorSpace;t.needsUpdate=true;return t
   })());
   return pictures.get(file)
 }
 const kinds=[...new Set(placed.map(p=>p.name))];
 const worker=async()=>{for(let name;(name=kinds.shift());){
   const spec=list[name];if(!spec)continue;
   try{
     const data=await (await fetch(base+(spec.bin||name+'.bin'))).arrayBuffer();
     const fit=new T.Matrix4().makeScale(spec.half,spec.half,spec.half).setPosition(...spec.mid);
     for(const part of spec.parts){
       const geo=new T.BufferGeometry(),n=part.v;
       geo.setAttribute('position',new T.InterleavedBufferAttribute(new T.InterleavedBuffer(new Int16Array(data,part.position,n*4),4),3,0,true));
       geo.setAttribute('normal',new T.InterleavedBufferAttribute(new T.InterleavedBuffer(new Int8Array(data,part.normal,n*4),4),3,0,true));
       geo.setAttribute('uv',new T.BufferAttribute(new Float32Array(data,part.uv,n*2),2));
       geo.setIndex(new T.BufferAttribute(part.wide?new Uint32Array(data,part.index,part.i):new Uint16Array(data,part.index,part.i),1));
       const [map,normalMap,orm]=await Promise.all([part.color&&picture(part.color,true),!coarse&&part.bumps&&picture(part.bumps),part.orm&&picture(part.orm)]);
       const m=new T.MeshStandardMaterial({map:map||null,normalMap:normalMap||null,roughnessMap:orm||null,metalnessMap:orm||null,roughness:part.rough??1,metalness:part.metal??(orm?1:0),side:part.both?T.DoubleSide:T.FrontSide,alphaTest:part.cut||0});
       m.name='Prop '+name;
       const byZone=new Map();for(const p of placed)if(p.name===name){if(!byZone.has(p.zone))byZone.set(p.zone,[]);byZone.get(p.zone).push(p.at)}
       for(const [zone,all] of byZone){
         const o=new T.InstancedMesh(geo,m,all.length);all.forEach((at,i)=>o.setMatrixAt(i,new T.Matrix4().multiplyMatrices(at,fit)));
         o.name='Prop '+name+' '+zone;o.castShadow=!coarse;o.receiveShadow=true;o.matrixAutoUpdate=false;o.computeBoundingSphere();o.visible=false;scene.add(o);sets.push({o,zone})
       }
     }
     refresh()
   }catch(e){/* A piece that cannot be fetched is left out. */}
 }};
 await Promise.all([worker(),worker(),worker(),worker()]);return sets
}
export function nearProps(sets,{x,y,z}){
 for(const {o,zone} of sets){const [a,b,c,r]=ZONES[zone];o.visible=Math.hypot(x-a,(y-b)*1.6,z-c)<r+(zone==='commons'||zone==='grounds'?62:26)}
}

// A batch may span the whole site. For a single camera without shadow passes,
// submit only the copies that intersect the frustum. Never change a shared
// geometry or its original transform list. Moving lifts stay in local space.
export function cameraBatches(scene,camera) {
  const batches=[],clip=new T.Matrix4(),local=new T.Matrix4(),frustum=new T.Frustum();
  const matrix=new T.Matrix4(),sphere=new T.Sphere();
  scene.traverse(mesh=>{
    if(mesh.userData.liveInstances||!mesh.isInstancedMesh||mesh.count<5||!mesh.visible||mesh.instanceColor)return;
    const g=mesh.geometry;
    if(!g.boundingSphere)g.computeBoundingSphere();
    const bounds=new Float32Array(4*mesh.count);
    for(let i=0;i<mesh.count;i++){
      mesh.getMatrixAt(i,matrix);
      sphere.copy(g.boundingSphere).applyMatrix4(matrix);
      sphere.center.toArray(bounds,4*i);bounds[i*4+3]=sphere.radius;
    }
    // Keep the original full bound. It must remain valid after turning around.
    mesh.computeBoundingSphere();
    const src=mesh.instanceMatrix.array.slice();
    mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);
    batches.push({mesh,src,bounds,order:new Int32Array(mesh.count).fill(-1)});
  });
  const point=sphere.center;
  return function prepare(lean=false){
    camera.updateMatrixWorld();
    clip.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);
    let parent=null;
    for(const {mesh,src,bounds,order} of batches){
      // batch() emits identity-transform instances under each local root.
      if(parent!==mesh.parent){
        parent=mesh.parent;
        parent.updateWorldMatrix(true,false);
        frustum.setFromProjectionMatrix(local.multiplyMatrices(clip,parent.matrixWorld));
      }
      let used=0,dirty=false;
      for(let j=0;j<bounds.length;j+=4){
        point.fromArray(bounds,j);sphere.radius=bounds[j+3];
        if(!frustum.intersectsSphere(sphere))continue;
        if(lean&&sphere.radius<.8){
          // Test in world space, including the rotated east and west halls.
          point.applyMatrix4(parent.matrixWorld);
          const dist2=point.distanceToSquared(camera.position);
          if(dist2>196&&sphere.radius*sphere.radius<dist2*.000036)continue;
        }
        const i=j/4;
        if(order[used]!==i){
          order[used]=i;dirty=true;
          for(let k=0;k<16;k++)mesh.instanceMatrix.array[used*16+k]=src[i*16+k];
        }
        used++;
      }
      mesh.count=used;mesh.visible=used>0;
      if(dirty)mesh.instanceMatrix.needsUpdate=true;
    }
  }
}
