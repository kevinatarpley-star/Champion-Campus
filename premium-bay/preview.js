import * as T from 'three';
import {GLTFLoader} from './vendor/GLTFLoader.js';
import {MeshoptDecoder} from './vendor/MeshoptDecoder.js';

const mobile=matchMedia('(pointer: coarse)').matches||innerWidth<700;
const canvas=document.querySelector('#scene'),status=document.querySelector('#status'),readout=document.querySelector('#readout');
const params=new URLSearchParams(location.search),proofMode=params.has('proof');
const requestedLod=params.get('lod'),mobileLod=requestedLod==='mobile'||(requestedLod!=='full'&&mobile);
const legacyProbe=params.get('probe')==='legacy';
const legacyPresentation=params.get('presentation')==='legacy';
const composition=params.get('composition')||'close';
const renderer=new T.WebGLRenderer({canvas,antialias:!mobile,powerPreference:'high-performance',preserveDrawingBuffer:proofMode});
renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(Math.min(devicePixelRatio,mobile?1.15:1.55));
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=legacyPresentation?1.08:(composition==='close'?1.38:1.22);renderer.outputColorSpace=T.SRGBColorSpace;
const started=performance.now();
const scene=new T.Scene();scene.background=new T.Color(legacyPresentation?0x111c25:0x09141c);scene.fog=new T.Fog(scene.background,34,72);
const closeComposition=!legacyPresentation&&composition==='close';
const camera=new T.PerspectiveCamera(mobile?(closeComposition?68:82):(closeComposition?54:58),innerWidth/innerHeight,.08,90);camera.position.set(legacyPresentation?-18.92:(closeComposition?(mobileLod?-19.35:-18.55):(mobileLod?-21:-19.7)),legacyPresentation?1.44:(closeComposition?1.48:1.54),legacyPresentation?10.95:(closeComposition?(mobileLod?8.35:7.25):(mobileLod?11.15:9.45)));camera.rotation.order='YXZ';
camera.lookAt(legacyPresentation?-20.9:-21,legacyPresentation?1.75:(closeComposition?1.24:1.42),legacyPresentation?4.24:(closeComposition?1.58:1.72));

const textureLoader=new T.TextureLoader();
const textureStarted=performance.now();
const [blockHeight,floorRough,environmentSource,floorLightMap,wallLightMap]=await Promise.all([
  textureLoader.loadAsync('../mats/block-height.jpg'),
  textureLoader.loadAsync('../mats/floor-rough.jpg'),
  textureLoader.loadAsync(legacyProbe?'../mats/hall-probe.jpg':`./materials/bay-01-reflection${mobileLod?'-mobile':''}.jpg`),
  textureLoader.loadAsync(`./materials/bay-01-floor-lightmap${mobileLod?'-mobile':''}.webp`),
  textureLoader.loadAsync(`./materials/bay-01-wall-lightmap${mobileLod?'-mobile':''}.webp`),
]);
const textureMs=Math.round(performance.now()-textureStarted);
for(const texture of [blockHeight,floorRough]){texture.wrapS=texture.wrapT=T.RepeatWrapping;texture.colorSpace=T.NoColorSpace;texture.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy())}
for(const texture of [floorLightMap,wallLightMap]){texture.colorSpace=T.NoColorSpace;texture.flipY=false;texture.channel=1;texture.anisotropy=Math.min(4,renderer.capabilities.getMaxAnisotropy())}
blockHeight.repeat.set(4,2);floorRough.repeat.set(6,6);
environmentSource.mapping=T.EquirectangularReflectionMapping;environmentSource.colorSpace=T.SRGBColorSpace;
const probeStarted=performance.now(),pmrem=new T.PMREMGenerator(renderer);pmrem.compileEquirectangularShader();
const environmentTarget=pmrem.fromEquirectangular(environmentSource);scene.environment=environmentTarget.texture;scene.environmentIntensity=legacyPresentation?1.08:1.04;
environmentSource.dispose();pmrem.dispose();
const probeMs=Math.round(performance.now()-probeStarted);

if(legacyPresentation){
  scene.add(new T.HemisphereLight(0xc7def1,0x4d4036,1.35));
  const sun=new T.DirectionalLight(0xffd8a8,2.7);sun.position.set(-30,14,12);sun.target.position.set(-20,0,-2);scene.add(sun,sun.target);sun.castShadow=true;sun.shadow.mapSize.set(mobile?1024:1536,mobile?1024:1536);Object.assign(sun.shadow.camera,{left:-15,right:15,top:15,bottom:-15,near:1,far:75});sun.shadow.normalBias=.035;
  for(const [x,z,power] of [[-21,-1.2,65],[-15,-1.2,42],[-21,5.2,32]]){const light=new T.PointLight(0xffe7c5,power,14,2);light.position.set(x,5.7,z);scene.add(light)}
}else{
  scene.add(new T.HemisphereLight(0xc5d9e8,0x40372e,closeComposition?1.74:1.42));
  const daylight=new T.DirectionalLight(0xcfe5f3,2.12);daylight.position.set(-31,12,14);daylight.target.position.set(-21,1.1,1.9);scene.add(daylight,daylight.target);
  const practicals=[[-20.9,5.95,5.0,-20.9,.6,4.2,230],[-20.9,5.95,.6,-20.9,.4,.2,200],[-17.0,5.7,1.0,-18.3,.7,1.0,105]];
  practicals.forEach(([x,y,z,tx,ty,tz,power],index)=>{const light=new T.SpotLight(index===2?0xffd7ac:0xffead2,power,16,.58,.78,1.8);light.position.set(x,y,z);light.target.position.set(tx,ty,tz);light.castShadow=index===0;light.shadow.mapSize.set(mobile?512:1024,mobile?512:1024);light.shadow.bias=-.00025;light.shadow.normalBias=.025;light.shadow.camera.near=.5;light.shadow.camera.far=18;scene.add(light,light.target)});
  const benchFill=new T.PointLight(0xffcf9e,32,9,2);benchFill.position.set(-20.9,2.55,-1.8);scene.add(benchFill);
}

const loader=new GLTFLoader();loader.setMeshoptDecoder(MeshoptDecoder);
const assetStarted=performance.now();
const gltf=await loader.loadAsync(`./assets/garage-a-bay-01${mobileLod?'.mobile':''}.glb`);
const assetLoadMs=Math.round(performance.now()-assetStarted);
const HERO_MATERIALS=new Set(['Chrome','Black_PlasticMetal','White_PlasticMetal','Red_PlasticMetal','Car_Paint','Glass_Red_Distorted','Bolt_Chrome','Mirrors','Undercarriage','Reflector','Headlights','Chrome_Darker','Glass_Orange_Distorted','Headlights_Glass_Distorted_Rear','Bolt_Chrome_Darker','Tires','Tires_Yellow','Window_Glass_Clear']);
const CABIN_MATERIALS=new Set(['Cabin oxblood leather','Cabin stitched piping','Cabin matte dashboard','Cabin brushed aluminum','Cabin walnut trim','Cabin gauge face','Cabin warm instruments','Cabin rear-view mirror']);
const installPlanarUv1=(geometry,projection)=>{if(geometry.attributes.uv1)return;const position=geometry.attributes.position,array=new Float32Array(position.count*2);let aMin=Infinity,aMax=-Infinity,bMin=Infinity,bMax=-Infinity;for(let i=0;i<position.count;i++){const a=projection==='floor'?position.getX(i):-position.getZ(i),b=projection==='floor'?-position.getZ(i):position.getY(i);aMin=Math.min(aMin,a);aMax=Math.max(aMax,a);bMin=Math.min(bMin,b);bMax=Math.max(bMax,b)}for(let i=0;i<position.count;i++){const a=projection==='floor'?position.getX(i):-position.getZ(i),b=projection==='floor'?-position.getZ(i):position.getY(i);array[i*2]=(a-aMin)/Math.max(aMax-aMin,1e-6);array[i*2+1]=(b-bMin)/Math.max(bMax-bMin,1e-6)}geometry.setAttribute('uv1',new T.BufferAttribute(array,2))};
let meshes=0,triangles=0;const heroMeshes=[],heroPresentationMeshes=[];
gltf.scene.traverse(object=>{
  if(!object.isMesh)return;
  meshes++;object.castShadow=true;object.receiveShadow=true;
  const geometry=object.geometry;triangles+=(geometry.index?geometry.index.count:geometry.attributes.position.count)/3;
  const materials=Array.isArray(object.material)?object.material:[object.material];
  if(materials.some(material=>HERO_MATERIALS.has(material?.name)))heroMeshes.push(object);
  if(materials.some(material=>HERO_MATERIALS.has(material?.name)||CABIN_MATERIALS.has(material?.name)))heroPresentationMeshes.push(object);
  for(const material of materials){
    if(!material?.isMeshStandardMaterial)continue;
    if(material.name.startsWith('Champion cinderblock')){material.bumpMap=blockHeight;material.bumpScale=.035;material.roughness=.78}
    if(material.name.startsWith('Shop floor')){material.roughnessMap=floorRough;material.roughness=.62;material.metalness=.04}
    if(material.name==='Premium navy CMU PBR'){material.envMapIntensity=legacyPresentation?.28:.18;material.roughness=.84;if(!legacyPresentation){installPlanarUv1(geometry,'wall');material.lightMap=wallLightMap;material.lightMapIntensity=1.32}}
    if(material.name==='Premium shop floor PBR'){material.envMapIntensity=legacyPresentation?.42:.16;material.roughness=legacyPresentation?.73:.86;material.metalness=0;if(!legacyPresentation){installPlanarUv1(geometry,'floor');material.lightMap=floorLightMap;material.lightMapIntensity=1.18}}
    if(material.name.startsWith('Car paint')){material.roughness=.16;material.metalness=.54;material.envMapIntensity=1.3}
    if(material.name.startsWith('Car glass')){material.transparent=true;material.opacity=.34;material.roughness=.07;material.metalness=.18;material.depthWrite=false}
    if(material.name==='Car_Paint'){material.roughness=legacyPresentation?.17:.2;material.metalness=.46;material.envMapIntensity=legacyPresentation?1.82:1.62;if('clearcoat' in material){material.clearcoat=1;material.clearcoatRoughness=.11}}
    if(material.name.includes('Chrome')){material.roughness=legacyPresentation?.13:.18;material.metalness=.96;material.envMapIntensity=legacyPresentation?1.95:1.72}
    if(material.name.startsWith('Tires')){material.roughness=.88;material.metalness=0;material.envMapIntensity=.35}
    if(material.name==='Baked Bay 01 contact AO'){object.castShadow=false;object.receiveShadow=false;material.transparent=true;material.depthWrite=false;material.polygonOffset=true;material.polygonOffsetFactor=-1;material.polygonOffsetUnits=-1}
    if(material.name==='Window_Glass_Clear'||material.name.startsWith('Headlights')){material.transparent=true;material.opacity=legacyPresentation?.38:(closeComposition?.14:.22);material.color.setHex(closeComposition?0xb8c8cc:0xa9bdc5);material.roughness=legacyPresentation?.045:(closeComposition?.045:.075);material.metalness=0;material.envMapIntensity=legacyPresentation?1.15:(closeComposition?.54:.92);material.depthWrite=false;material.side=T.DoubleSide;if('transmission' in material)material.transmission=mobileLod?(closeComposition?.66:.48):(closeComposition?.78:.62);if('ior' in material)material.ior=1.48;if('thickness' in material)material.thickness=.012}
    if(material.name.startsWith('Cabin ')){material.envMapIntensity=material.name.includes('mirror')?1.15:.36;if(material.name.includes('leather'))material.roughness=.78}
    if(['Black_PlasticMetal','White_PlasticMetal','Red_PlasticMetal','Mirrors'].includes(material.name)){material.roughness=Math.max(material.roughness,.42);material.envMapIntensity=.72}
    if(material.name.startsWith('LED ')){material.emissiveIntensity=legacyPresentation?1:.62}
    if(material.name==='Bay 01 opal practical diffuser'){material.emissiveIntensity=legacyPresentation?1:3.6;material.roughness=.38;material.envMapIntensity=.5}
    if(material.name.includes('alloy')){material.metalness=.92;material.roughness=.17}
    if(material.name.startsWith('Finish d91b2a')){material.metalness=.48;material.roughness=.22}
    material.needsUpdate=true;
  }
});
if(!legacyPresentation){gltf.scene.updateMatrixWorld(true);const heroPivot=new T.Group();heroPivot.name='Front-facing licensed Malibu presentation';heroPivot.position.set(-21,0,1.94);gltf.scene.add(heroPivot);heroPivot.updateMatrixWorld(true);heroPresentationMeshes.forEach(mesh=>heroPivot.attach(mesh));heroPivot.rotation.y=Math.PI;heroPivot.updateMatrixWorld(true);const cabinFill=new T.PointLight(0xffc48f,mobileLod?(closeComposition?9:4):(closeComposition?13:6),closeComposition?3.1:2.2,2);cabinFill.position.set(0,1.02,.06);heroPivot.add(cabinFill)}
scene.add(gltf.scene);

const initMs=Math.round(performance.now()-started);
status.textContent='Preparing the first verified frame…';
readout.textContent=`${Math.round(triangles).toLocaleString()} triangles · ${meshes} meshes · ${assetLoadMs} ms asset · ${probeMs} ms reflection`;
window.previewMetrics={lod:mobileLod?'mobile':'full',probe:legacyProbe?'legacy-hall':'bay-01',presentation:legacyPresentation?'legacy':`front-practical-${composition}`,composition,heroMeshes:heroMeshes.length,triangles:Math.round(triangles),meshes,textureMs,probeMs,assetLoadMs,initMs,firstFrameMs:null,position:()=>camera.position.toArray()};

const keys=new Set(),direction=new T.Vector3(),verticalAxis=new T.Vector3(0,1,0);let pointer=null,lastX=0,lastY=0,last=performance.now();
const keyOf=event=>({ArrowUp:'w',ArrowDown:'s',ArrowLeft:'a',ArrowRight:'d'}[event.key]||event.key.toLowerCase());
addEventListener('keydown',event=>{const key=keyOf(event);if('wasd'.includes(key)){keys.add(key);event.preventDefault()}});addEventListener('keyup',event=>keys.delete(keyOf(event)));addEventListener('blur',()=>keys.clear());
canvas.addEventListener('pointerdown',event=>{pointer=event.pointerId;lastX=event.clientX;lastY=event.clientY;canvas.setPointerCapture(pointer)});
canvas.addEventListener('pointermove',event=>{if(event.pointerId!==pointer)return;camera.rotation.y-=(event.clientX-lastX)*.0035;camera.rotation.x=T.MathUtils.clamp(camera.rotation.x-(event.clientY-lastY)*.0035,-1.2,1.2);lastX=event.clientX;lastY=event.clientY});
for(const name of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(name,event=>{if(event.pointerId===pointer)pointer=null});
document.querySelectorAll('[data-key]').forEach(button=>{button.addEventListener('pointerdown',event=>{button.setPointerCapture(event.pointerId);keys.add(button.dataset.key)});for(const name of ['pointerup','pointercancel','lostpointercapture'])button.addEventListener(name,()=>keys.delete(button.dataset.key))});
addEventListener('resize',()=>{camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight)});
let submittedFrame=false;
function frame(now){const dt=Math.min((now-last)/1000,.05);last=now;direction.set(Number(keys.has('d'))-Number(keys.has('a')),0,Number(keys.has('s'))-Number(keys.has('w')));if(direction.lengthSq()){direction.normalize().applyAxisAngle(verticalAxis,camera.rotation.y);camera.position.addScaledVector(direction,dt*2.7);camera.position.x=T.MathUtils.clamp(camera.position.x,-23.8,-12.2);camera.position.z=T.MathUtils.clamp(camera.position.z,-8.5,mobileLod?11.4:11.2)}renderer.render(scene,camera);if(!submittedFrame){submittedFrame=true;requestAnimationFrame(()=>{const firstFrameMs=Math.round(performance.now()-started);window.previewMetrics.firstFrameMs=firstFrameMs;readout.textContent=`${Math.round(triangles).toLocaleString()} triangles · ${meshes} meshes · ${firstFrameMs} ms first frame · ${mobileLod?'mobile':'full'} LOD`;status.textContent='Premium Bay 01 prototype ready';document.body.dataset.ready='true';document.body.dataset.lod=mobileLod?'mobile':'full';document.body.dataset.probe=legacyProbe?'legacy-hall':'bay-01';document.body.dataset.presentation=legacyPresentation?'legacy':`front-practical-${composition}`;if(proofMode){const proof=document.createElement('img');proof.id='render-proof';proof.alt='Captured first frame from the interactive premium bay renderer';proof.style.cssText='position:fixed;inset:0;width:100%;height:100%;object-fit:cover;z-index:1';proof.src=canvas.toDataURL('image/jpeg',.92);document.body.prepend(proof);document.body.dataset.proof='captured'}})}requestAnimationFrame(frame)}requestAnimationFrame(frame);
