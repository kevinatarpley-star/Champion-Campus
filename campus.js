import {recoveryMaterials} from './recovery.js?v=fc53017a';
import {reflections} from './reflections.js?v=e7fca3e0';
import {shopFinish,blockWalls} from './shop-finish.js?v=2dcd3474';
import * as T from './three.module.js';
import {hangout} from './hangout.js?v=18732dd3';
import {studio,cameraBatches,loadProps,nearProps} from './studio.js?v=588cb2bf';
import {installLight,loadBounce,loadMirrors,brightness,litSpace} from './light.js?v=ec069073';
import {finisher,keepColours,realLamps,realGlass,asLight} from './light-finish.js?v=26a3de82';
import {environment} from './atmosphere.js?v=734ce63e';
import {createCarFactory,carDetail} from './cars.js?v=483ba1de';
import {buildTrack} from './track.js?v=20270101';
import {buildLandscape} from './landscape.js?v=4ad0819f';
import {buildApproach} from './approach.js?v=20270101';
import {buildReferenceWorkshop} from './approach-workshop.js?v=20270101';
import {buildTrail} from './landscape-trail.js?v=6d654077';
import {buildStrip} from './track-strip.js?v=814fc796';
import {buildCommons} from './commons.js?v=7b5ed83c';
import {buildPlaza} from './plaza.js?v=49b498cf';
import {buildStairs} from './stairs.js?v=9734d666';
import {buildFacades} from './facades.js?v=2e43626e';
import {buildGarages} from './garages.js?v=6e6cc029';
import {stamp} from './rooms-plan.js?v=292cb943';
import {buildLecture} from './lecture.js?v=ca423d93';
import {buildHQ} from './headquarters.js?v=7fd69fe4';
import {buildAcademy,subjects} from './academy.js?v=ca7c436e';
import {buildPavilion,lightWater} from './pavilion.js?v=e530e9f8';
const $=id=>document.getElementById(id),canvas=$('world'),coarse=matchMedia('(pointer:coarse)').matches,reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
const step=async(p,t)=>{document.querySelector('progress').value=p;document.querySelector('#load small').textContent=t;await new Promise(r=>requestAnimationFrame(()=>setTimeout(r,0)))};
const bootTime=performance.now();
const graphics=typeof window.location?.search==='string'?new URLSearchParams(window.location.search).get('graphics'):null;
// ?graphics=light forces the lean renderer. ?graphics=full keeps shadows and reflections on slow starts.
const requestLight=graphics==='light',requestFull=graphics==='full';
const renderer=new T.WebGLRenderer({canvas,antialias:!requestLight,powerPreference:'high-performance',alpha:false});
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;
// Before anything is compiled: measured light, one travelling sun, reflections that know where they are.
installLight(T,{small:coarse});
// AgX holds colour back in bright light the way film does, so paint, grass and sky do not turn into
// flat bright fills. On its own it is flat, so a print curve follows: deeper shadows, a little colour back.
T.ShaderChunk.tonemapping_pars_fragment=T.ShaderChunk.tonemapping_pars_fragment.replace('vec3 CustomToneMapping( vec3 color ) { return color; }',
 'vec3 CustomToneMapping( vec3 color ) { vec3 c=pow(max(AgXToneMapping(color),vec3(0.)),vec3(1.42))*1.16; return clamp(mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,1.14),0.,1.); }');
renderer.toneMapping=T.CustomToneMapping;renderer.toneMappingExposure=1.5;
const api=studio(renderer),{scene,solids}=api;
// Motion: a module adds api.animate.push((seconds,dt,eye)=>moved). Return false when nothing moved.
api.animate=[];
api.litSpace=(group,middle,half,which)=>litSpace(T,group,middle,half,which);
const pi=Math.PI,tau=pi*2,camera=new T.PerspectiveCamera(63,1,.095,2700);
const keys=new Set(),stick={x:0,y:0},look={id:null};
let mode='walk',yaw=0,pitch=.074,spawn=new T.Vector3(0,1.64,9.68),zoom=1,orbit=.31,elevation=.96,dir=$('directory'),action=null,target=null,playing=!reduced,changed=true;
let lap=0,speed=17,lapPaused=false,remaining=0,rideView='driver';
const garageNames=['Service & Repair','Diagnostics','Performance','Restoration'];
let pixelBudget=coarse?1700000:4200000,sunlight=null;
const progress=()=>{changed=true;sunlight?.dirty()};
function size(){
 let w=innerWidth,h=innerHeight;renderer.setPixelRatio(Math.min(devicePixelRatio,2,Math.sqrt(pixelBudget/(w*h))));renderer.setSize(w,h,false);
 camera.aspect=w/h;camera.fov=w<h?77:61;camera.updateProjectionMatrix();changed=true
}
addEventListener('resize',size);size();
await step(.12,'Preparing the grounds…');
api.car=createCarFactory(api);
sunlight=environment(api,renderer);
const {curve}=buildTrack(api),length=curve.getLength();
await step(.3,'Opening the Commons…');
const {hero,exhibits}=buildCommons(api);hangout(api);
// Food truck, racing simulators, electronics and tools ring the Commons.
const plaza=buildPlaza(api);
await step(.48,'Setting up the training bays…');
const lifts=buildGarages(api);
const lecture=buildLecture(api);
const hq=buildHQ(api);
// Levels 1-3 are the headquarters. Levels 4-6 are the classroom floors over halls B, C and D.
const academy=buildAcademy(api);
// A stair and a glass elevator at each classroom building.
const stairs=buildStairs(api,academy);
// Raised walking surfaces: the bridge ramps and the classroom stairs.
function surfaceAt(x,z){const a=approach.surface(x,z);if(a!==null)return a;for(const g of [strip,trail]){const b=g.surface(x,z);if(b!==null)return b}return stairs.surface(x,z)}
let level=0,ride=null;
const propSets=[],shades=()=>propSets.flatMap(s=>s.shades||[]);
const terrace=buildPavilion(api),poolTime={value:0};
await step(.65,'Finishing the circuit…');
const plant=buildLandscape(api)||{};
// The lap is ridden from a driver's eye height. This marks the place on the track; no car is shown.
const paceCar=new T.Group();paceCar.userData.dynamic=true;scene.add(paceCar);paceCar.visible=false;
// Separate halls are culled independently, including their distant small hardware.
for (const g of scene.children) if (/^Garage [A-D]$/.test(g.name)) g.userData.dynamic=true;
const workLight={value:0};
api.redraw=()=>{changed=true};
const mapsReady=Promise.all([typeof createImageBitmap==='function'&&typeof fetch==='function'?Promise.all([loadBounce(()=>{changed=true}),loadMirrors(T,()=>{changed=true})]).catch(()=>{}):null,api.crestReady,shopFinish(api,()=>{changed=true}),reflections(api,()=>{changed=true},workLight)]);
lightWater(terrace,poolTime,api.sun);
// The road in, the bridge over the circuit and the grounds beyond it.
const approach=buildApproach(api,plant);
// A full-size shop visitors can reach from the service road and explore on foot.
const referenceWorkshop=buildReferenceWorkshop(api);
// The drag strip lies west of the circuit, reached from the boulevard and the west parking field.
const strip=buildStrip(api,plant);
// The 4x4 ground lies south-east, past the east parking field.
const trail=buildTrail(api);
// Roofs, outer walls and wayfinding signs of the classroom buildings.
const facades=buildFacades(api,academy,{plant,stairs,approach});
blockWalls(api,()=>{changed=true});
api.batch();
const selectDetail=carDetail(api,paceCar);
// Reduce the GPU load on devices where geometry assembly itself is slow.
// Phones and slow starters get the same light as everyone. Only ?graphics=light asks for less; a device that
// cannot keep up is found out by how fast it draws (pace, below), and first gives up sharpness, not shadows.
const compact=requestLight;
let prepareBatches=null,finish=requestLight?null:finisher(T,renderer,{small:coarse});
if(finish)realLamps(scene);realGlass(scene);keepColours(T,scene);if(finish)api.toLight?.(asLight);
function lightGraphics(){
 if(prepareBatches)return;
 prepareBatches=cameraBatches(scene,camera);
 renderer.shadowMap.enabled=false;finish=null;api.toLight?.(null);pixelBudget=650000;size();playing=false;approach.softShadows.visible=true;
}
if(compact)lightGraphics();
// A restored WebGL context has no usable frame. Redraw the existing scene
// at a smaller resolution, preserving the lift and turntable state.
let simpleMaterials=false;
export function recoverGraphics(simplify=true){
 if(simplify&&!simpleMaterials){recoveryMaterials(api,workLight);simpleMaterials=true}
 lightGraphics();
 pixelBudget=Math.min(pixelBudget,260000);
 playing=false;size();progress();
}
await step(.84,'Lighting the campus…');
const centerline=curve.getSpacedPoints(360),ends=[];
for(let j=0;j<360;j++){
 let {x,z}=centerline[j],a=Math.round((Math.atan2(z,x)+pi)*180/pi)%360;
 ends[a]=Math.hypot(x,z)
}
let threshold=null;
function nearDoor(x,z){
 const depth=Math.max(Math.abs(x),Math.abs(z));
 if(depth<31.08||depth>36.1)return null;
 return lifts.find(l=>l.door.near(x,z))||null
}
function walkable(x,z){
 if(!level){const hall=lecture.walkable(x,z);if(hall!==null){const y=lecture.surface(x,z);return hall&&(y===null||Math.abs(y-spawn.y+1.64)<.4||lecture.near(spawn.x,spawn.z)>14)}}
 if(level>3)return academy[level-3].walkable(x,z)||stairs.threshold(level-3,x,z);
 if(level){
   const outside=level===3?Math.abs(x)>23.04||z< -52.62||z> -32.07:Math.abs(x)>23.16||z< -52.26||z> -33.18;
   return !outside&&!hq.obstacles[level].some(([l,b,r,t])=>x>l&&x<r&&z>b&&z<t)
 }
 const deck=surfaceAt(x,z),under=spawn.y-1.64;
 const bay=deck===null?nearDoor(x,z):null;
 if(bay&&bay.door.clearance<2.06&&bay.door.near(x,z,.33))return false;
 // Enter the raised platform by either side stair.
 if(Math.abs(x)<7.04&&Math.abs(z-26.03)<.21)return false;
 if(Math.abs(x)<8.44&&Math.abs(x)>=7.04&&z>26.05&&z<31.04&&(z<26.58||z>30.5))return false;
 let r=Math.hypot(x,z);
 // The ramps, bridge, boulevard and classroom stairs each have one height at every spot.
 if(deck!==null){if(Math.abs(deck-under)>.62)return false}
 else{
   if(under>.9&&surfaceAt(spawn.x,spawn.z)!==null)return false;
   if(r>63){
     let a=Math.round((Math.atan2(z,x)+pi)*180/pi)%360;
     if(r>(ends[a]||ends[(a+1)%360]||ends[(a+359)%360]||99)-9.8)return false
   }
 }
 if(r<3.53)return false;
 if(r>4.98&&r<6.65&&Math.min(Math.abs(x),Math.abs(z))>=r*.2-.25)return false;
 for(const e of exhibits)if(!e.hero&&Math.hypot(x-e.x,z-e.z)<3.38)return false;
 // Walls and planting stand on the ground. A deck well above them passes over.
 if(deck===null||deck<2.6)for(let i=0;i<solids.length;i++){let [l,b,u,t]=solids[i];if(x>l-.24&&x<u+.24&&z>b-.24&&z<t+.24)return false}
 return true
}
function height(x,z){
 if(level>3)return academy[level-3].floor+1.64;
 if(level)return hq.floors[level]+1.64+(level===3?T.MathUtils.clamp((9-Math.hypot(x+5,z+40.5))*.72,0,.27):0);
 const deck=surfaceAt(x,z);if(deck!==null)return 1.64+deck;
 const seat=lecture.near(x,z)<14?lecture.surface(x,z):null;if(seat!==null)return 1.64+seat;
 if(Math.abs(x)<=11.1&&z>=17.29&&z<=25.75)return 1.759;
 if(z>26.04&&z<31.04&&Math.abs(x)<8.44)return 1.64+T.MathUtils.clamp((8.54-Math.abs(x))*.54,0,.88);
 return 1.64+Math.min(0,Math.max(-.59,(Math.hypot(x,z)-7.68)*.466))}
function clearInputs(){keys.clear();stick.id=null;stick.x=stick.y=0;look.id=null;$('thumb').style.transform='';changed=true}
function hideHint(){$('hint').style.opacity=0}
function place(a,b){
 if($('area').textContent!==a)$('area').textContent=a;
 if($('place').textContent!==b)$('place').textContent=b
}
function setAction(text,fn){
 action=fn;$('interact').hidden=!fn;
 if(text!==$('interact').textContent)$('interact').textContent=text
}
let inspection=null;
const inspectionStops=[
 // Lateral offset, eye height, offset along the car, yaw and pitch in bay space.
 ['Underbody',0,1.04,1.96,0,.48],
 ['Front wheel',1.61,1.67,2.06,-.84,.224],
 ['Rear axle',.12,1.07,-2.03,-pi+.085,.53]
];
function canInspect(l){
 return !!(l?.occupied&&l.up&&l.group.position.y>=1.5499)
}
function inspect(){
 if(mode!=='walk'||!canInspect(target))return;
 const saved={bay:target,index:0,position:spawn.clone(),yaw,pitch};
 enter('inspect');inspection=saved;
 selectStation(0)
}
function selectStation(index){
 const {bay}=inspection;
 inspection.index=index;
 const [title,x,y,z,heading,tilt]=inspectionStops[index];
 const a=Math.floor((bay.number-1)/4)*pi/2;
 spawn.set(bay.x+x*Math.cos(a)+(z-3.3)*Math.sin(a),y,bay.z-x*Math.sin(a)+(z-3.3)*Math.cos(a));
 yaw=heading-a;pitch=tilt;
 workLight.value=index===1?.56:2.45;
 const next=(index+1)%inspectionStops.length;
 place('Bay '+String(bay.number).padStart(2,'0')+' / '+(index+1)+' of 3',title);
 setAction('Next · '+inspectionStops[next][0],()=>selectStation(next));
 changed=true
}
function leaveInspection(){
 if(!inspection)return;
 const saved=inspection;
 go(saved.position.x,saved.position.z,saved.yaw,saved.pitch)
}
// Parked classics have two fixed eye positions. Coordinates are relative to
// the floor of the same car that is visible outside, including plinth height.
let parked=null,cockpit=null;
function seatAvailable(l){
 return !!(l?.occupied&&!l.up&&l.group.position.y===0)
}
function sit(){
 if(mode!=='walk'||!parked||(parked.lift&&!seatAvailable(parked.lift)))return;
 const saved={position:spawn.clone(),yaw,pitch,car:parked};
 enter('seat');cockpit=saved;chooseSeat(false)
}
function chooseSeat(passenger){
 const {car}=cockpit,a=car.angle,x=passenger?-.338:.338,z=-.341;
 spawn.set(car.x+x*Math.cos(a)+z*Math.sin(a),car.y+[1.151,1.222,1.067,1.362][car.variant],
   car.z-x*Math.sin(a)+z*Math.cos(a));
 yaw=pi-a+(passenger?-.53:.108);pitch=passenger?-.34:-.393;
 place(car.title,passenger?'Passenger seat':'Driver’s seat');
 setAction(passenger?'Driver’s seat':'Passenger seat',()=>chooseSeat(!passenger));
 changed=true
}
function stepOut(){
 const c=cockpit;
 if(c)go(c.position.x,c.position.z,c.yaw,c.pitch)
}
function enter(m){
 level=0;ride=null;target=null;threshold=null;$('door').hidden=true;
 cockpit=null;parked=null;eyes=0;
 workLight.value=0;inspection=null;
 dir.close();clearInputs();hideHint();mode=m;
 $('stick').hidden=m!=='walk';$('walk').hidden=m==='walk';
 paceCar.visible=m==='lap'&&rideView==='chase';
 $('aerial').querySelector('span').textContent=m==='aerial'?'Return to ground':'Aerial view';
 $('aerial').setAttribute('aria-label',$('aerial').querySelector('span').textContent);
 $('walk').textContent=m==='seat'?'Step out':m==='inspect'?'Back to bay':m==='lap'?'Exit lap':'Return to the Commons';
 setAction('',null);canvas.focus({preventScroll:true});changed=true
}
function go(x,z,angle=0,tilt=.04){
 enter('walk');spawn.set(x,height(x,z),z);yaw=angle;pitch=tilt
}
function toBay(n){
 const l=lifts[n-1],a=Math.floor((n-1)/4)*pi/2;
 go(l.x+Math.sin(a)*2.1+Math.cos(a)*1.14,l.z+Math.cos(a)*2.1-Math.sin(a)*1.14,-a-.20,.055)
}
// The ground floor of a hall, in its own space: x -24..24, z -53..-33, the shop at x below 0.
function roomAt(g,x,z){
 const a=g*pi/2,u=x*Math.cos(a)-z*Math.sin(a),v=x*Math.sin(a)+z*Math.cos(a);
 if(Math.abs(u)>23.9||v>-33.1||v<-52.8||u<0)return null;
 if(v<-47.2)return ['Parts and service office','Office','Restroom','Restroom','Accessible restroom','Office'][[4.9,9.1,12.9,16.7,19.3,99].findIndex(e=>u<e)];
 if(v<-44.9)return 'Corridor';
 const first=g%2===0;
 if(first?u<9:u>14.8)return 'Ground floor classroom';
 return (first?u>19.6:u>11)?'Waiting room':'Reception'
}
// A spot in hall i, given in that hall's own space.
function inHall(i,x,z,turn,tilt){const a=i*pi/2;go(x*Math.cos(a)+z*Math.sin(a),z*Math.cos(a)-x*Math.sin(a),turn-a,tilt)}
const roomStops={shop:[0,-17.9,-42.3,pi/2,.09],lobby:[0,11.6,-34.7,.72,.3],waiting:[0,19.2,-42.6,2.4,.03],reception:[1,10.4,-43.2,-1.05,.08],lesson:[0,1.2,-34.6,.75,-.02],office2:[0,5.5,-48.0,.55,-.08],restroom:[0,12.2,-48.75,-.62,-.03]};
function toRoom(key){inHall(...roomStops[key])}
function toLecture(from='aisle'){const v={aisle:[0,11.35,0,-.03],floor:[-5.6,2.6,.95,.10],row:[-8.9,4.55,1.02,.02]}[from]||[0,11.35,0,-.03];go(...lecture.view(...v))}
function front(){go(-9.5,-15.34,.395,.312)}
function pool(){go(.45,14.3,-3.101,.025)}
function stage(){go(0,28.5,0,-.063)}
const levelNames=['Headquarters',subjects[0],'Executive offices','Helipad'];
function toFloor(i){
 const [x,z,a,t]=[null,[4.8,-43.06,-2.29,-.09],[-12.1,-42.32,-2.475,-.12],[2.55,-32.55,3.286,-.13]][i];
 enter('walk');level=i;
 spawn.set(x,height(x,z),z);yaw=a;pitch=t
}
// Room 0 is the gallery outside the middle classroom.
function toClass(i,room=0){
 const s=academy[i],[x,z]=s.stop(room);
 enter('walk');level=i+3;
 spawn.set(x,height(x,z),z);yaw=-s.angle;pitch=room?.03:.06
}
function groundFloor(){level>3?toGarage(level-3):front()}
function toGarage(i){if(i===2)return go(11.68,25.12,pi,.133);let a=i*pi/2;go(-Math.sin(a)*25,-Math.cos(a)*25,-a,.133)}
function bridge(){go(...approach.bridge)}
function bridgeView(){go(...approach.bridgeView)}
// The elevator carries the visitor in its cab. Looking around stays free during the ride.
function rideElevator(i,up){
 if(ride)return;
 clearInputs();hideHint();
 ride={...stairs.path(i,up),i,t:0,sx:spawn.x,sz:spawn.z};level=0;
 ride.cab3.position.y=ride.from;changed=true
}
function stairsView(){const [x,z]=stairs.foot(2);go(x+14.1,z-8.7,-2.3,.22)}
// On a tall phone screen, turn to bring one lettered wall and the tower into view together.
function toStrip(){go(...strip.view)}
function toFinish(){go(...strip.finish)}
function toTrail(){go(...trail.view)}
function toRocks(){go(...trail.rocks)}
function entrance(){const [x,z,a,t]=approach.entrance;go(x,z,camera.aspect<1?-.36:a,t)}
function toReferenceWorkshop(){go(...referenceWorkshop.view)}
function toParking(){go(144,295,-Math.PI/2,.06)}
function toCircuitGate(){go(118,-42,-Math.PI/2,.06)}
function commons(){go(0,9.68,0,.074)}
function sky(){enter('aerial');orbit=.5;elevation=.74;zoom=1.8}
function drive(){enter('lap');lap=.965;remaining=1;lapPaused=false;rideView='driver'}
function adjustDoor(){
 if(mode!=='walk'||!threshold||level)return;
 const door=threshold.door;
 if(door.open&&door.near(spawn.x,spawn.z,.42))return;
 door.open=!door.open;changed=true
}
$('door').onclick=()=>{hideHint();adjustDoor()};
function location(){
 threshold=level||ride||surfaceAt(spawn.x,spawn.z)!==null?null:nearDoor(spawn.x,spawn.z);
 const control=$('door');
 control.hidden=!threshold;
 if(threshold){
   const door=threshold.door;
   control.disabled=door.open&&door.near(spawn.x,spawn.z,.42);
   const label=control.disabled?'Clear doorway':(door.open?'Close':'Open')+' door '+String(threshold.number).padStart(2,'0');
   if(control.textContent!==label)control.textContent=label
 }
 if(level>3){
   const i=level-3,r=academy[i].room(spawn.x,spawn.z),next=r%3+1;
   place(subjects[i],r?'Classroom '+r:'Classroom floor');
   $('walk').hidden=false;$('walk').textContent='Ground floor';
   setAction('Classroom '+next,()=>toClass(i,next));return
 }
 if(level){
   const next=level%3+1;
   place('Champion University',levelNames[level]);
   $('walk').hidden=false;$('walk').textContent='Ground floor';
   setAction(levelNames[next],()=>toFloor(next));return
 }
 let x=spawn.x,z=spawn.z,r=Math.hypot(x,z),g=Math.abs(z)>Math.abs(x)?(z<0?0:2):(x<0?1:3),axis=Math.max(Math.abs(x),Math.abs(z)),cross=Math.min(Math.abs(x),Math.abs(z));
 if(ride){target=parked=null;$('walk').hidden=true;place(subjects[ride.i],'Elevator');setAction('',null);return}
 const lift=stairs.call(x,z,spawn.y-1.64),step=stairs.surface(x,z)!==null?stairs.on(x,z):null;
 if(lift||step){
   const i=lift?lift.i:step[0];
   target=parked=null;$('walk').hidden=true;place(subjects[i],lift?'Elevator':'Stairs');
   if(lift)setAction(lift.up?'Ride up to the classrooms':'Ride down to the Commons',()=>rideElevator(lift.i,lift.up));else setAction('',null);
   return
 }
 if(lecture.near(x,z)<27){
   const inside=lecture.near(x,z)<12.9;
   target=parked=null;$('walk').hidden=true;place('Champion University','Lecture hall');
   setAction(inside?'Back to the Commons':'Go inside',inside?commons:()=>toLecture());return
 }
 if(referenceWorkshop.inside(x,z)){
   target=parked=null;$('walk').hidden=true;place('Champion University','Automotive Training Workshop');
   setAction('Parking',toParking);return
 }
 const road=approach.name(x,z);
 if(road){
   target=parked=null;$('walk').hidden=true;place('Champion University',road);
   if(road==='Circuit service road')setAction('Circuit entry',toCircuitGate);
   else if(road==='Workshop driveway')setAction('Training workshop',toReferenceWorkshop);
   else if(road==='Parking access')setAction('Training workshop',toReferenceWorkshop);
   else if(z>150)setAction('Bridge over the race track',bridge);else setAction('Main entrance',entrance);
   return
 }
 const run=strip.name(x,z);
 if(run){
   target=parked=null;$('walk').hidden=true;place('Champion University',run);
   if(z>300)setAction('Finish line',toFinish);else setAction('Start line',toStrip);
   return
 }
 const rough=trail.name(x,z);
 if(rough){
   target=parked=null;$('walk').hidden=true;place('Champion University',rough);
   if(spawn.y>7)setAction('Rock garden',toRocks);else setAction('Top of the hill',toTrail);
   return
 }
 if(Math.abs(x-27)<14&&z>74&&z<88){
   target=parked=null;$('walk').hidden=true;place('Champion University','Bridge over the race track');
   setAction('Walk onto the bridge',bridge);return
 }
 let nearest=null,distance=4.35;
 for(let l of lifts){const d=Math.hypot(l.x-x,l.z-z);if(d<distance){nearest=l;distance=d}}
 target=nearest;
 parked=null;
 if(seatAvailable(nearest)){
   const l=nearest,a=Math.floor((l.number-1)/4)*pi/2;
   parked={x:l.x-3.3*Math.sin(a),y:.075,z:l.z-3.3*Math.cos(a),angle:a,lift:l,variant:(l.number-1)%4,title:'Bay '+String(l.number).padStart(2,'0')};
 }else if(!nearest){
   const item=exhibits.find(e=>Math.hypot(x-e.x,z-e.z)<(e.hero?6.45:5.9));
   if(item)parked={...item,angle:item.hero?hero.rotation.y:item.angle,y:item.hero?-.071:.219}
 }
 const option=canInspect(nearest)?'Inspect car':parked?'Sit inside':'';
 $('walk').hidden=!option;
 if(option&&$('walk').textContent!==option)$('walk').textContent=option;
 if(nearest){
   let n=nearest.number,up=!!nearest.up;
   place(garageNames[g],'Bay '+String(n).padStart(2,'0'));
   // A bay without a lift offers the way to the next one.
   if(nearest.fitted===false)setAction('Bay '+String(n%lifts.length+1).padStart(2,'0'),()=>toBay(n%lifts.length+1));
   else setAction((up?'Lower':'Raise')+' lift '+String(n).padStart(2,'0'),()=>{nearest.up=!nearest.up;changed=true});
 }else if(r<9.85){
   place('Champion University','The Commons');
   if(exhibits.some(e=>e.hero))setAction(playing?'Pause turntable':'Spin turntable',()=>{playing=!playing;changed=true});else setAction('',null);
 }else if(Math.hypot(x+13.29,z-3.47)<3.9){place('The Commons','Pit Lane Coffee');setAction('',null)
 }else if(Math.hypot(x-12.84,z+3.5)<3.5){place('The Commons','Billiards');setAction('',null)
 }else if(z< -12&&z> -31.8&&Math.abs(x)<11){
   place('Champion University','Headquarters');setAction('Enter offices',()=>toFloor(1))
 }else if(z>26.04&&z<31.04&&Math.abs(x)<8.44){
   place('The Commons','Stage');setAction('Pool terrace',pool)
 }else if(z>=12.5&&z<=26.04&&Math.abs(x)<11){
   place('The Commons','Pool terrace');setAction('Take the stage',stage)
 }else if(axis>24.5&&axis<=54&&cross<24){
   const room=roomAt(g,x,z);
   place(room?'Garage '+'ABCD'[g]+' · '+garageNames[g]:'Garage '+ 'ABCD'[g],room||garageNames[g]);
   if(room)setAction('Visit the shop',()=>toBay([2,7,12,13][g]));
   else if(g&&axis<31.2)setAction(subjects[g]+' · upstairs',()=>toClass(g));
   else setAction('Visit the shop',()=>toRoom('shop'))
 }else if(axis>54){
   place('Champion University','Champion Circuit');setAction('Ride a lap',drive)
 }else{
   const item=exhibits.find(e=>!e.hero&&Math.hypot(x-e.x,z-e.z)<5.9),stand=plaza.spots.find(s=>Math.hypot(x-s.x,z-s.z)<10.4);
   if(item){place('Classic collection',item.title);setAction('',null)}
   else if(stand){place('The Commons',stand.title);setAction('',null)}
   else {place('Champion University',r<=17.4?'The Commons':'Gallery walk');setAction('',null)}
 }
}
let reduceNextDraw=false,again=false;
// One frame: straight to the screen on the lean renderer, through the finishing steps (light-finish.js) on all others.
function draw(){
 if(finish&&finish.draw(scene,camera,balance)!==false)return;
 if(finish){finish=null;api.toLight?.(null)}
 renderer.render(scene,camera)
}
function project(){
 if(reduceNextDraw){reduceNextDraw=false;recoverGraphics(false)}
 const fov=mode==='seat'?(camera.aspect<1?88:73):(camera.aspect<1?77:61),near=mode==='aerial'?3:.095;
 if(fov!==camera.fov||near!==camera.near){camera.fov=fov;camera.near=near;camera.updateProjectionMatrix()}
 scene.fog.density=mode==='aerial'?.0005:.0007;
 $('zoom').hidden=mode!=='aerial';
 if(mode==='walk'||mode==='inspect'||mode==='seat'){
   camera.position.copy(spawn);camera.rotation.order='YXZ';camera.rotation.set(pitch,-yaw,0,'YXZ');if(mode==='walk')location()
 } else if(mode==='aerial'){
   let dist=zoom*Math.max(142/Math.max(.35,camera.aspect),camera.aspect<1?183:230);
   // Past the first zoom stop the view slides south to take in the boulevard and the main entrance.
   const wide=Math.max(0,zoom-1),cx=wide*38,cz=9*zoom+wide*185;
   camera.position.set(cx+Math.sin(orbit)*Math.cos(elevation)*dist,Math.sin(elevation)*dist,cz+Math.cos(orbit)*Math.cos(elevation)*dist);camera.lookAt(cx,0,cz);
   place('Champion University','Campus overview');setAction('Ride a lap',drive)
 } else {
   let p=curve.getPointAt(lap),f=curve.getTangentAt(lap);
   paceCar.position.copy(p);paceCar.rotation.y=Math.atan2(f.x,f.z);
   let chase=rideView==='chase';
   if(chase){camera.position.copy(curve.getPointAt((lap+1-7.75/length)%1));camera.position.y+=3.07}
   else {camera.position.copy(p);camera.position.y+=1.27}
   const aim=curve.getPointAt((lap+(chase?6.6:10)/length)%1);aim.y+=chase?.88:1.16;camera.lookAt(aim);
   place('Champion Circuit',remaining===0?'Lap complete':Math.round((1-remaining)*length)+' / '+Math.round(length)+' m');
   setAction(remaining===0?'Ride again':(lapPaused?'Resume lap':'Pause lap'),()=>{if(remaining===0)drive();else lapPaused=!lapPaused;changed=true})
 }
 trail.root.visible=trail.shown(camera.position);
 if(plaza.nearBy?.(camera.position))sunlight.dirty();
 again=nearProps(propSets,camera);
 if(renderer.shadowMap.enabled&&sunlight.follow(camera.position,mode==='aerial'?0:Math.atan2(-camera.matrixWorld.elements[8],camera.matrixWorld.elements[10]),mode==='aerial',shades()))again=true;
 lifts.show(camera.position);lecture.show(camera.position);
 selectDetail(camera.position);
 prepareBatches?.(simpleMaterials);
}
function scaleOverview(f){zoom=T.MathUtils.clamp(zoom*f,.21,1.8);changed=true}
$('near').onclick=()=>scaleOverview(.74);$('far').onclick=()=>scaleOverview(1/.74);
canvas.addEventListener('wheel',e=>{if(mode==='aerial'){e.preventDefault();scaleOverview(Math.exp(e.deltaY*.001))}},{passive:false});
$('interact').onclick=()=>{hideHint();action?.()};
$('walk').onclick=()=>level?groundFloor():mode==='inspect'?leaveInspection():mode==='seat'?stepOut():mode==='walk'?(parked?sit():inspect()):commons();$('aerial').onclick=()=>mode==='aerial'?commons():sky();
$('close').onclick=()=>dir.close();
dir.addEventListener('click',e=>{if(e.target===dir){const rect=dir.getBoundingClientRect();if(e.clientX<rect.left||e.clientX>rect.right||e.clientY<rect.top||e.clientY>rect.bottom)dir.close()}});
dir.addEventListener('close',()=>{clearInputs();canvas.focus({preventScroll:true})});
function drawMap(){
 let c=$('plan').getContext('2d');c.setTransform(1,0,0,1,0,0);c.clearRect(0,0,880,528);
 c.translate(440,257);c.scale(3.39,2.18);
 c.beginPath();for(let pt of centerline)c.lineTo(pt.x,pt.z);c.closePath();c.strokeStyle='#80919b';c.lineWidth=10;c.stroke();
 c.strokeStyle='#0c1923';c.lineWidth=6.5;c.stroke();c.strokeStyle='#e2c8a0';c.setLineDash([2,2]);c.lineWidth=.6;c.stroke();c.setLineDash([]);
 for(let j=0;j<4;j++){
   c.save();c.rotate(-j*pi/2);c.fillStyle='#8c9aa3';c.fillRect(-26,-58,52,25);c.fillStyle='#b12633';
   for(let i=0;i<4;i++)c.fillRect(i*6.2-25,-38,4.5,5);c.fillStyle='#dfe4e7';c.fillRect(1,-38,23,5);
   c.fillStyle='#69808e';c.fillRect(-3,-33,6,18);c.restore()
 }
 // Arrival loop, ramp, bridge and the road out to the main entrance.
 c.fillStyle='#69808e';c.beginPath();c.arc(-56,71,10,0,tau);c.fill();c.fillRect(-46,67.5,6,7);c.fillRect(-42,66,80,10);c.fillRect(38,65.5,13.5,14.5);c.fillRect(40.5,104.5,11,20);
 c.fillStyle='#eee2d1';c.fillRect(40.5,80,11,24.5);
 c.fillStyle='#b42333';c.beginPath();c.arc(0,0,24,0,tau);c.fill();
 c.fillStyle='#59dce5';c.fillRect(-6.5,18.24,13,6.56);
 c.fillStyle='#eee2d1';c.fillRect(-7,26,14,5);
 c.save();c.scale(1,3.39/2.18);c.fillStyle='#fff';c.textAlign='center';c.textBaseline='middle';c.font='bold 8.6px Arial';
 for(let i=0;i<4;i++){let a=i*pi/2;c.fillText('ABCD'[i],-Math.sin(a)*45,-Math.cos(a)*30.6)}
 c.font='bold 6.95px Arial';c.fillText('COMMONS',0,0);
 // Each building carries the subject taught on its classroom floor.
 c.font='bold 3.5px Arial';c.fillStyle='#ffe2b8';
 for(let i=0;i<4;i++){let a=i*pi/2;c.fillText(subjects[i].toUpperCase(),-Math.sin(a)*45,-Math.cos(a)*30.6+7.2,40)}
 c.textAlign='left';c.fillText('BRIDGE',54,60.5);c.fillText('MAIN ENTRANCE',54,76.2);c.textAlign='center';
 c.restore();
 if(mode!=='aerial'){let p=mode==='lap'?paceCar.position:spawn;c.translate(p.x,p.z);c.scale(1,3.39/2.18);c.rotate(mode==='lap'?pi-paceCar.rotation.y:yaw);c.beginPath();c.moveTo(0,-5.5);c.lineTo(-3.8,4.2);c.lineTo(0,2.6);c.lineTo(3.8,4.2);c.closePath();c.lineWidth=1.4;c.strokeStyle='#0c1923';c.stroke();c.fillStyle='white';c.fill()}
}
function directory(){clearInputs();hideHint();drawMap();dir.showModal()}
$('map').onclick=directory;
for(const [code,title,fn] of [['C',subjects[2],()=>toClass(2)],['B',subjects[1],()=>toClass(1)],
 ['A',subjects[0],()=>toFloor(1)],['D',subjects[3],()=>toClass(3)],
 ['','The Commons',commons],...plaza.spots.map(s=>['',s.title,()=>go(...s.view)]),['','Stairs and elevator',stairsView],['','Main entrance',entrance],['','Parking',toParking],['','Automotive Training Workshop',toReferenceWorkshop],['','Circuit entry gate',toCircuitGate],['','Bridge over the race track',bridgeView],['','Drag strip',toStrip],['','4x4 area',toTrail],['','Ride a lap',drive],
 ['','Pool terrace',pool],['','Stage',stage],['','Lecture hall',()=>toLecture()],['','Bay doors',()=>go(-21,-31.23,0,.148)],['','Reception',()=>toRoom('reception')],['','Waiting room',()=>toRoom('waiting')],['','Hanging engine',()=>toRoom('lobby')],['','Ground floor classroom',()=>toRoom('lesson')],['','Service office',()=>toRoom('office2')],['','Restrooms',()=>toRoom('restroom')],
 ['01','Headquarters',front],
 ['03','Executive offices',()=>toFloor(2)],['R','Helipad',()=>toFloor(3)],
 ['','Pit Lane Coffee',()=>go(-9.83,3.35,-Math.PI/2,-.08)],['','Billiards',()=>go(10.1,-3.44,Math.PI/2,-.205)],...garageNames.map((n,i)=>['ABCD'[i],n,()=>toGarage(i)])]){
 const b=document.createElement('button');if(code){let s=document.createElement('b');s.textContent=code;b.append(s)}b.append(title);b.onclick=fn;$('places').append(b)
}
$('bay').add(new Option('Choose a bay…',''));
for(let l of lifts)$('bay').add(new Option('Bay '+String(l.number).padStart(2,'0')+(l.occupied?' · Classic car':''),l.number));
$('bay').onchange=()=>{if($('bay').value)toBay(+$('bay').value);$('bay').value=''};
addEventListener('blur',clearInputs);
addEventListener('keydown',e=>{
 if(!$('entry').hidden||dir.open||e.target.tagName==='SELECT'||e.metaKey||e.ctrlKey||e.altKey)return;
 let k=e.key.toLowerCase();
 if(k==='o'&&!e.repeat)adjustDoor();
 if(k==='m'&&!e.repeat)directory();if(k==='i'&&!e.repeat){if(parked)sit();else inspect()}if(k==='escape'&&level)groundFloor();else if(k==='escape'&&mode!=='walk')mode==='inspect'?leaveInspection():mode==='seat'?stepOut():commons();if(k==='e'&&!e.repeat)action?.();
 if(k.startsWith('arrow')||['a','s','w','d','shift'].includes(k)){e.preventDefault();hideHint();keys.add(k)}
});
addEventListener('keyup',e=>keys.delete(e.key.toLowerCase()));
canvas.onpointerdown=e=>{hideHint();look.id=e.pointerId;look.x=e.clientX;look.y=e.clientY;canvas.setPointerCapture(e.pointerId)};
canvas.onpointermove=e=>{
 if(look.id!==e.pointerId)return;
 let dx=e.clientX-look.x,dy=e.clientY-look.y;look.x=e.clientX;look.y=e.clientY;
 if(mode==='aerial'){orbit-=dx*.005;elevation=T.MathUtils.clamp(elevation+dy*.004,.15,1.54)}
 else if(mode==='walk'||mode==='inspect'||mode==='seat'){yaw+=dx*.0046;pitch=T.MathUtils.clamp(pitch-dy*.0046,-1.35,1.42)}changed=true
};
canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=e=>{if(e.pointerId===look.id)look.id=null};
const pad=$('stick');function tiltStick(e){
 if(e.pointerId!==stick.id)return;
 const r=pad.getBoundingClientRect(),x=(e.clientX-r.left-r.width/2)/(.34*r.width),y=(e.clientY-r.top-r.height/2)/(.34*r.height),d=Math.max(1,Math.hypot(x,y));
 stick.x=x/d;stick.y=-y/d;$('thumb').style.transform='translate('+stick.x*r.width*.29+'px,'+(-stick.y*r.height*.29)+'px)';
}
pad.onpointerdown=e=>{hideHint();stick.id=e.pointerId;pad.setPointerCapture(e.pointerId);tiltStick(e)};
pad.onpointermove=tiltStick;pad.onpointerup=pad.onpointercancel=pad.onlostpointercapture=()=>{stick.id=null;stick.x=stick.y=0;$('thumb').style.transform=''};
function walk(dt){
 let f=(keys.has('w')||keys.has('arrowup')?1:0)-(keys.has('s')||keys.has('arrowdown')?1:0)+stick.y;
 let b=+keys.has('d')-keys.has('a')+stick.x;
 if(keys.has('arrowright')||keys.has('arrowleft')){yaw+=(+keys.has('arrowright')-keys.has('arrowleft'))*dt*1.78;changed=true}
 if(!f&&!b)return;
 let step=dt*(keys.has('shift')?6.9:3.75)/Math.max(1,Math.hypot(f,b));
 let dx=(Math.sin(yaw)*f+Math.cos(yaw)*b)*step,dz=(-Math.cos(yaw)*f+Math.sin(yaw)*b)*step;
 if(walkable(spawn.x+dx,spawn.z))spawn.x+=dx;
 if(walkable(spawn.x,spawn.z+dz))spawn.z+=dz;
 // The gallery door joins the stair landing to the classroom floor.
 if(level>3&&stairs.outside(level-3,spawn.x,spawn.z))level=0;
 else if(!level&&Math.abs(spawn.y-1.64-stairs.F)<.05){const i=stairs.inside(spawn.x,spawn.z);if(i)level=i+3}
 spawn.y=height(spawn.x,spawn.z);changed=true
}
let last=performance.now(),lastRender=0;
// How long a frame takes while one follows another. Too long, and the picture gets a little less sharp; if that
// is not enough the lean renderer takes over.
let beat=0,gaps=[];
function pace(now){
 const gap=now-beat;if(beat&&gap<500&&!requestFull){if(gaps.push(gap)===30){
  // The middle one of thirty: a hitch while something loads says nothing about speed.
  const mean=gaps.sort((a,b)=>a-b)[15];gaps=[];
  if(mean>44&&pixelBudget>620000){pixelBudget=Math.max(600000,pixelBudget*(mean>80?.5:.7));size()}
  else if(mean>75&&!prepareBatches){lightGraphics();recoveryMaterials(api,workLight);simpleMaterials=true}
 }}else if(gap>=500)gaps=[];
 beat=now
}
// Eyes open up indoors, the way they do when someone steps in out of the sun: as far as the measured light says.
let eyes=0;const balance=[1,1,1];
// The rooms of the halls and the lecture hall carry their own baked light (rooms.js). How far the eyes open in each, and
// what they take out of its lamps (red, green, blue), was measured in pictures of every room, four ways round.
const cool=[.94,1,1.10],ROOMS={Shop:[2.4,[.98,1,1.03]],Reception:[3.4,cool],'Waiting room':[3.4,cool],'Ground floor classroom':[1.6,[1,1,1]],Corridor:[3.7,[.90,1,1.17]],Office:[1.95,[.97,1,1.05]],'Parts and service office':[1.95,[.97,1,1.05]],Restroom:[2.3,cool],'Accessible restroom':[2.3,cool],Lecture:[3.6,cool]};
function inRooms(){
 if(mode==='aerial'||mode==='lap')return null;
 const {x,z,y}=spawn;if(lecture.near(x,z)<12.6&&y<9)return ROOMS.Lecture;
 for(let i=0;i<4;i++){const a=i*pi/2,p=x*Math.cos(a)-z*Math.sin(a),q=x*Math.sin(a)+z*Math.cos(a);if(Math.abs(p)<24&&q<-33.2&&q>-53&&y<7.3)return ROOMS[roomAt(i,x,z)]||ROOMS.Shop}
 return null
}
// Where someone looks counts as much as where they stand: from a sunny landing the dark classroom behind the open door
// opens up before they are in it. As far as they could walk that way, seven metres at most. In the open it counts less,
// and a bright spot ahead never darkens the room.
function ahead(){
 const dx=Math.sin(yaw),dz=-Math.cos(yaw);let d=0;while(d<7&&walkable(spawn.x+dx*(d+1),spawn.z+dz*(d+1)))d++;
 return d<3?null:brightness(spawn.x+dx*d,spawn.y,spawn.z+dz*d)
}
function adapt(dt){
 const roomy=inRooms(),at=roomy||mode==='aerial'||mode==='lap'?null:brightness(spawn.x,spawn.y,spawn.z),there=at&&mode==='walk'&&ahead(),part=at?.much<.65?.75:.3,here=there?Math.min(at.much,at.much**(1-part)*there.much**part):at?.much,want=roomy?roomy[0]:!at?2.05:Math.min(11,Math.max(1.75,2.05*Math.pow(here,-.7)*(1+5*Math.max(0,.2-here))));
 // They get used to the colour of the lamps as well, half way.
 const white=roomy?.[1]||at?.white||[1,1,1];let turning=false;for(let i=0;i<3;i++){const gap=white[i]-balance[i];if(Math.abs(gap)>.002){balance[i]+=!eyes||reduced||!dt?gap:gap*Math.min(1,dt*2.6);turning=true}}if(turning)changed=true;
 if(!eyes||reduced||!dt)eyes=want;else if(Math.abs(want-eyes)>.004)eyes+=(want-eyes)*Math.min(1,dt*2.6);else eyes=want;
 if(renderer.toneMappingExposure!==eyes){renderer.toneMappingExposure=eyes;changed=true}
}
function frame(now){
 // Cap walking to avoid stepping through walls. A lift can safely travel
 // its full remaining stroke between draws on a slow graphics device.
 const elapsed=Math.max(0,(now-last)/1000),dt=Math.min(.08,elapsed);
 last=now;
 if(!dir.open&&!document.hidden&&($('entry')?.hidden??true)){
  if(ride){
   // Step in, rise or sink with the cab, step out.
   ride.t+=Math.min(.25,elapsed);
   const ease=(a,b)=>{const t=Math.min(1,Math.max(0,(ride.t-a)/(b-a)));return t*t*(3-2*t)};
   const inT=ease(0,.7),liftT=ease(.7,4.4),outT=ease(4.4,5.1),y=ride.from+(ride.to-ride.from)*liftT;
   const from=outT>0?ride.cab:[ride.sx,ride.sz],to=outT>0?ride.end:ride.cab,k=outT>0?outT:inT;
   spawn.set(from[0]+(to[0]-from[0])*k,1.64+y,from[1]+(to[1]-from[1])*k);ride.cab3.position.y=y;changed=true;
   if(ride.t>=5.1){const end=ride.end;ride=null;spawn.set(end[0],height(end[0],end[1]),end[1])}
  }else if(mode==='walk')walk(dt);
  if(mode==='inspect'||mode==='seat'){
   const dx=Number(keys.has('arrowright'))-Number(keys.has('arrowleft'));
   const dy=Number(keys.has('arrowup'))-Number(keys.has('arrowdown'));
   if(dx||dy){yaw+=dx*dt*1.58;pitch=T.MathUtils.clamp(pitch+dy*dt*1.32,-1.35,1.42);changed=true}
  }
  if(mode==='lap'&&!lapPaused&&remaining>0){
   let d=Math.min(remaining,dt*speed/length);remaining-=d;lap=(lap+d)%1;changed=true
  }
  const travel=reduced?1.55:.92*elapsed;
  for(const l of lifts){
   if(l.door.step(reduced?4:Math.min(.22,elapsed),mode==='walk'&&!level?spawn:null)){
     changed=true;
     if(l.door.clearance===0||l.door.clearance>4.65)sunlight.dirty()
   }
   const y=l.up?1.55:0,g=l.group,remainingY=y-g.position.y;
   if(remainingY===0)continue;
   if(Math.abs(remainingY)<=travel+.00001){
    g.position.y=y;
    sunlight.dirty()
   }else g.position.y+=Math.sign(remainingY)*travel;
   l.shade?.(g.position.y);changed=true
  }
  if(!reduced&&!compact&&!simpleMaterials&&mode==='walk'&&Math.abs(spawn.x)<14&&spawn.z>11&&spawn.z<31){
    poolTime.value=now*.001;if(now-lastRender>49)changed=true
  }
  if(playing&&exhibits.some(e=>e.hero)&&mode==='walk'&&Math.hypot(spawn.x,spawn.z)<20){hero.rotation.y+=dt*.105;if(now-lastRender>42)changed=true}
  // Moving pieces are drawn at 30 pictures a second at most, 15 on phones.
  if(api.animate.length&&!reduced){let moved=false;for(const f of api.animate)if(f(now*.001,dt,spawn)!==false)moved=true;if(moved&&now-lastRender>(compact?66:33))changed=true}
  adapt(dt);if(changed){project();draw();pace(now);lastRender=now;changed=again}else beat=0;
 }
 requestAnimationFrame(frame)
}


// Open the requested stop on the first GPU draw, including direct garage links.
// Allow the local textures to arrive without blocking indefinitely on slow networks.
await Promise.race([mapsReady,new Promise(resolve=>setTimeout(resolve,950))]);
// The ground-floor rooms and the lecture hall. A visitor whose first stop is inside one waits for it.
const roomOptions={version:stamp,anisotropy:compact?2:8,changed:()=>{changed=true}};
const roomsReady=Promise.all([lifts.rooms(roomOptions),lecture.rooms(roomOptions)]).then(()=>{changed=true}).catch(e=>console.warn('Rooms did not load',e));
export const rooms=roomsReady;
if(requestLight)recoverGraphics();
export const firstStop=$('entry').dataset?.view || 'commons';
// A report link can ask for one exact place. entry.js passes it in data-see.
if(!($('entry').dataset?.see&&see($('entry').dataset.see)))openStop(firstStop);
if(/^(garage|cockpit|lobby|reception|waiting|lesson|office2|restroom|lecture)$/.test(firstStop)||$('entry').dataset?.see)await Promise.race([roomsReady,new Promise(r=>setTimeout(r,20000))]);
// Every shader is built side by side before the first draw, so the first steps do not stutter. They are built for
// the light target of the finishing steps, not for the screen.
if(finish&&renderer.compileAsync){
 const target=new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType});renderer.setRenderTarget(target);
 try{const all=renderer.compileAsync(scene,camera);renderer.setRenderTarget(null);await Promise.race([all,new Promise(r=>setTimeout(r,12000))])}catch(e){}finally{renderer.setRenderTarget(null);target.dispose()}
}
progress();adapt(0);project();draw();changed=again;
// Wait for the first complete frame before revealing the canvas.
const context=renderer.getContext();
// A GPU fence lets the browser keep responding to the still tour while the
// first frame is in flight. Avoid a synchronous framebuffer copy on phones.
const fence=context.fenceSync?.(context.SYNC_GPU_COMMANDS_COMPLETE,0);
if(fence){
 context.flush();
 try{
   const started=performance.now();
   while(!context.isContextLost()&&context.clientWaitSync(fence,0,0)===context.TIMEOUT_EXPIRED){
     if(performance.now()-started>60000)break;
     await new Promise(resolve=>setTimeout(resolve,24));
   }
 }finally{context.deleteSync(fence)}
}
// Keep a recoverable module even if the initial frame lost the context.
if(context.isContextLost())$('entry').dataset.interrupted='true';
// The first draw is mostly the driver building its programs, which says nothing about speed. Time a second one.
if(!requestFull&&!requestLight&&!context.isContextLost()){
 const from=performance.now();changed=true;project();draw();const px=new Uint8Array(4),W=context.drawingBufferWidth,H=context.drawingBufferHeight;let light=0;
 for(const [u,v] of [[.5,.5],[.2,.3],[.8,.3],[.5,.9],[.3,.7]]){context.readPixels(Math.floor(u*W),Math.floor(v*H),1,1,context.RGBA,context.UNSIGNED_BYTE,px);light+=px[0]+px[1]+px[2]}
 // A graphics driver that cannot do the finishing steps leaves the page black. Then the picture goes straight to the screen.
 if(finish&&light===0){finish=null;api.toLight?.(null);draw()}
 const took=performance.now()-from;if(took>1200)reduceNextDraw=true;else if(took>160){pixelBudget*=.5;size()}
}
$('load').hidden=true;
if(coarse||innerWidth<=800)$('hint').textContent='Drag to look around · Use the joystick to walk';
setTimeout(hideHint,6200);
requestAnimationFrame(frame);
// The finished furniture, plants and trees follow the first frame, one kind at a time.
export const furnished=typeof fetch==='function'&&typeof createImageBitmap==='function'?loadProps(api,propSets,{coarse,refresh:progress}).catch(()=>{}):null;

export function openStop(key){
 switch(key){
   case 'headquarters':front();break;
   case 'dvi':toClass(1,2);break;
   case 'advisor':toClass(2);break;
   case 'tools':toClass(3,2);break;
   case 'owner':toFloor(1);break;
   case 'classroom':toClass(2,2);break;
   case 'pool':pool();break;
   case 'office':toFloor(2);break;
   case 'roof':toFloor(3);break;
   case 'campus':sky();break;
   case 'entrance':entrance();break;
   case 'workshop':toReferenceWorkshop();break;
   case 'parking':toParking();break;
   case 'gate':toCircuitGate();break;
   case 'foodtruck':go(...plaza.spots[0].view);break;
   case 'electronics':go(...plaza.spots[1].view);break;
   case 'toolwall':go(...plaza.spots[2].view);break;
   case 'simulators':go(...plaza.spots[3].view);break;
   case 'stairs':stairsView();break;
   case 'bridge':bridgeView();break;
   case 'strip':toStrip();break;
   case 'trail':toTrail();break;
   case 'cockpit':
     if(seatAvailable(lifts[0]))go(-18.92,-34.05,-.298,.016);
     else go(2.9,3.8,-.652,-.11);
     location();sit();break;
   case 'garage':toRoom('shop');break;
   case 'lecture':toLecture();break;
   case 'lobby':case 'reception':case 'waiting':case 'lesson':case 'office2':case 'restroom':toRoom(key);break;
   case 'track':drive();break;
   case 'cafe':go(-9.68,2.28,-1.882,-.075);break;
   case 'billiards':go(9.71,-4.89,1.988,-.16);break;
   case 'detail':go(2.9,3.8,-.652,-.11);break;
   case 'gallery':go(10.56,4.08,-2.866,-.106);break;
   default:commons();break
 }
 $('hint').style.opacity=key==='commons'?1:0;
 setTimeout(hideHint,5200)
}

// One place, named in words a link can carry. Report links (render/see.cjs) and render/capture.cjs
// use the same words: a tour stop ("garage"), "go:x,z,turn,tilt", "aerial:turn,tilt,zoom",
// "toClass:hall,room", "toFloor:n", "toBay:n", "toGarage:n", "ride:lap".
// Returns false and moves nothing when the words are not understood.
export function see(where){
 const [name,list]=String(where).split(':');
 if(list===undefined){if(!/^\w+$/.test(name))return false;openStop(name);return true}
 const parts=list.split(','),n=parts.map(Number),whole=(v,low,high)=>Number.isInteger(v)&&v>=low&&v<=high;
 if(parts.some(p=>!/^-?(\d+\.?\d*|\.\d+)$/.test(p))||n.some(v=>Math.abs(v)>4000))return false;
 if(name==='go'&&n.length>=2&&n.length<=4)go(...n);
 else if(name==='aerial'&&n.length===3){sky();orbit=n[0];elevation=T.MathUtils.clamp(n[1],.15,1.54);zoom=T.MathUtils.clamp(n[2],.21,1.8)}
 else if(name==='toClass'&&n.length<=2&&whole(n[0],1,3)&&(n.length===1||whole(n[1],0,3)))toClass(...n);
 else if(name==='toFloor'&&n.length===1&&whole(n[0],1,3))toFloor(n[0]);
 else if(name==='toBay'&&n.length===1&&whole(n[0],1,lifts.length))toBay(n[0]);
 else if(name==='toGarage'&&n.length===1&&whole(n[0],0,3))toGarage(n[0]);
 else if(name==='ride'&&n.length===1&&n[0]>=0&&n[0]<1){drive();lap=n[0];lapPaused=true}
 else return false;
 hideHint();changed=true;return true
}

// Direct destinations for location links and render checks.
export const guide={go,toRoom,toLecture,toClass,toGarage,toFloor,toBay,sky,bridge,entrance,rideElevator,
 info(){changed=true;project();renderer.info.autoReset=false;renderer.info.reset();draw();renderer.info.autoReset=true;changed=false;return {triangles:renderer.info.render.triangles,calls:renderer.info.render.calls,textures:renderer.info.memory.textures,geometries:renderer.info.memory.geometries}},
 aerial(turn,tilt,scale){sky();orbit=turn;elevation=tilt;zoom=scale;changed=true},
 ride(at){drive();lap=at;lapPaused=true;changed=true},
 look(turn,tilt){yaw=turn;pitch=tilt;changed=true},
 // Render checks only: show or hide everything that uses one named material.
 toggle(name){scene.traverse(o=>{if(o.material?.name===name)o.visible=!o.visible});changed=true}};
