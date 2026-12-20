import * as T from 'three';
import {Reflector} from 'three/addons/objects/Reflector.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const mobile = matchMedia('(pointer: coarse)').matches || innerWidth < 650;
const scene=new T.Scene(); scene.background=new T.Color(0x8f9c99);
scene.fog=new T.Fog(0x101923,48,100);
const camera=new T.PerspectiveCamera(mobile?86:65,innerWidth/innerHeight,.08,120);camera.rotation.order='YXZ';
let renderer;
try{renderer=new T.WebGLRenderer({antialias:!mobile,powerPreference:'high-performance'});}
catch(e){document.getElementById('status').textContent='3D rendering could not start on this device.';throw e;}
renderer.setSize(innerWidth,innerHeight);renderer.setPixelRatio(Math.min(devicePixelRatio,mobile?1.35:1.6));renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=.97;document.body.prepend(renderer.domElement);
const pmrem=new T.PMREMGenerator(renderer);const env=new RoomEnvironment();scene.environment=pmrem.fromScene(env,.08).texture;env.dispose();pmrem.dispose();scene.environmentIntensity=.43;
const mat=(color,roughness=.6,metalness=0,more={})=>new T.MeshStandardMaterial({color,roughness,metalness,...more});
const navy=mat(0x132432,.78),dark=mat(0x0d141a,.86),red=mat(0x800000,.35,.45),redLight=mat(0x922331,.34,.42),white=mat(0xe7e7e2,.6),steel=mat(0x8e959b,.28,.86),black=mat(0x1b2024,.53,.35),rubber=mat(0x111214,.94),wood=mat(0x776049,.53),glass=mat(0x90a9b5,.12,.28,{transparent:true,opacity:.19,depthWrite:false}),lamp=mat(0xffffff,.25,0,{emissive:0xfff1d5,emissiveIntensity:2.7}),warm=mat(0xffdfae,.27,0,{emissive:0xffad5c,emissiveIntensity:4});
const boxes=new Map();const unitBox=new T.BoxGeometry(1,1,1);
function box(w,h,d,x,y,z,m,ry=0,shadow=true){const key=m.uuid;let g=boxes.get(key);if(!g){g={m,items:[]};boxes.set(key,g)}g.items.push({w,h,d,x,y,z,ry,shadow});}
function mesh(geo,m,x,y,z,rx=0,ry=0,rz=0,parent=scene){const obj=new T.Mesh(geo,m);obj.position.set(x,y,z);obj.rotation.set(rx,ry,rz);obj.castShadow=true;obj.receiveShadow=true;parent.add(obj);return obj;}
function cyl(r1,r2,h,x,y,z,m,rx=0,ry=0,rz=0,n=24){return mesh(new T.CylinderGeometry(r1,r2,h,n),m,x,y,z,rx,ry,rz);}
const colliders=[];function solid(x1,x2,z1,z2){colliders.push([x1,x2,z1,z2]);}
let seed=12345;const rnd=()=>((seed=Math.imul(1664525,seed)+1013904223|0)>>>0)/4294967296;
function texture(w,h,draw,repeatX=1,repeatY=1){const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);const tex=new T.CanvasTexture(c);tex.colorSpace=T.SRGBColorSpace;tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.repeat.set(repeatX,repeatY);tex.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());return tex;}
const concrete=texture(1024,1024,(c,w,h)=>{c.fillStyle='#8b8983';c.fillRect(0,0,w,h);for(let i=0;i<1250;i++){let x=rnd()*w,y=rnd()*h,r=7+rnd()*55;let g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,rnd()>.5?'rgba(255,255,255,.035)':'rgba(0,0,0,.047)');g.addColorStop(1,'rgba(0,0,0,0)');c.fillStyle=g;c.fillRect(x-r,y-r,r*2,r*2)}for(let i=0;i<22000;i++){const a=rnd()*.11;c.fillStyle=rnd()>.5?'rgba(255,255,255,'+a+')':'rgba(0,0,0,'+a+')';c.fillRect(rnd()*w,rnd()*h,.4+rnd()*1.8,.3+rnd()*1.4)}},6,5);
const masonry=texture(1024,512,(c,w,h)=>{c.fillStyle='#14212b';c.fillRect(0,0,w,h);for(let row=0;row<4;row++){for(let col=-1;col<4;col++){let x=col*256+(row%2)*128;let y=row*128;let v=22+Math.floor(rnd()*12);c.fillStyle='rgb('+v+','+(v+8)+','+(v+14)+')';c.fillRect(x+2,y+2,252,124);c.fillStyle='#35434a';c.fillRect(x+2,y+2,252,1);c.fillRect(x+2,y+2,1,124);c.fillStyle='#0e171d';c.fillRect(x+2,y+125,252,2);c.fillRect(x+254,y+2,2,124);}}for(let i=0;i<35000;i++){c.fillStyle=rnd()>.5?'rgba(175,184,190,.055)':'rgba(0,0,0,.075)';c.fillRect(rnd()*w,rnd()*h,1+rnd()*2,1+rnd()*2)}},1,1);
function masonryMat(w,h){const m=masonry.clone();m.repeat.set(w/2.0,h/1.0);m.needsUpdate=true;return mat(0xd0d5db,.83,0,{map:m,bumpMap:m,bumpScale:.012})}
function wall(w,h,d,x,y,z,rot=0){const m=masonryMat(w,h);mesh(new T.BoxGeometry(w,h,d),m,x,y,z,0,rot,0);}
const roof=mat(0x161c21,.88),door=mat(0x565954,.6,.25),beam=mat(0x490d15,.49,.38),frame=mat(0x151c23,.42,.45);
const floorMat=mat(0x8d8980,.48,.13,{map:concrete,transparent:true,opacity:.91,depthWrite:false});
const floorReflect=new Reflector(new T.PlaneGeometry(36,28),{clipBias:.003,textureWidth:mobile?400:640,textureHeight:mobile?400:512,color:0x77736c,multisample:0});floorReflect.rotation.x=-Math.PI/2;floorReflect.position.y=-.016;scene.add(floorReflect);
const mainFloor=mesh(new T.PlaneGeometry(36,28),floorMat,0,.005,0,-Math.PI/2);mainFloor.castShadow=false;mainFloor.renderOrder=2;
const lobbyFloor=mesh(new T.PlaneGeometry(12,12),mat(0x9a9387,.65,0,{map:concrete}),-11.5,0,20,-Math.PI/2);lobbyFloor.castShadow=false;
const joint=mat(0x383a39,.91);
for(let x=-12;x<=12;x+=6)box(.014,.001,28,x,.011,0,joint,0,false);for(let z=-9;z<14;z+=6)box(36,.001,.014,0,.011,z,joint,0,false);
// Workshop is 36 × 28 m. Left exterior wall uses genuine openings between pillars.
wall(36,7.3,.28,0,3.65,-14);
wall(28,7.3,.28,18,3.65,0,Math.PI/2);
wall(28,1.05,.28,-18,.525,0,Math.PI/2);
wall(28,1.1,.28,-18,6.75,0,Math.PI/2);
for(let z=-14;z<=14;z+=7)wall(.62,5.35,.28,-18,3.68,z,Math.PI/2);
// South wall with actual 4m visitor opening near reception.
wall(6.0,7.3,.28,-15,3.65,14);wall(26,7.3,.28,5,3.65,14);wall(4,3.9,.28,-10,5.35,14);
box(36,.14,28,0,7.3,0,roof);
for(let z=-13.8;z<14;z+=.62)box(36,.045,.045,0,7.15,z,black);
for(let z=-12;z<=12;z+=6){
  box(35.5,.34,.14,0,6.78,z,beam);box(35.5,.07,.5,0,7.0,z,beam);box(35.5,.07,.5,0,6.57,z,beam);
  for(let x of [-17.5,17.5]){box(.28,6.55,.36,x,3.28,z,beam);box(.55,.12,.6,x,.06,z,steel)}
}
// Exposed overhead joists, ductwork and suspended linear lights.
for(let x=-15;x<=15;x+=5){box(.15,.22,27, x,7.01,0,black);for(let z=-9;z<=9;z+=6){box(.095,.06,4.5,x,6.18,z,lamp);box(.18,.08,4.64,x,6.24,z,black);for(let dz of [-1.85,1.85])box(.02,.78,.02,x,6.65,z+dz,steel);}}
for(let x of [-12,12]){cyl(.19,.19,26,x,6.45,0,steel,Math.PI/2,0,0,24);for(let z=-12;z<=12;z+=3)cyl(.201,.201,.065,x,6.45,z,black,Math.PI/2)}
const sky=texture(1024,512,(c,w,h)=>{let g=c.createLinearGradient(0,0,0,h);g.addColorStop(0,'#adb8bb');g.addColorStop(.62,'#c9bb8d');g.addColorStop(1,'#53613e');c.fillStyle=g;c.fillRect(0,0,w,h);for(let i=0;i<22;i++){let x=rnd()*w,y=200+rnd()*180;const r=65+rnd()*100;c.fillStyle=['#687b48','#8b8b51','#a0a069','#b2a16a','#596c48'][i%5];for(let j=0;j<22;j++){for(let m=0;m<22;m++){c.fillStyle=['#6f794b','#8c925b','#a5a36a','#788657','#a9ae7a','#586941'][Math.floor(rnd()*6)];c.beginPath();c.arc(x+(rnd()-.5)*r,y+(rnd()-.5)*r,1.3+rnd()*6,0,Math.PI*2);c.fill()}}c.strokeStyle='#4c5140';c.lineWidth=3+rnd()*6;c.beginPath();c.moveTo(x,h);c.lineTo(x+12,y);c.stroke()}},2,1);
const skyMat=new T.MeshBasicMaterial({map:sky,side:T.DoubleSide});
mesh(new T.PlaneGeometry(40,12),skyMat,-23,5,0,0,Math.PI/2);
for(let z of [-10.5,-3.5,3.5,10.5]){
  // Tall black mullions and exterior views.
  for(let i=0;i<=4;i++)box(.21,5.35,.13,-17.89,3.7,z-3.12+i*1.56,frame);
  for(let y of [1.08,2.4,3.72,5.04,6.38])box(.23,.12,6.25,-17.89,y,z,frame);
  box(.42,.12,6.44,-17.82,1.02,z,white);
  // Clear glass tint only, not a false picture of the room.
  const g=mesh(new T.PlaneGeometry(6.24,5.2),glass,-17.93,3.72,z,0,Math.PI/2);g.castShadow=false;g.receiveShadow=false;
}
// Window light projected onto the floor. Soft, warm illumination and mullion shadows
// complement the actual cast shadows, avoiding an unnaturally perfect mirror finish.
const sunPatch=texture(512,512,(ctx,w,h)=>{
 let g=ctx.createRadialGradient(w*.51,h*.50,0,w*.51,h*.50,w*.67);g.addColorStop(0,'rgba(255,196,108,.87)');g.addColorStop(.55,'rgba(255,193,98,.59)');g.addColorStop(1,'rgba(255,193,98,0)');ctx.fillStyle=g;ctx.fillRect(0,0,w,h);
 ctx.globalCompositeOperation='destination-out';ctx.fillStyle='rgba(0,0,0,.83)';
 for(let i=1;i<4;i++)ctx.fillRect(i*w/4-4,0,8,h);
 for(let i=1;i<3;i++)ctx.fillRect(0,i*h/3-4,w,8);
 ctx.globalCompositeOperation='source-over';
});
const sunlightMat=new T.MeshBasicMaterial({map:sunPatch,transparent:true,depthWrite:false,blending:T.AdditiveBlending,opacity:.44,side:T.DoubleSide});
for(let z of [-9,-2,5,11]){let p=mesh(new T.PlaneGeometry(9.7,5.7),sunlightMat,-10.3,.022,z-1.7,-Math.PI/2,0,-.18);p.castShadow=false;p.receiveShadow=false;p.renderOrder=3;}
// Three distinct deep bays behind wide industrial openings on the north wall.
for(const x of [-12,-4,4,12]){
 const garageZ=-13.72;
 box(6.3,4.8,.13,x,2.42,garageZ,door);
 for(let y=.48;y<4.7;y+=.62)box(6.3,.018,.03,x,y,garageZ+.085,black);
 for(let x2 of [-3.16,3.16])box(.18,4.92,.24,x+x2,2.46,garageZ+.11,frame);
 box(6.6,.21,.28,x,4.9,garageZ+.08,frame);
 // translucent clerestory row, individual panes
 for(let i=0;i<5;i++){box(1.08,.64,.07,x-2.4+i*1.2,3.49,garageZ+.08,white);box(1.0,.56,.08,x-2.4+i*1.2,3.49,garageZ+.13,mat(0x637679,.22,.2));}
 box(.14,.21,.13,x,1.05,garageZ+.17,steel);
 // overhead track
 for(let k of [-1,1]){box(.09,.1,5.5,x+k*3,5.30,-11.1,steel);box(.07,1.4,.07,x+k*3,6.01,-8.6,steel);}
 // bay identification plaque
 const sign=labelTex(String((x+12)/8+1).padStart(2,'0'),256,128, '#e4e5e2','#17222c',64);
 const signM=new T.MeshBasicMaterial({map:sign});
 mesh(new T.PlaneGeometry(.74,.37),signM,x,5.47,-13.55);
}
function labelTex(txt,w=512,h=128,fg='#fff',bg='#0c1923',fs=50){return texture(w,h,(c)=>{c.fillStyle=bg;c.fillRect(0,0,w,h);c.font='600 '+fs+'px system-ui';c.textAlign='center';c.textBaseline='middle';c.fillStyle=fg;c.fillText(txt,w/2,h/2);})}
// Independent service stalls within the big hall.
for(let x of [-8,0,8]){wall(3.6,3.15,.35,x,1.58,-12.05,Math.PI/2);box(.41,.08,3.65,x,3.21,-12.05,white);box(.42,3.23,.18,x,1.61,-10.21,frame);solid(x-.21,x+.21,-13.9,-10.15);}
// Workbench walls: real drawers, pulls, caster wheels, pegboard, and individually modeled tools.
const peg=texture(512,512,(c,w,h)=>{c.fillStyle='#25282a';c.fillRect(0,0,w,h);for(let x=7;x<w;x+=15)for(let y=7;y<h;y+=15){c.fillStyle='#111719';c.beginPath();c.arc(x,y,2,0,Math.PI*2);c.fill();}},2,1);
const pegMat=mat(0xffffff,.85,0,{map:peg});
function bench(x,z,rot=0,n=4){
  const tr=(a,b)=>[x+a*Math.cos(rot)+b*Math.sin(rot),z-a*Math.sin(rot)+b*Math.cos(rot)];
  function b(w,h,d,a,y,v,m){const p=tr(a,v);box(w,h,d,p[0],y,p[1],m,rot);}
  for(let j=0;j<n;j++){
   let a=(j-(n-1)/2)*1.08; b(1.04,1.04,.68,a,.57,0,j%3===1?black:red);
   for(let k=0;k<6;k++){const y=.17+k*.15;b(1.0,.124,.06,a,y,.36,j%3===1?black:redLight);b(.83,.025,.06,a,y+.025,.41,steel);}
   for(let side of [-1,1])for(let v of [-.25,.25]){let p=tr(a+.4*side,v);cyl(.075,.075,.06,p[0],.065,p[1],rubber,0,0,Math.PI/2,12);}
  }
  b(n*1.08+.06,.09,.81,0,1.13,.03,wood);
  b(n*1.08,.96,.09,0,1.82,-.39,pegMat);
  b(n*1.08+.06,.08,.48,0,2.35,-.18,black);b(n*1.08-.14,.045,.08,0,2.29,.03,warm);
  for(let j=0;j<Math.round(n*5);j++){let a=(j/(n*5-1)-.5)*(n*1.08-.35);let y=1.66+(j%3)*.08;let len=.26+.03*(j%5);let p=tr(a,-.30);box(.045,len,.045,p[0],y,p[1],steel,rot);const ring=mesh(new T.TorusGeometry(.038,.012,8,12),steel,p[0],y+len*.5,p[1],0,rot);ring.castShadow=false;let q=tr(a,-.29);box(.075,.08,.05,q[0],y-len*.5,q[1],steel,rot);}
  for(let j=0;j<5;j++){const p=tr(-n*.45+j*.17,-.17);cyl(.035,.035,.20,p[0],1.27,p[1],j%2?white:black,0,0,0,10);cyl(.023,.023,.06,p[0],1.4,p[1],red);}
}
for(let z of [-10,-3,4,11]){bench(-16.96,z,Math.PI/2,4);solid(-17.5,-16.45,z-2.25,z+2.25)}
for(let z of [-11,-4,3,10]){bench(16.96,z,-Math.PI/2,4);solid(16.45,17.5,z-2.25,z+2.25)}
bench(-2,12.9,Math.PI,5);solid(-5,1,12.3,13.5);
// Tire storage rack, actual tread grooves and alloy wheels.
function tire(x,y,z,r=.35,orient=0,withRim=false){
 const g=new T.Group();g.position.set(x,y,z);g.rotation.y=orient;scene.add(g);
 mesh(new T.TorusGeometry(r*.77,r*.23,12,32),rubber,0,0,0,0,0,0,g);
 const treadGeo=new T.BoxGeometry(.025,.010,r*.31), tread=new T.InstancedMesh(treadGeo,black,24), d=new T.Object3D();for(let k=0;k<24;k++){let a=k*Math.PI*2/24;d.position.set(Math.sin(a)*r,Math.cos(a)*r,0);d.rotation.set(0,0,-a);d.updateMatrix();tread.setMatrixAt(k,d.matrix);}g.add(tread);
 if(withRim){mesh(new T.CylinderGeometry(r*.54,r*.54,r*.29,24),steel,0,0,0,Math.PI/2,0,0,g);mesh(new T.CylinderGeometry(r*.47,r*.47,.012,24),black,0,0,r*.16,Math.PI/2,0,0,g);for(let k=0;k<10;k++){const a=k*Math.PI/5;mesh(new T.BoxGeometry(.035,r*.45,.029),steel,Math.sin(a)*r*.22,Math.cos(a)*r*.22,r*.175,0,0,-a,g)}mesh(new T.CylinderGeometry(r*.12,r*.12,.07,20),steel,0,0,r*.18,Math.PI/2,0,0,g);}
 return g;
}
for(let z of [7.5,11.1]){for(let zz of [-1.52,1.52])for(let x of [-15.1,-16.2])box(.07,2.5,.07,x,1.25,z+zz,steel);for(let y of [.24,1.12,2]){box(1.15,.07,3.15,-15.65,y,z,steel);for(let j=0;j<5;j++)tire(-15.65,y+.32,z-1.19+.59*j,.32,Math.PI/2,false);}solid(-16.3,-15.0,z-1.6,z+1.6)}
// Recessed alignment decks and actual lifting apparatus.
for(const x of [-12,-4,4,12]){
 for(let s of [-1,1]){
  box(.60,.065,5.8,x+s*.94,.045,-6.8,red);box(.5,.032,5.65,x+s*.94,.093,-6.8,steel);box(.47,.009,.55,x+s*.94,.112,-4.28,rubber);box(.5,.035,.52,x+s*.94,.115,-9.3,black);
  for(let j=0;j<8;j++)box(.50,.007,.018,x+s*.94,.116,-4.48-j*.065,black);
 }
 // 2-post columns outside drive lane.
 if(x===12||x===-4){for(let s of [-1,1]){box(.30,4.7,.4,x+s*1.88,2.35,-6.1,red);box(.56,.12,.7,x+s*1.88,.06,-6.1,steel);box(.18,.55,.1,x+s*1.7,1.25,-5.9,black);box(.22,.09,1.15,x+s*1.38,.25,-6.1,red,0);box(.1,.1,1.45,x+s*.98,.25,-6.38,red,0);}box(4.1,.22,.37,x,4.62,-6.1,red);}
}
function loft(sections,matl,group){
 const vs=[],idx=[],n=24;
 for(const [z,w,y0,y1] of sections){for(let i=0;i<n;i++){let a=i/n*Math.PI*2;let x=w*Math.cos(a), y=(y1+y0)/2+(y1-y0)/2*Math.sin(a);vs.push(x,y,z);}}
 for(let j=0;j<sections.length-1;j++)for(let i=0;i<n;i++){let a=j*n+i,b=j*n+(i+1)%n,c=(j+1)*n+i,d=(j+1)*n+(i+1)%n;idx.push(a,b,d,a,d,c);}
 for(let i=1;i<n-1;i++){idx.push(0,i+1,i);let o=(sections.length-1)*n;idx.push(o,o+i,o+i+1);}
 let geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(vs,3));geo.setIndex(idx);geo.computeVertexNormals();return mesh(geo,matl,0,0,0,0,0,0,group);
}
const autoGlass=mat(0x17242c,.11,.55),tail=mat(0x8d1621,.22,.25,{emissive:0x67101a,emissiveIntensity:.4}),head=mat(0xd0e4ee,.13,.45,{emissive:0x9bbacb,emissiveIntensity:.25});
function car(x,z,colour,raised=0,angle=0){
 let g=new T.Group();scene.add(g);g.position.set(x,raised+.13,z);g.rotation.y=angle;
 const paint=mat(colour,.23,.62),trim=mat(0x111a1e,.37,.32);
 loft([[-2.4,.70,.43,.77],[-2.29,.93,.34,.86],[-1.8,.99,.29,1.02],[-.95,.99,.30,1.13],[0,1.01,.32,1.15],[1.04,.98,.31,1.05],[1.87,.95,.31,.92],[2.33,.83,.37,.74],[2.41,.68,.42,.71]],paint,g);
 loft([[-1.28,.77,.91,1.01],[-.78,.83,.89,1.40],[-.35,.86,.91,1.57],[.36,.84,.92,1.59],[1.05,.76,.91,1.36],[1.45,.65,.92,1.02]],autoGlass,g);
 loft([[-.69,.69,1.38,1.43],[-.30,.72,1.54,1.60],[.33,.72,1.54,1.60],[.76,.62,1.35,1.38]],paint,g);
 for(const s of [-1,1]){ for(const a of [-1.47,1.49]){
  let t=tire(0,0,0,.365,Math.PI/2,true);scene.remove(t);g.add(t);t.position.set(s*.94,.35,a);t.rotation.y=s>0?Math.PI/2:-Math.PI/2;
 } mesh(new T.BoxGeometry(.12,.07,.24),paint,s*1.05,1.08,-.65,0,0,0,g);mesh(new T.BoxGeometry(.04,.035,.23),steel,s*.99,.99,.17,0,0,0,g);}
 for(const s of [-1,1]){let o=mesh(new T.BoxGeometry(.53,.11,.055),head,s*.58,.72,-2.33,0,s*.1,0,g);o.castShadow=false;mesh(new T.BoxGeometry(.66,.095,.06),tail,s*.50,.74,2.33,0,-s*.11,0,g);}
 mesh(new T.BoxGeometry(1.28,.16,.075),trim,0,.47,-2.35,0,0,0,g);mesh(new T.BoxGeometry(.35,.15,.035),steel,0,.59,2.39,0,0,0,g);for(let s of [-1,1])mesh(new T.CylinderGeometry(.06,.06,.19,18),steel,s*.62,.40,2.38,Math.PI/2,0,0,g);
 solid(x-1.2,x+1.2,z-2.5,z+2.5);
}
car(12,-6.8,0x989fa5,0,0);car(-4,-6.8,0x202a35,0,0); 
// Glass-fronted mezzanine along the right side with actual depth.
box(5,.25,19,15.2,3.58,3,roof);box(5,.12,19,15.2,3.75,3,white);
for(let z=-6.5;z<=12.5;z+=3.15){box(.16,3.1,.17,12.64,5.4,z,frame);box(.14,1.0,.14,12.64,3.05,z,frame);}
for(let y of [3.79,5.32,6.96])box(.14,.11,19,12.64,y,3,frame);
for(let z=-4.9;z<=12;z+=3.15){const gp=mesh(new T.PlaneGeometry(3.05,3.03),glass,12.66,5.36,z,0,Math.PI/2);gp.castShadow=false;}
for(let z=-4;z<=11;z+=5){box(1.7,.09,.75,15.1,4.55,z,wood);for(let xx of [-.7,.7])box(.07,.75,.07,15.1+xx,4.12,z,black);box(.45,.55,.10,15.15,4.93,z,black);box(.55,.6,.55,14.9,4.1,z+.85,black);box(.6,.9,.1,16.9,4.22,z,black);}
for(let z of [-6.5,-.2,6.1,12.4])box(.18,3.45,.18,12.68,1.75,z,steel);
// Reception connects through the open south doorway.
for(let x of [-17.6,-5.5])wall(12,3.6,.22,x,1.8,20,Math.PI/2);
wall(12,3.6,.22,-11.5,1.8,26);box(12,.18,12,-11.5,3.68,20,roof);
box(3.7,1.08,.88,-14.6,.56,22.5,navy);box(3.92,.11,.99,-14.6,1.15,22.5,wood);box(3.55,.025,.06,-14.6,.21,22.94,warm);solid(-16.65,-12.55,21.9,23.05);
const lobbySign=new T.MeshBasicMaterial({map:labelTex('CHAMPION UNIVERSITY',1024,160,'#f5f5ef','#132432',65)});mesh(new T.PlaneGeometry(5.6,.88),lobbySign,-11.5,2.48,25.86);
for(let z of [16.5,18.5]){box(1.05,.55,1.05,-16.62,.30,z,black);box(1.05,.55,.13,-16.62,.88,z+.45,black);box(1.05,.15,.95,-16.62,.64,z,black);solid(-17.2,-16.1,z-.55,z+.55);}
box(1.15,.08,.65,-14.9,.5,18.1,wood);for(let x of [-15.3,-14.5])box(.06,.5,.06,x,.25,18.1,steel);solid(-15.5,-14.3,17.7,18.5);
for(let z of [16,20,24])box(3.0,.08,.10,-11.7,3.52,z,lamp);
const outsideLabel=new T.MeshBasicMaterial({map:labelTex('RECEPTION',512,120,'#ffffff','#132432',56)});
mesh(new T.PlaneGeometry(3.3,.6),outsideLabel,-10,3.82,13.83);
const floorSign=new T.MeshBasicMaterial({map:labelTex('SIGNATURE TRAINING WORKSHOP',1024,128,'#f0f0ec','#15232e',58)});
mesh(new T.PlaneGeometry(9,1.12),floorSign,0,6.12,-13.83);
const dummy=new T.Object3D();
for(const {m,items} of boxes.values()){
  const inst=new T.InstancedMesh(unitBox,m,items.length);items.forEach((a,i)=>{dummy.position.set(a.x,a.y,a.z);dummy.rotation.set(0,a.ry,0);dummy.scale.set(a.w,a.h,a.d);dummy.updateMatrix();inst.setMatrixAt(i,dummy.matrix);});inst.castShadow=items.some(a=>a.shadow);inst.receiveShadow=true;inst.instanceMatrix.needsUpdate=true;scene.add(inst);
}
// Natural side lighting with shadows from window mullions; warm professional shop task lights.
scene.add(new T.HemisphereLight(0xd3e6fa,0x7a6550,.69));
const sun=new T.DirectionalLight(0xffd39b,3.8);sun.position.set(-27,13,4);sun.target.position.set(0,0,-5);scene.add(sun.target);scene.add(sun);sun.castShadow=true;sun.shadow.mapSize.set(mobile?1536:2048,mobile?1536:2048);Object.assign(sun.shadow.camera,{left:-33,right:33,top:25,bottom:-25,near:1,far:80});sun.shadow.normalBias=.035;sun.shadow.bias=-.0003;
for(let x of [-12,-4,4,12]){let l=new T.PointLight(0xffe0b6,48,15,2);l.position.set(x,5.9,-3);scene.add(l);}
let foyer=new T.PointLight(0xffdcab,54,12);foyer.position.set(-12,3.15,21);scene.add(foyer);
let wallwash=new T.PointLight(0xffd7a2,65,12);wallwash.position.set(-11,2.4,10);scene.add(wallwash);
const views={entry:[-2.0,1.68,11.8,.17,-.035],bay:[8.6,1.68,1.8,.39,-.035],reception:[-10,1.68,16.5,Math.PI,0],toolwall:[-12.6,1.68,1.0,Math.PI/2,0]};
function go(name){const a=views[name];camera.position.set(...a.slice(0,3));camera.rotation.y=a[3];camera.rotation.x=a[4];document.getElementById('view').hidden=true;document.getElementById('views').setAttribute('aria-expanded','false');}
go('entry');
const keys=new Set();const canvas=renderer.domElement;let pointer=null,px=0,py=0;
canvas.addEventListener('pointerdown',e=>{pointer=e.pointerId;px=e.clientX;py=e.clientY;canvas.setPointerCapture(pointer)});
canvas.addEventListener('pointermove',e=>{if(e.pointerId!==pointer)return;camera.rotation.y-=(e.clientX-px)*.004;camera.rotation.x=T.MathUtils.clamp(camera.rotation.x-(e.clientY-py)*.004,-1.1,1.1);px=e.clientX;py=e.clientY});
for(const n of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(n,e=>{if(e.pointerId===pointer)pointer=null});
const key=e=>({ArrowUp:'w',ArrowDown:'s',ArrowLeft:'a',ArrowRight:'d'}[e.key]||e.key.toLowerCase());
window.addEventListener('keydown',e=>{if(['w','a','s','d'].includes(key(e))){keys.add(key(e));e.preventDefault()}});window.addEventListener('keyup',e=>keys.delete(key(e)));window.addEventListener('blur',()=>keys.clear());
document.querySelectorAll('[data-key]').forEach(b=>{b.addEventListener('pointerdown',e=>{b.setPointerCapture(e.pointerId);keys.add(b.dataset.key)});for(const n of ['pointerup','pointercancel','lostpointercapture'])b.addEventListener(n,()=>keys.delete(b.dataset.key));});
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>go(b.dataset.view));document.getElementById('reset').onclick=()=>go('entry');document.getElementById('views').onclick=()=>{const p=document.getElementById('view');p.hidden=!p.hidden;document.getElementById('views').setAttribute('aria-expanded',String(!p.hidden));};
function allowed(x,z){const r=.28;const shop=x>-17.65&&x<17.65&&z>-13.6&&z<13.7;const passage=x>-11.7&&x<-8.3&&z>=13.7&&z<=14.4;const lobby=x>-17.2&&x<-5.85&&z>14.35&&z<25.6;if(!(shop||passage||lobby))return false;return !colliders.some(a=>x>a[0]-r&&x<a[1]+r&&z>a[2]-r&&z<a[3]+r);}
window.addEventListener('resize',()=>{camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight);});
let last=performance.now(),loaded=false;const v=new T.Vector3();function tick(t){let dt=Math.min((t-last)/1000,.045);last=t;v.set(Number(keys.has('d'))-Number(keys.has('a')),0,Number(keys.has('s'))-Number(keys.has('w')));if(v.lengthSq()){v.normalize().applyAxisAngle(new T.Vector3(0,1,0),camera.rotation.y).multiplyScalar(dt*3.6);if(allowed(camera.position.x+v.x,camera.position.z))camera.position.x+=v.x;if(allowed(camera.position.x,camera.position.z+v.z))camera.position.z+=v.z;}document.getElementById('loc').textContent=camera.position.z>14?'Reception':'Signature workshop';renderer.render(scene,camera);if(!loaded){loaded=true;renderer.shadowMap.autoUpdate=false;document.getElementById('loading').hidden=true;document.body.dataset.ready='true';}requestAnimationFrame(tick);}
window.campus={position:()=>camera.position.toArray(),rotation:()=>camera.rotation.toArray(),go,geometry:()=>renderer.info.render};requestAnimationFrame(tick);
