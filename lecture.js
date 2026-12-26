// The lecture hall: a round concrete building between halls A and D. A car stands on the stage under
// an opening in the roof, and walnut rows rise around it. The inside comes from rooms.js with its
// light. Here are the outer walls, the car, the way in and every height a visitor can stand on.
import {openRooms} from './rooms.js?v=0cb70d50';
export function buildLecture({T,scene,box,cyl,mat,mesh,label,shadow,car,stonework}){
 const pi=Math.PI,CX=48,CZ=-48,R=12.6,OUT=13.05,TOP=8.3;
 // The model's own door looks along this heading. Turn the building so it opens toward the Commons.
 const DOOR=pi/2-.72,turn=-DOOR-Math.atan2(1,-1),half=.86/R;
 const root=new T.Group();root.name='Lecture hall';root.position.set(CX,0,CZ);root.rotation.y=turn;root.userData.dynamic=true;scene.add(root);
 const concrete=new T.MeshStandardMaterial({color:0x59616e,roughness:.86,metalness:.02});concrete.name='Lecture hall concrete';
 const steel=mat(0x0d1116,.46,.5),navy=mat(0x0b1f3b,.36,.45),brass=mat(0xcaa56a,.24,1),red=mat(0x800000,.36,.3),roof=mat(0x8c9196,.92,.02),stone=stonework?.(0x9f9d96)||mat(0x9a9c9d,.85,.02);
 const warm=new T.MeshBasicMaterial({color:0xffdcae});warm.name='LED warm lecture';
 // three.js cylinders start at +Z and turn toward +X. a is the model's angle, from +X toward -Z.
 const start=a=>a+pi/2,at=(a,r)=>[r*Math.cos(a),-r*Math.sin(a)];
 const wall=(r,y,h,a0,a1,m)=>mesh(root,new T.CylinderGeometry(r,r,h,Math.max(6,Math.round((a1-a0)*28)),1,true,start(a0),a1-a0),m,0,y+h/2,0);
 wall(OUT,0,TOP,DOOR+half,DOOR+2*pi-half,concrete);wall(OUT,2.7,TOP-2.7,DOOR-half,DOOR+half,concrete);
 wall(OUT+.03,.12,.05,DOOR+half,DOOR+2*pi-half,warm);wall(OUT+.05,TOP-.32,.34,0,2*pi,navy);wall(OUT+.07,TOP-.38,.05,0,2*pi,brass);
 // Roof ring around the opening, and the raised concrete rim.
 const ring=new T.Shape();ring.absarc(0,0,OUT,0,2*pi);const hole=new T.Path();hole.absarc(0,1.3,4.8,0,2*pi,true);ring.holes.push(hole);
 const lid=mesh(root,new T.ShapeGeometry(ring,48),roof,0,TOP,0);lid.rotation.x=-pi/2;
 const rim=mesh(root,new T.CylinderGeometry(4.87,4.87,1.75,64,1,true),concrete,0,TOP+.8,-1.3);
 const cap=new T.Shape();cap.absarc(0,0,4.87,0,2*pi);const c2=new T.Path();c2.absarc(0,0,4.5,0,2*pi,true);cap.holes.push(c2);
 mesh(root,new T.ShapeGeometry(cap,48),stone,0,TOP+1.65,-1.3).rotation.x=-pi/2;
 // Steel fins, closer together away from the door.
 for(let k=2;k<46;k++){const a=DOOR+k*2*pi/47,[x,z]=at(a,OUT+.14);const f=box(root,x,TOP/2,z,.3,TOP-.4,.07,k%5?steel:navy);f.rotation.y=a}
 // The way in: jambs, a red canopy and the name over it.
 const porch=new T.Group();porch.rotation.y=DOOR+pi/2;{const [x,z]=at(DOOR,OUT);porch.position.set(x,0,z)}root.add(porch);
 for(const s of [-1,1]){box(porch,s*.98,1.45,.3,.16,2.9,1.3,steel);box(porch,s*.89,1.45,.92,.02,2.7,.03,warm)}
 box(porch,0,2.98,.75,4.6,.18,2.3,navy);box(porch,0,2.98,1.91,4.62,.2,.05,red);box(porch,0,2.875,.8,4.2,.02,.06,warm);
 label(porch,'LECTURE HALL',0,3.5,.42,4.1,.5);
 box(porch,0,-.03,-.1,1.72,.07,1.6,stone);
 const path=box(porch,0,.004,6,3.2,.02,10.4,stone);path.receiveShadow=true;
 for(const s of [-1,1])for(let k=0;k<5;k++)box(porch,s*1.75,.16,2+k*2,.12,.32,.12,steel),box(porch,s*1.75,.3,2+k*2,.125,.04,.125,warm);
 const stage=new T.Group();stage.position.set(0,.125,0);root.add(stage);
 car(stage,0,0,0,-1.12,0,0x9b0f1a);const under=shadow(stage,0,0,3.5,6.3,.85,.012);if(under)under.rotation.z=-1.12;
 // Standing heights, straight from the model: the stage, four rows with an aisle, the floor around.
 const ROW=6.7,DEEP=1.45,RISE=.45,ROWS=4,HALF=108*pi/180,AISLE=.8,third=DEEP/3,co=Math.cos(turn),si=Math.sin(turn);
 const local=(x,z)=>{const a=x-CX,b=z-CZ;return [a*co-b*si,a*si+b*co]};
 const world=(x,z)=>[CX+x*co+z*si,CZ+z*co-x*si];
 function surface(X,Z){
  const [x,z]=local(X,Z),r=Math.hypot(x,z);
  if(r>R-.2)return r<OUT+.3&&Math.abs(Math.atan2(-z,x)-DOOR)<half?0:null;
  if(r<5)return .12;
  if(z>0&&Math.abs(x)<AISLE)return z<ROW?0:.12+RISE/3*Math.min(ROWS*3-3,Math.max(0,Math.floor((z-ROW)/third)));
  const off=Math.abs(Math.atan2(x,z));
  return r>ROW&&off<HALF?.12+RISE*Math.min(ROWS-1,Math.floor((r-ROW)/DEEP)):0
 }
 // Null away from the building, otherwise whether a visitor can stand there.
 function walkable(X,Z){
  const [x,z]=local(X,Z),r=Math.hypot(x,z),a=Math.atan2(-z,x);
  if(r>OUT+.45)return null;
  if(r>R-.35)return Math.abs(a-DOOR)*r<.62;
  // The car, with room for a visitor to stand beside it.
  const u=x*Math.cos(-1.12)-z*Math.sin(-1.12),v=x*Math.sin(-1.12)+z*Math.cos(-1.12);if(Math.abs(u)<1.25&&Math.abs(v)<2.6)return false;
  if(r<ROW-.3)return true;
  if(z>0&&Math.abs(x)<AISLE-.18)return r<R-.8;
  const off=Math.abs(Math.atan2(x,z));if(off>HALF+.35/r)return true;
  // Behind the seats of each row there is room to pass.
  const d=(r-ROW)%DEEP,row=Math.floor((r-ROW)/DEEP);
  return r>ROW&&row<ROWS&&d>1.02&&d<1.38&&off<HALF-.1||r>ROW&&Math.abs(x)<AISLE+.5&&z>0&&d>.75&&d<1.38
 }
 return {
  root,walkable,surface,world,CX,CZ,
  near:(x,z)=>Math.hypot(x-CX,z-CZ),
  // Standing places in the building's own space: x, z, heading, tilt.
  view(x,z,heading,tilt){const [a,b]=world(x,z);return [a,b,heading-turn,tilt]},
  outside:()=>{const [x,z]=at(DOOR-.10,OUT+13);return [...world(x,z),-turn-DOOR-pi/2+pi*0,.1]},
  async rooms(options){
   if(typeof Image==='undefined')return;
   // Board-marked concrete outside too, once pictures can load.
   new T.TextureLoader().load('./mats/in/boards.jpg?v='+options.version,map=>{map.colorSpace=T.SRGBColorSpace;map.wrapS=map.wrapT=T.RepeatWrapping;map.repeat.set(33,3.5);concrete.map=map;concrete.color.setHex(0x8d97a8);concrete.needsUpdate=true;options.changed?.()});
   const {zones}=(await openRooms('lecture',options)).put(root);root.userData.zones=zones
  },
  show(eye){
   const zones=root.userData.zones;if(!zones)return false;
   const d=Math.hypot(eye.x-CX,eye.z-CZ);let moved=false;
   for(const k in zones)for(const [o,kind] of zones[k]){const on=k==='sky'?d<140:kind==='prop'?d<17&&eye.y<8:d<60;if(o.visible!==on){o.visible=on;moved=true}}
   return moved
  }
 }
}
