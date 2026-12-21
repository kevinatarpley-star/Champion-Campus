// A single original Runway V8. Keep the asset off the critical path on phones.
// See render/pack-v8.cjs for the exact position, normal, UV and tangent layout.
export function engineGeometry(T,bytes){
 const [count,indices]=new Uint32Array(bytes,0,2);
 if(count!==25367||indices!==101472||bytes.byteLength!==8+indices*2+count*20)throw Error('Invalid V8 mesh');
 let offset=8;
 const read=(Type,length)=>{const a=new Type(bytes,offset,length);offset+=a.byteLength;return a};
 const geo=new T.BufferGeometry();
 geo.setIndex(new T.BufferAttribute(read(Uint16Array,indices),1));
 for(const [key,Type,size] of [['position',Int16Array,3],['normal',Int16Array,3],['uv',Uint16Array,2],['tangent',Int8Array,4]]){
   geo.setAttribute(key,new T.BufferAttribute(read(Type,count*size),size,true))
 }
 geo.computeBoundingBox();geo.computeBoundingSphere();
 return geo
}
export function buildEngine(api,refresh){
 const {scene,box,mat,cyl,block,shadow,T,label}=api;
 const x=3.18,z=-10.32;
 const p=new T.Group();p.name='V8 exhibit';p.position.set(x,0,z);scene.add(p);
 const steel=mat(0x19222b,.39,.47),brass=mat(0xb78850,.35,.72);
 const trim=new T.MeshBasicMaterial({color:0xffdfaa});
 const base=api.salonFinishes.granite;
 p.userData.dynamic=true;
 block(p,0,0,1.36,1.36);shadow(p,0,0,2.62,2.62,.7,.025);
 for(const [y,r,h,m] of [[.072,.686,.11,steel],[.14,.654,.026,trim],[.41,.566,.54,steel],[.686,.629,.036,brass],[.74,.67,.074,base],[.783,.595,.012,trim],[.798,.565,.023,steel]])
   cyl(p,0,y,0,r,r,h,m,48);
 for(const s of [-1,1])box(p,.114*s,.881,0,.095,.152,.368,steel);
 shadow(p,0,0,1.2,1.1,.94,.814);
 box(p,0,.469,.576,.774,.283,.085,steel);
 label(p,'V8',0,.514,.621,.234,.107);
 label(p,'CHAMPION UNIVERSITY',0,.409,.621,.592,.054);
 let object,pending,failed=false,rotation=.54;
 const distance=(a,b)=>Math.hypot(a-x,b-z);
 async function load(){
   const loader=new T.TextureLoader();
   const image=async name=>{
     const t=await loader.loadAsync('./exhibits/v8-'+name+'.jpg');
     t.flipY=false;if(name==='paint')t.colorSpace=T.SRGBColorSpace;return t
   };
   const [data,map,metal,normalMap]=await Promise.all([
     fetch('./exhibits/v8.bin').then(r=>{if(!r.ok)throw Error('V8 mesh unavailable');return r.arrayBuffer()}),
     image('paint'),image('metal'),image('normal')
   ]);
   const geo=engineGeometry(T,data);
   const finish=new T.MeshStandardMaterial({map,roughnessMap:metal,metalnessMap:metal,normalMap,
     roughness:.85,metalness:.72,normalScale:new T.Vector2(.77,.77)});
   // Recognizable softbox reflections even on devices without a filtered sky.
   finish.onBeforeCompile=shader=>{
     shader.fragmentShader=shader.fragmentShader.replace('#include <opaque_fragment>',`
       vec3 v8ray=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
       float strip=1.0-smoothstep(.044,.075+.15*roughnessFactor,abs(v8ray.y-.61));
       float edge=1.0-smoothstep(.02,.043+.075*roughnessFactor,abs(v8ray.x+.52));
       outgoingLight+=metalnessFactor*diffuseColor.rgb*(.19+1.37*strip+.83*edge);
       #include <opaque_fragment>`)
   };
   object=new T.Mesh(geo,finish);
   object.scale.setScalar(.445);
   object.position.y=.954-geo.boundingBox.min.y*.445;
   object.rotation.y=rotation;
   object.castShadow=object.receiveShadow=true;p.add(object);
   refresh()
 }
 function ensure(){
   if(!pending&&typeof document.createElementNS==='function'){
     failed=false;
     pending=load().catch(()=>{failed=true;pending=null;refresh()})
   }
   return pending
 }
 return {distance,ensure,
   get failed(){return failed},
   update(pos){
     const d=distance(pos.x,pos.z);
     if(d<7&&pos.y<4&&!failed)ensure();
     if(object)object.visible=d<21&&pos.y<9
   },
   turn(){rotation+=Math.PI/4;if(object)object.rotation.y=rotation;refresh()}
 }
}
