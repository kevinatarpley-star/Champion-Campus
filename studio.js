import * as T from './three.module.js';
export function studio(renderer) {
 const scene=new T.Scene(), solids=[], cache=new Map(), textures=new Map(), materials=new Map(), unit=new T.BoxGeometry();
 // Every corner of a box says so (aPiece 1), the side of a cylinder says 2, its ends say how wide they are (below zero).
 // light.js rounds the edges by that: nothing real has an edge like a razor.
 const marks=(geo,f)=>{const n=geo.attributes.position.count,a=new Float32Array(n);for(let i=0;i<n;i++)a[i]=f(i);geo.setAttribute('aPiece',new T.BufferAttribute(a,1));return geo};marks(unit,()=>1);
 const mat=(color,roughness=.65,metalness=.06)=>{
   if(color?.isMaterial)return color;
   const key=[color,roughness,metalness].join(':');
   if(!materials.has(key)){const m=new T.MeshStandardMaterial({color,roughness,metalness});m.defines.PIECE='';materials.set(key,m)}
   return materials.get(key)
 };
 // The skin of a building: light.js draws the joints between its sheets on every box longer than 3.6 m.
 const clad=m=>{m.defines.CLAD='';return m};
 function mesh(parent,geo,material,x,y,z,rot=0){
   const o=new T.Mesh(geo,mat(material));o.position.set(x,y,z);o.rotation.y=rot;parent.add(o);return o
 }
 function box(p,x,y,z,w,h,d,m,r=0){let o=mesh(p,unit,m,x,y,z,r);o.scale.set(w,h,d);return o}
 function cyl(p,x,y,z,rt,rb,h,m,n=20){
   // Round things stay round from arm's length.
   let radius=Math.max(rt,rb);n=Math.max(n,radius>.14?40:radius>.06?24:n);let key='c'+[rt/radius,rb/radius,n].join('_');
   if(!cache.has(key)){const geo=new T.CylinderGeometry(rt/radius,rb/radius,1,n),up=geo.attributes.normal;cache.set(key,marks(geo,i=>up.getY(i)>.999?-rt/radius:up.getY(i)<-.999?-rb/radius:2))}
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
 // Signs share a few sheets: one picture and one paint for some twenty of them.
 const lettering=map=>new T.MeshBasicMaterial({map,transparent:true,depthWrite:false,toneMapped:false,side:T.FrontSide}),shapes=new Map(),rows=[];let sheet=null;
 function label(parent,text,x,y,z,w,h,r=0,opt={}){
   const key=JSON.stringify([text,w/h,opt]);if(!textures.has(key)){
    let ratio=w/h,W=Math.min(2048,Math.max(128,Math.ceil(ratio*112))),H=Math.max(32,Math.round(W/ratio));
    const write=(c,w,h)=>{
      if(opt.background){c.fillStyle=opt.background;c.fillRect(0,0,w,h)}
      c.font=opt.font||'bold '+Math.round(h*.88)+'px Arial, sans-serif';c.fillStyle=opt.color||'#ffffff';c.textAlign='center';c.textBaseline='middle';
      c.fillText(text,w/2,h*.535,w*.98);
    };
    if(H<=112&&!opt.background){
      // Rows of 128 dots on sheets of 2048 by 1024; a sign goes into the first row with room for it.
      W=Math.min(W,2032);let row=rows.find(r=>r.x+W+16<=2048);
      if(!row){if(!sheet||sheet.n===8){const map=texture(2048,1024,()=>{});sheet={map,n:0,m:lettering(map)}}row={sheet,y:sheet.n++*128+8,x:8};rows.push(row)}
      const {map,m}=row.sheet,X=row.x,Y=row.y,c=map.image.getContext('2d'),g=plane.clone(),uv=g.attributes.uv;row.x+=W+16;
      c.save();c.translate(X,Y);write(c,W,H);c.restore();map.needsUpdate=true;
      for(let i=0;i<uv.count;i++)uv.setXY(i,(X+uv.getX(i)*W)/2048,1-(Y+(1-uv.getY(i))*H)/1024);
      textures.set(key,m);shapes.set(key,g)
    }else textures.set(key,lettering(texture(W,H,write)));
   }
   let o=mesh(parent,shapes.get(key)||plane,textures.get(key),x,y,z,r);o.scale.set(w,h,1);o.renderOrder=3;return o
 }
 const radial=texture(128,128,c=>{let g=c.createRadialGradient(64,64,0,64,64,64);for(let [r,a] of [[0,1],[.25,.83],[.48,.49],[.72,.19],[1,0]])g.addColorStop(r,'rgba(255,255,255,'+a+')');c.fillStyle=g;c.fillRect(0,0,128,128)});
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
 // What a long flat thing under a lamp leaves on the floor: dark all the way along it, with a soft rim.
 let soft=null;const board=()=>soft||=texture(128,128,(c,w,h)=>{
   const d=c.createImageData(w,h),f=v=>{const t=Math.min(1,Math.max(0,(1-Math.abs(v))/.42));return t*t*(3-2*t)};
   for(let j=0;j<h;j++)for(let i=0;i<w;i++)d.data.set([255,255,255,255*f((i+.5)/w*2-1)*f((j+.5)/h*2-1)],4*(j*w+i));c.putImageData(d,0,0)
 });
 function shadow(parent,x,z,w,d,opacity=.55,y=.016,long=false){
   const vehicle=d>=6.2&&d<7&&w<4;
   const key=(long?'long':vehicle?'car':'s')+opacity;
   if(!textures.has(key))textures.set(key,new T.MeshBasicMaterial({color:0x040608,map:long?board():vehicle?footprint:radial,opacity:.4*(vehicle?Math.min(.98,opacity+.18):opacity),transparent:true,depthWrite:false}));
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
     // userData.flat marks a thin sheet on a floor or a roof: it takes shadows and casts none, or it would stripe itself.
     let casts=!m.isShaderMaterial&&!m.transparent&&!m.isMeshBasicMaterial&&m.opacity>.8&&!m.userData.flat;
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
 // Kev's own logo, from his file. Signs show that picture and nothing drawn by hand.
 // stamp() puts it on a finished sign texture, centre x,y and height h in the sign's own pixels.
 // plate() hangs it on a wall by itself. An offline export hands the picture over as crestImage.
 const crestReady=globalThis.crestImage?Promise.resolve(globalThis.crestImage):typeof Image==='undefined'?Promise.resolve(null)
   :new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>r(null);i.src='./brand/crest.webp'});
 function stamp(map,x,y,h){
   const put=i=>{if(!i)return;const w=h*i.width/i.height;map.image.getContext('2d').drawImage(i,x-w/2,y-h/2,w,h);map.needsUpdate=true;out.redraw?.()};
   if(globalThis.crestImage)put(globalThis.crestImage);else crestReady.then(put);return map
 }
 // A picture out of mats/ on a texture. The drawing stands in until it has loaded. An offline export hands
 // the pictures over as campusPictures.
 function picture(file,w,h,draw){
   const map=texture(w,h,draw),put=i=>{if(!i)return;map.image.getContext('2d').drawImage(i,0,0,w,h);map.needsUpdate=true;out.redraw?.()};
   if(globalThis.campusPictures?.[file])put(globalThis.campusPictures[file]);else if(typeof Image!=='undefined'){const i=new Image();i.onload=()=>put(i);i.src='./mats/'+file}
   return map
 }
 let plateMaterial;
 function plate(parent,x,y,z,h,r=0){
   plateMaterial||=new T.MeshBasicMaterial({map:stamp(texture(639,700,()=>{}),319.5,350,700),transparent:true,depthWrite:false,toneMapped:false});
   const o=mesh(parent,plane,plateMaterial,x,y,z,r);o.scale.set(h*639/700,h,1);o.renderOrder=3;return o
 }
 const out={T,scene,mat,clad,mesh,box,cyl,block,texture,label,shadow,solids,batch,prop,placed,wood:[],share:{},stamp,plate,picture,crestReady};
 return out
}

// Loads the finished pieces, four kinds at a time, and stands every copy of a kind in one draw call for
// each zone. A zone is only drawn while the visitor is near it. On a phone the pictures are halved.
const ZONES={commons:[0,1.5,0,34],hq1:[0,9.8,-42.7,26],hq2:[0,14.5,-42.7,26],c1:[-42.7,9.8,0,26],c2:[0,9.8,42.7,26],c3:[42.7,9.8,0,26],grounds:[0,2,0,75],
 // Trees farther out than the sun's shadow map reaches. They always show, and cast no worked-out shadow.
 outer:[0,0,0,1e5,true],
 // Two places of their own, far from the Commons: x, z, and how near a visitor on foot has to be. From the air they always show.
 strip:[-140,0,250,270,true],trail:[250,0,293,215,true]};
export async function loadProps({T,scene,placed,wood=[]},sets,{coarse=false,refresh=()=>{}}={}){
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
 // The lighter twin for far away: a shorter index list over the same points. A tree keeps every
 // third leaf and grows it, so the crown stays full, and every ninth when it is only a dot of colour.
 function light(geo,data,part,thin=1){
   const far=part.far&&(part.far.leaf?{leaf:part.far.leaf*thin,grow:part.far.grow*(thin>1?1.72:1)}:part.far),out=new T.BufferGeometry();if(!far)return null;
   for(const k of ['normal','uv'])out.setAttribute(k,geo.getAttribute(k));
   if(!far.leaf){
     out.setAttribute('position',geo.getAttribute('position'));
     out.setIndex(new T.BufferAttribute(part.wide?new Uint32Array(data,far.index,far.i):new Uint16Array(data,far.index,far.i),1));return out
   }
   const from=new Int16Array(data,part.position,part.v*4),to=from.slice(),index=[];
   for(let leaf=0;leaf<part.v;leaf+=8*far.leaf){
     for(let c=0;c<3;c++){let mid=0;for(let i=0;i<8;i++)mid+=from[(leaf+i)*4+c]/8;for(let i=0;i<8;i++){const at=(leaf+i)*4+c;to[at]=Math.max(-32767,Math.min(32767,mid+(from[at]-mid)*far.grow))}}
     for(const q of [leaf,leaf+4])index.push(q,q+1,q+2,q,q+2,q+3)
   }
   out.setAttribute('position',new T.InterleavedBufferAttribute(new T.InterleavedBuffer(to,4),3,0,true));
   out.setIndex(new T.BufferAttribute(part.v>65535?new Uint32Array(index):new Uint16Array(index),1));return out
 }
 // Pictures of the modelled trees on standing cards, two crossed and one lying in the crown: the woods on the
 // hills, and every single tree from the distance where a picture of it cannot be told from the tree.
 let cards=null;
 try{
   const spec=await (await fetch(base+'cards.json')).json(),map=await picture(spec.picture,true);cards={spec,material:cardMaterial(T,map)};
   if(wood.length){
     raise(T,scene,cards,wood);
     // The drawn belt of trees stood in until now.
     scene.traverse(o=>{if(/^Tree (line|crowns)/.test(o.material?.name||''))o.visible=false});refresh()
   }
 }catch(e){/* Without the pictures the drawn belt stays. */}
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
       // Small copies of a leaf picture lose their edges, so far crowns thinned out to bare sticks.
       // Leaf cover is given back in step with how far the picture has been shrunk.
       if(part.cut)m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <alphatest_fragment>',
         '#ifdef USE_MAP\n{vec2 px=vMapUv*vec2(textureSize(map,0)),a=dFdx(px),b=dFdy(px);diffuseColor.a*=1.+.32*max(0.,.5*log2(max(max(dot(a,a),dot(b,b)),1e-6)));}\n#endif\n#include <alphatest_fragment>')};
       // A crown is a cloud of leaves, not a pile of cards. It hangs in clumps: a leaf sits darker the deeper it hangs
       // in the crown and the more leaves there are between it and the sun. Checked against traced pictures of the same trees.
       if(part.far?.leaf){const cover=m.onBeforeCompile;m.customProgramCacheKey=()=>'crown'+(part.tint===undefined);m.envMapIntensity=.3;m.roughness=1;m.color.setHex(part.tint??0xfff2c4);m.defines.CROWN=part.tint===undefined?'.12':'.40';m.onBeforeCompile=s=>{
         cover(s);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying float vDeep;\n'+clumps)
           .replace('#include <beginnormal_vertex>','vec3 objectNormal=normalize(position+vec3(0.,.35,0.));vDeep=smoothstep(.15,.95,length(position*vec3(1.,.9,1.)))*clumped(position);');
         s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying float vDeep;')
           .replace('#include <normal_fragment_begin>','float faceDirection=1.;vec3 crownN=normalize(vNormal),leafN=normalize(cross(dFdx(vViewPosition),dFdy(vViewPosition)));if(dot(leafN,crownN)<0.)leafN=-leafN;vec3 normal=normalize(crownN*'+(part.tint===undefined?'.32+leafN*.92':'.80+leafN*.34')+'+directionalLights[0].direction*'+(part.tint===undefined?'.0':'.12')+');vec3 nonPerturbedNormal=normal;')
           .replace('#include <lights_fragment_end>','#include <lights_fragment_end>\nreflectedLight.directSpecular*=.12;reflectedLight.indirectSpecular*=.12;reflectedLight.directDiffuse*=vec3('+(part.tint===undefined?'.54,.62,.24':'.88,.75,.82')+');reflectedLight.indirectDiffuse*=vec3('+(part.tint===undefined?'.50,.60,.34':'.98,.85,.94')+')*(.34+.66*vDeep);')
           .replace('#include <color_fragment>','#include <color_fragment>\ndiffuseColor.rgb*=mix('+(part.tint===undefined?'.34':'.48')+',1.10,vDeep);')
       }}
       const card=spec.parts.some(q=>q.far?.leaf)&&cards?.spec.kinds[name],twin=light(geo,data,part),speck=part.far?.leaf&&!card?light(geo,data,part,3):twin,byZone=new Map();for(const p of placed)if(p.name===name){if(!byZone.has(p.zone))byZone.set(p.zone,[]);byZone.get(p.zone).push(p.at)}
       for(const [zone,all] of byZone)sets.push(stand(T,scene,{name,zone,shapes:[geo,twin,speck],m,fit,all,half:spec.half,open:zone==='commons'||zone==='grounds',coarse,until:card?spec.half*12:1e9}))
     }
     if(cards?.spec.kinds[name]&&spec.parts.some(q=>q.far?.leaf)){const byZone=new Map();for(const p of placed)if(p.name===name){if(!byZone.has(p.zone))byZone.set(p.zone,[]);byZone.get(p.zone).push(p.at)}
       for(const [zone,all] of byZone)sets.push(stand(T,scene,{name,zone,shapes:[cardShape(T,cards.spec,name)],m:cards.material,fit:new T.Matrix4(),all,half:spec.half,size:cards.spec.kinds[name].high*.62,open:false,coarse,from:spec.half*12}))}
     refresh()
   }catch(e){/* A piece that cannot be fetched is left out. */}
 }};
 await Promise.all([worker(),worker(),worker(),worker()]);return sets
}
// Every copy of one part in one zone, in up to three weights: the full shape near by, its lighter twin, and
// the lightest far away. Out of doors the sun's shadow pass draws every copy with the full shape, so a tree
// behind the visitor keeps its shadow.
function stand(T,scene,{name,zone,shapes,m,fit,all,half,open,coarse,until=1e9,from=0,size=1.6}){
 const n=all.length,places=new Float32Array(n*16),middle=new Float32Array(n*4),one=new T.Matrix4(),at=new T.Vector3();
 all.forEach((w,i)=>{one.multiplyMatrices(w,fit).toArray(places,i*16);at.setFromMatrixPosition(one).toArray(middle,i*4);middle[i*4+3]=one.getMaxScaleOnAxis()*size});
 const near=Math.max(11,half*5.2),kinds=shapes[1]?shapes[2]===shapes[1]?shapes.slice(0,2):shapes:shapes.slice(0,1);
 const weights=kinds.map((g,k)=>{
   const o=new T.InstancedMesh(g,m,n);o.instanceMatrix.array.set(places);o.instanceMatrix.setUsage(T.DynamicDrawUsage);
   o.name='Prop '+name+' '+zone;o.castShadow=false;o.receiveShadow=true;o.matrixAutoUpdate=false;o.computeBoundingSphere();o.userData.liveInstances=true;o.visible=false;
   const w={o,seen:0,order:new Int32Array(n).fill(-1),to:k===kinds.length-1?until:near*(k?2.3:1)};
   o.onBeforeRender=()=>{o.count=w.seen};scene.add(o);return w
 });
 // What throws the shadow: near the visitor the full shape of furniture and the light twin of a tree, farther off
 // the lightest there is. These copies are drawn in the shadow pictures alone (light.js says which of them).
 const tree=half>1.6,indoor=!/^(commons|grounds|outer|strip|trail)$/.test(zone);
 const shades=from?[]:[false,true].filter(wide=>!wide||!indoor).map(wide=>{
   const o=new T.InstancedMesh(kinds[wide?kinds.length-1:tree||coarse?Math.min(1,kinds.length-1):0],m,n),s={o,n,wide,places,count:0,reach:tree?22:6,d:new Float32Array(n),order:Array.from({length:n},(_,i)=>i)};
   o.name='Shade '+name+' '+zone;o.castShadow=true;o.receiveShadow=false;o.frustumCulled=false;o.matrixAutoUpdate=false;o.userData.liveInstances=true;o.instanceMatrix.setUsage(T.DynamicDrawUsage);
   o.onBeforeShadow=(r,q,camera,light)=>{o.count=(light.right>60)===wide?s.count:0};o.onBeforeRender=()=>{o.count=0};scene.add(o);return s
 });
 return {name,zone,n,places,middle,weights,from,shades,o:weights[0].o}
}
// One tree as three cards out of the sheet of pictures, trunk at the origin.
function cardShape(T,{cols,rows,kinds},name){
 const {high,span,top,cells}=kinds[name],P=[],N=[],U=[],I=[],cy=high/2;
 cells.forEach((cell,k)=>{
   const x0=(cell%cols)/cols,y0=Math.floor(cell/cols)/rows,at=P.length/3;
   for(const [u,v] of [[0,0],[1,0],[1,1],[0,1]]){
     const a=u-.5,c=v-.5,p=k===0?[a*span,cy+c*span,0]:k===1?[0,cy+c*span,-a*span]:[a*top,high*.6,-c*top];
     // Lit as one round crown, whichever card it is.
     const n=[p[0],(p[1]-high*.45)*.8+high*.22,p[2]],l=Math.hypot(...n)||1;P.push(...p);N.push(n[0]/l,n[1]/l,n[2]/l);U.push(x0+(.004+.992*u)/cols,y0+(.004+.992*(1-v))/rows)
   }
   I.push(at,at+1,at+2,at,at+2,at+3)
 });
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('normal',new T.Float32BufferAttribute(N,3));g.setAttribute('uv',new T.Float32BufferAttribute(U,2));g.setIndex(I);return g
}
// How much light reaches a leaf through the clumps between it and the sun: soft lumps about half a metre wide, and
// what hangs a step nearer to the sun (SUN in atmosphere.js) shades it. Worked out at the corners of a leaf.
const clumps=`
float lump(vec3 p){p=fract(p*.3183099+.1)*17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float lumps(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 return mix(mix(mix(lump(i),lump(i+vec3(1,0,0)),f.x),mix(lump(i+vec3(0,1,0)),lump(i+vec3(1,1,0)),f.x),f.y),mix(mix(lump(i+vec3(0,0,1)),lump(i+vec3(1,0,1)),f.x),mix(lump(i+vec3(0,1,1)),lump(i+vec3(1,1,1)),f.x),f.y),f.z);}
float clumped(vec3 p){
 vec3 up=vec3(0.,1.,0.);
 #ifdef USE_INSTANCING
 up=normalize(transpose(mat3(instanceMatrix))*vec3(-.610,.702,-.366));
 #endif
 return .22+.78*smoothstep(.62,.34,lumps(p*5.5+up*.75));
}`;
function cardMaterial(T,map){
 map.wrapS=map.wrapT=T.ClampToEdgeWrapping;map.needsUpdate=true;
 const m=new T.MeshStandardMaterial({map,alphaTest:.42,side:T.DoubleSide,roughness:1,metalness:0,envMapIntensity:.3});m.name='Tree cards';m.customProgramCacheKey=()=>'tree cards';
 m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader
   .replace('#include <normal_fragment_begin>','float faceDirection=1.;vec3 normal=normalize(vNormal);vec3 nonPerturbedNormal=normal;')
   .replace('#include <lights_fragment_end>','#include <lights_fragment_end>\nreflectedLight.directSpecular*=.12;reflectedLight.indirectSpecular*=.12;{float leafy=smoothstep(0.,.03,diffuseColor.g-max(diffuseColor.r*.92,diffuseColor.b));reflectedLight.directDiffuse*=mix(vec3(.60,.50,.56),vec3(.26,.33,.14),leafy);reflectedLight.indirectDiffuse*=mix(vec3(.85,.74,.82),vec3(.42,.52,.27),leafy);}')
   .replace('#include <alphatest_fragment>','{vec3 flat_=normalize(cross(dFdx(vViewPosition),dFdy(vViewPosition)));if(abs(dot(flat_,normalize(vViewPosition)))<.17)discard;}\ndiffuseColor.rgb*=mix(.60,1.,smoothstep(.40,1.,diffuseColor.a));\n{vec2 px=vMapUv*vec2(textureSize(map,0)),a=dFdx(px),b=dFdy(px);diffuseColor.a*=1.+.30*max(0.,.5*log2(max(max(dot(a,a),dot(b,b)),1e-6)));}\n#include <alphatest_fragment>')};
 return m
}
// The woods: [kind, x, y, z, size, turn, light, warmth] for every tree. Every block of 240 m is one piece, so
// a phone draws only the blocks in front of the visitor.
function raise(T,scene,{spec,material},wood){
 const shapes={},blocks=new Map();
 for(const name in spec.kinds){const g=cardShape(T,spec,name);shapes[name]={P:g.attributes.position.array,N:g.attributes.normal.array,U:g.attributes.uv.array,I:g.index.array}}
 for(const w of wood){if(!shapes[w[0]])continue;const key=Math.floor(w[1]/240)+','+Math.floor(w[3]/240);if(!blocks.has(key))blocks.set(key,[]);blocks.get(key).push(w)}
 const paint=material.clone();paint.onBeforeCompile=material.onBeforeCompile;paint.customProgramCacheKey=material.customProgramCacheKey;paint.name='Woods';paint.vertexColors=true;paint.color.setScalar(255/200);
 for(const all of blocks.values()){
   const n=all.length*12,P=new Float32Array(n*3),N=new Int8Array(n*4),U=new Float32Array(n*2),C=new Uint8Array(n*4),I=n>65535?new Uint32Array(all.length*18):new Uint16Array(all.length*18);
   all.forEach(([kind,x,y,z,s,turn,light,warm],i)=>{
     const g=shapes[kind],c=Math.cos(turn),d=Math.sin(turn),tone=[light*(1+warm*.16),light,light*(1-warm*.22)];
     for(let k=0;k<12;k++){
       const v=i*12+k,px=g.P[k*3],pz=g.P[k*3+2],nx=g.N[k*3],nz=g.N[k*3+2];
       P[v*3]=x+s*(c*px+d*pz);P[v*3+1]=y+s*g.P[k*3+1];P[v*3+2]=z+s*(c*pz-d*px);
       N[v*4]=127*(c*nx+d*nz);N[v*4+1]=127*g.N[k*3+1];N[v*4+2]=127*(c*nz-d*nx);
       U[v*2]=g.U[k*2];U[v*2+1]=g.U[k*2+1];for(let q=0;q<3;q++)C[v*4+q]=Math.min(255,200*tone[q]);C[v*4+3]=255
     }
     for(let k=0;k<18;k++)I[i*18+k]=i*12+g.I[k]
   });
   const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('normal',new T.BufferAttribute(N,4,true));g.setAttribute('uv',new T.BufferAttribute(U,2));g.setAttribute('color',new T.BufferAttribute(C,4,true));g.setIndex(new T.BufferAttribute(I,1));g.computeBoundingSphere();
   const o=new T.Mesh(g,paint);o.name='Woods';o.userData.liveInstances=true;o.castShadow=false;o.receiveShadow=false;o.matrixAutoUpdate=false;scene.add(o)
 }
}
let view=null;
// Under the four halls a floor hides the rooms above. Everywhere else a room shows from near by. What stands
// outdoors shows from anywhere, until it is only a few dots tall.
const below=(x,y,z)=>{const a=Math.max(Math.abs(x),Math.abs(z)),b=Math.min(Math.abs(x),Math.abs(z));return y<6&&a>31.8&&a<54&&b<24.5};
// True when copies changed places: three.js skips their upload in a frame that follows a shadow pass, so the
// caller draws once more. Without that a visitor who jumped to a stop saw empty planters until he moved.
export function nearProps(sets,camera){
 if(!sets.length)return false;let moved=false;
 view||={frustum:new T.Frustum(),clip:new T.Matrix4(),ball:new T.Sphere()};
 const {x,y,z}=camera.position,{frustum,clip,ball}=view,hidden=below(x,y,z),roofed=y<18&&below(x,0,z);
 camera.updateMatrixWorld();frustum.setFromProjectionMatrix(clip.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));
 for(const s of sets){
   const [a,b,c,r,lone]=ZONES[s.zone],open=s.zone==='commons'||s.zone==='grounds';
   const shown=lone?y>30||Math.hypot(x-a,z-c)<r:!(hidden&&!open)&&Math.hypot(x-a,(y-b)*1.6,z-c)<r+(open?900:26);
   for(const w of s.weights){w.seen=0;w.moved=false}
   // Under a roof the walls hide nearly all of the grounds: only the trees near by are drawn.
   const small=roofed&&s.zone==='outer'?.045:.0045;
   const put=(w,to,i)=>{if(w.order[to]!==i){w.order[to]=i;w.moved=true;w.o.instanceMatrix.array.set(s.places.subarray(i*16,i*16+16),to*16)}};
   if(shown)for(let i=0;i<s.n;i++){
     const j=i*4;ball.center.fromArray(s.middle,j);ball.radius=s.middle[j+3];
     const dist=Math.hypot(s.middle[j]-x,s.middle[j+1]-y,s.middle[j+2]-z),seen=ball.radius>dist*small&&frustum.intersectsSphere(ball);
     const w=seen&&dist>s.from?s.weights.find(w=>dist<=w.to):null;
     if(w)put(w,w.seen++,i)
   }
   for(const w of s.weights){w.o.visible=shown&&w.seen>0;if(w.moved){w.o.instanceMatrix.needsUpdate=true;moved=true}}
 }
 return moved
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
