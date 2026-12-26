const fs=require('fs'),{createCanvas}=require('@napi-rs/canvas');
globalThis.window=globalThis;globalThis.innerWidth=450;globalThis.innerHeight=900;globalThis.devicePixelRatio=2;globalThis.matchMedia=q=>({matches:q.includes('pointer:coarse')});globalThis.addEventListener=()=>{};globalThis.Option=class{constructor(name,value){Object.assign(this,{name,value})}};
let ids=new Map(),update;
function element(id){if(!ids.has(id))ids.set(id,{style:{},addEventListener(){},append(){},add(){},setAttribute(){},querySelector(){return element('label')},focus(){},close(){this.open=false},showModal(){this.open=true}});return ids.get(id)}
globalThis.document={getElementById:element,createElement:(n)=>n==='canvas'?createCanvas(100,100):element(n),querySelector:element};
globalThis.requestAnimationFrame=fn=>{if(fn.name==='frame')update=fn;else setTimeout(fn,1)};
// Kev's own logo is the only one on the page: his picture, in every place that shows a brand, and no mark drawn beside it.
for(const f of ['index.html','campus.html']){
  const html=fs.readFileSync(f,'utf-8'),spots=html.split('class="brand"').length-1,crests=html.split('<div class="brand"><img src="./brand/crest.webp"').length-1;
  if(!spots||spots!==crests||!fs.existsSync('brand/crest.webp')||!fs.existsSync('brand/logo-original.jpg')){console.error('The logo on '+f+' is not the one in brand/.');process.exit(1)}
}
// Look-around pictures: each one belongs to a tour stop, is a full 360 by 180 degree
// picture with a power-of-two width, and was rendered from that stop's own eye position.
const entrySource=fs.readFileSync('entry.js','utf-8'),aroundSource=fs.readFileSync('around.js','utf-8'),panoSource=fs.readFileSync('render/pano.py','utf-8');
const tourStops=[...entrySource.match(/const stops=\[(.*)\];/)[1].matchAll(/\['(\w+)'/g)].map(m=>m[1]);
const betweenStops=aroundSource.includes('export const spots')?Object.keys(new Function('return '+aroundSource.match(/export const spots=(\{[^;]*\});/)[1])()):[];
const lookAround=[...aroundSource.match(/const around=\{([^}]*)\}/)[1].matchAll(/(\w+):\['([^']+)'/g)].map(m=>{
 const [,key,file]=m,b=fs.readFileSync(file);
 if(!tourStops.includes(key)&&!betweenStops.includes(key))throw Error('Look-around view that is no tour stop and has no name in spots: '+key);
 let i=2,size;
 while(i<b.length&&!size){
   if(b[i]!==255)throw Error('Unreadable picture '+file);
   const kind=b[i+1];
   if(kind>=0xc0&&kind<=0xcf&&kind!==0xc4&&kind!==0xc8&&kind!==0xcc)size=[b.readUInt16BE(i+7),b.readUInt16BE(i+5)];
   i+=2+b.readUInt16BE(i+2)
 }
 if(!size||size[0]!==2*size[1]||size[0]&(size[0]-1))throw Error('Look-around picture must be twice as wide as tall, with a power-of-two width: '+file+' is '+size);
 const pose=panoSource.match(new RegExp("'"+key+"':dict\\(eye=\\(([^)]+)\\),ahead=\\(([^)]+)\\)"));
 if(!pose)throw Error('No render pose in render/pano.py for '+key);
 return [key,pose[1].split(',').map(Number),pose[2].split(',').map(Number)]
});
// The arrows between the pictures: every place stands and faces as its picture does, every arrow leads to a
// picture on the tour, and a visitor can get from the overview to every picture and back.
if(aroundSource.includes('export const places')){const read=name=>new Function('return '+aroundSource.match(new RegExp('export const '+name+'=(\\{[^;]*\\});'))[1])(),places=read('places'),ways=read('ways'),keys=lookAround.map(v=>v[0]);
for(const [key,eye,ahead] of lookAround){
  const p=places[key],turn=Math.atan2(ahead[0]-eye[0],-(ahead[2]-eye[2]));
  if(!p||eye.some((v,i)=>Math.abs(v-p[i])>.002)||Math.abs(Math.atan2(Math.sin(turn-p[3]),Math.cos(turn-p[3])))>.002)throw Error('around.js: the place of '+key+' is not where render/pano.py takes its picture');
  for(const to of (ways[key]||'').split(' '))if(!keys.includes(to)||to===key)throw Error('around.js: the way from '+key+' to '+(to||'nowhere')+' has no picture');
}
const reach=(from,next)=>{const seen=new Set([from]);for(const k of seen)for(const n of next(k))seen.add(n);return seen.size};
if(reach('campus',k=>ways[k].split(' '))!==keys.length||reach('campus',k=>keys.filter(n=>ways[n].split(' ').includes(k)))!==keys.length)throw Error('around.js: some picture cannot be reached by the arrows, or has no way back');
console.log('Arrows join all',keys.length,'look-around pictures')}
// Report links: each lane's usual place can be opened, and the link maker, the entry page and
// the walk agree on the words a link may carry.
const lanesFile=JSON.parse(fs.readFileSync('lanes.json','utf-8')),seeTool=require('./see.cjs');
if(!/^https:\/\/[\w.-]+\/[\w.\/-]*$/.test(lanesFile.site||''))throw Error('lanes.json needs "site", the address of the published campus');
for(const lane of lanesFile.lanes)if(lane.see&&seeTool.wrong(lane.see))throw Error('lanes.json: a link cannot open the usual place of the '+lane.id+' lane: '+lane.see);
if(entrySource.match(/const spot=\/\^\(([\w|]+)\)/)?.[1]!==seeTool.names.join('|')||seeTool.names.some(n=>!fs.readFileSync('campus.js','utf-8').includes("name==='"+n+"'")))throw Error('entry.js, campus.js and render/see.cjs must open the same places from a link');
for(const [where,fine] of [['garage',true],['tour:advisor',true],['go:-18.92,-34.05,-.298,.016',true],['aerial:.5,.74,1.2',true],['toClass:2,1',true],['nowhere',false],['toggle:1',false],['go:1',false],['tour:nowhere',false]])if(!seeTool.wrong(where)!==fine)throw Error('render/see.cjs judged this place wrongly: '+where);
const code=fs.readFileSync('campus.js','utf-8').replaceAll("from './","from '../").replace('new T.WebGLRenderer({canvas,antialias:!requestLight,powerPreference:\'high-performance\',alpha:false})','{shadowMap:{},capabilities:{getMaxAnisotropy(){return 4}},setPixelRatio(){},setSize(){},render(){},getContext(){return {readPixels(){},isContextLost(){return false}}}}').replace("document.querySelector('progress').value=p","console.log(t,performance.now().toFixed(0));document.querySelector('progress').value=p");
fs.writeFileSync('render/verify.mjs',code+`
document.getElementById('entry').hidden=true;function assert(test,why){if(!test)throw new Error('Test failure '+why)}
let time=performance.now();function tick(n){for(let j=0;j<n;j++)frame(time+=50)}
assert(lifts.length===16,'16 bays');
// Kev, 2026-12-25: a car, a lift or a tool is accurate to the real one or it is not there. Whatever does stand here is still checked in full.
const shown=exhibits.length>0,fitted=l=>l.fitted!==false;
// Repeat at the original orientation after a full turn. Offscreen copies must
// return, including their original order and transforms, without rebuilding.
const testRoom=new T.Scene(),testCam=new T.PerspectiveCamera(64,1,.1,90);
const pieces=new T.InstancedMesh(new T.BoxGeometry(),new T.MeshBasicMaterial(),6);
testRoom.add(pieces);
for(let i=0;i<6;i++)pieces.setMatrixAt(i,new T.Matrix4().makeTranslation(i%3,0,i<3?-5:5));
const prune=cameraBatches(testRoom,testCam);
for(const angle of [0,Math.PI,0]){
 testCam.rotation.y=angle;prune();
 assert(pieces.count===3&&pieces.visible,'visible batch count');
 assert(pieces.instanceMatrix.array[14]===(angle?5:-5),'instance restoration');
}
testCam.rotation.y=Math.PI/2;prune();assert(!pieces.visible,'fully offscreen batch');
testCam.rotation.y=0;prune();assert(pieces.count===3&&pieces.visible,'hidden group restored');
// The close view and the distant triangle list share the original vertex buffers.
const carParts=[];let allNear=0,allFar=0;
scene.traverse(o=>{
  const a=o.geometry,far=a?.userData.distanceMesh;
  if(!far)return;
  carParts.push({o,a,far});
});
const allCarGeometry=new Set();
for(const {o,a,far} of carParts){
  if(allCarGeometry.has(a))continue;
  allCarGeometry.add(a);
  for(const mesh of [a,far]){
    const pos=mesh.attributes.position;
    assert(mesh.index.count%3===0 && mesh.index.count>0,'complete triangles');
    assert(mesh.index.array.every(i=>i<pos.count),'valid indices');
    if(o.material.map)assert(mesh.attributes.uv.count===pos.count&&mesh.attributes.uv.array.every(Number.isFinite),'all mapped vertices have UV coordinates');
    assert(pos.array.every(Number.isFinite)&&mesh.attributes.normal.array.every(Number.isFinite),'finite normals and positions');
  }
  assert(far.attributes.position===a.attributes.position,'shared positions');
  allNear+=a.index.count/3;allFar+=far.index.count/3;
}
assert(!shown||allCarGeometry.size>0&&allFar<allNear*.65,'distant car reduction');
console.log('Vehicle parts initially close',allCarGeometry.size);
const models=api.car?Array.from({length:4},(_,style)=>api.car(new T.Group(),0,0,0,0,style)):[];
function triangles(model,far){return model.children.reduce((n,o)=>n+(far?o.geometry.userData.distanceMesh:o.geometry).index.count/3,0)}
for (const model of models) {
 const near=triangles(model,false),far=triangles(model,true);
 assert(far<near*.65,'far reduction '+model.name);
 console.log(model.name,'near',near,'distant',far);
 for(const {geometry:a,material:m} of model.children){
  const low=a.userData.distanceMesh;
  assert(low.index.array.every(i=>i<a.attributes.position.count),'valid distant indices');
  assert(!m.map||a.attributes.uv.count===a.attributes.position.count,'texture coverage');
 }
}
const heroPart=carParts.find(({o})=>{for(let p=o;p;p=p.parent)if(p===hero)return true});
if(shown){
assert(heroPart,'hero part');
sky();tick(1);assert(heroPart.o.geometry===heroPart.far,'aerial distance');
commons();tick(1);assert(heroPart.o.geometry===heroPart.a,'return to detailed car');
assert(lifts.filter(l=>l.shade).length===4,'independent car shadows');
}
console.log('Lifts',lifts.length,'displays',exhibits.length,'perimeter',length);
if(shown){openStop("cockpit");tick(1);assert(mode==="seat"&&cockpit.car.lift===lifts[0],"direct cockpit");stepOut();tick(1);assert(target.number===1,"direct exit");
action();tick(38);openStop("cockpit");tick(1);assert(mode==="seat"&&cockpit.car.hero&&lifts[0].up,"no seating on raised car");stepOut();toBay(1);tick(1);action();tick(38)}
function checkSeats(name){
 const from=spawn.clone(),angle=yaw,before=camera.fov,car=parked;
 assert(car&&$('walk').textContent==='Sit inside','available '+name);
 $('walk').onclick();tick(1);
 assert(mode==='seat'&&$('place').textContent==='Driver’s seat','driver '+name);
 const v=camera.getWorldDirection(new T.Vector3());
 assert(v.x*Math.sin(car.angle)+v.z*Math.cos(car.angle)>.88,'driver faces windshield '+name);
 const origin=new T.Vector3(car.x,car.y,car.z);
 const local=spawn.clone().sub(origin).applyAxisAngle(new T.Vector3(0,1,0),-car.angle);
 assert(Math.abs(local.x-.338)<1e-4&&Math.abs(local.z+.341)<1e-4,'head location '+name);
 assert(camera.fov>before,'wider seated lens');
 const driver=spawn.clone();
 action();tick(1);assert(Math.abs(spawn.distanceTo(driver)-.676)<.001&&$('place').textContent==='Passenger seat','passenger '+name);
 action();tick(1);assert(spawn.distanceTo(driver)<1e-6,'switch back');
 $('walk').onclick();tick(1);assert(mode==='walk'&&spawn.distanceTo(from)<.0001&&yaw===angle&&camera.fov===before,'step out '+name)
}
for(const [i,e] of exhibits.entries()){
 const a=Math.atan2(e.x,e.z),r=Math.hypot(e.x,e.z)+(i?3.81:4);
 go(Math.sin(a)*r,Math.cos(a)*r);tick(1);
 checkSeats('display '+i)
}
console.log(exhibits.length,'show cars, both seats and exit passed');
for(let n=1;n<=16;n++){
 toBay(n);tick(1);assert(walkable(spawn.x,spawn.z),'bay spot '+n);assert(target?.number===n,'nearest bay '+n);assert(!canInspect(target),'no inspection when down');if(target.occupied)checkSeats('bay '+n);else assert(!parked&&$('walk').hidden,'empty bay');
 if(!fitted(target)){assert(!/lift/i.test($('interact').textContent),'no lift control without a lift '+n);action();tick(1);assert(target?.number===n%16+1,'on to the next bay '+n);continue}
 action();tick(2);assert($('walk').hidden,'no inspection while lifting');tick(38);assert(lifts[n-1].group.position.y===1.55,'raise '+n);
 if(lifts[n-1].occupied){
  const slab=lifts[n-1].group.parent.children.find(o=>o.userData.dynamic&&o.position.x===lifts[n-1].group.position.x&&o.children.some(c=>c.material?.opacity<.3&&c.material?.opacity>.23));
  assert(slab,'lifted car casts softer shadow '+n);
  const original=spawn.clone(),l=lifts[n-1];
  assert(!$('walk').hidden,'inspection button '+n);
  $('walk').onclick();tick(1);
  for(let station=0;station<3;station++){
    assert(mode==='inspect'&&workLight.value>0&&inspection.index===station,'station '+station);
    l.group.updateWorldMatrix(true,false);
    const p=l.group.worldToLocal(camera.position.clone());
    const forward=camera.getWorldDirection(new T.Vector3()).transformDirection(l.group.matrixWorld.clone().invert());
    assert(forward.y>0&&p.z*forward.z<0,'inspection points inward '+n);
    assert(Math.abs(p.z-inspectionStops[station][3])<.00001,'inside bay '+n);
    assert(l.up,'inspection must not lower lift');
    action();tick(1)
  }
  $('walk').onclick();tick(1);
  assert(mode==='walk'&&target===l&&workLight.value===0&&spawn.distanceTo(original)<.0001,'return '+n)
 }else{
   assert($('walk').hidden,'empty lift should hide inspection');inspect();assert(mode==='walk','empty inspection guard')
 }
 action();tick(40);assert(!lifts[n-1].group.position.y,'lower '+n)
}
console.log('16 bays passed,',lifts.filter(fitted).length,'of them with a lift to raise and lower');
// The ground floor is more than a shop: every hall holds reception, waiting, a classroom, offices and
// restrooms, and a visitor can walk to each of them, and to the lecture hall, from the Commons.
function reach(sx,sz,want,ok){
 const key=(i,j)=>i+','+j,seen=new Map([[key(0,0),1]]),line=[[0,0,1.64]],S=.15,left=new Set(want.keys());
 while(line.length&&left.size){
  const [i,j,y]=line.shift();spawn.set(sx+i*S,y,sz+j*S);
  for(const w of [...left])if(Math.hypot(spawn.x-want[w][0],spawn.z-want[w][1])<.2)left.delete(w);
  for(const [a,b] of [[1,0],[-1,0],[0,1],[0,-1]]){
   const k=key(i+a,j+b),x=sx+(i+a)*S,z=sz+(j+b)*S;if(seen.has(k)||!ok(x,z))continue;
   spawn.set(sx+i*S,y,sz+j*S);if(!walkable(x,z))continue;seen.set(k,1);line.push([i+a,j+b,height(x,z)])
  }
 }
 return [...left]
}
{
 const inA=[['Restroom',14.8,-49],['Restroom',11,-49],['Accessible restroom',18,-49.6],['Office',7,-49.2],['Office',21.6,-49],['Parts and service office',2.4,-49.2],['Ground floor classroom',4.6,-34.6],['Corridor',12,-46],['Reception',12,-40],['Waiting room',20.3,-42.6]];
 const inB=[['Restroom',14.8,-49],['Restroom',11,-49],['Accessible restroom',18,-49.6],['Office',7,-49.2],['Office',21.6,-49],['Parts and service office',2.4,-49.2],['Ground floor classroom',19,-34.6],['Corridor',12,-46],['Reception',7,-36],['Waiting room',13,-36]];
 for(let g=0;g<4;g++){
  const a=g*pi/2,w=(x,z)=>[x*Math.cos(a)+z*Math.sin(a),z*Math.cos(a)-x*Math.sin(a)],u=(x,z)=>[x*Math.cos(a)-z*Math.sin(a),x*Math.sin(a)+z*Math.cos(a)],list=g%2?inB:inA;
  for(const [name,x,z] of list)assert(roomAt(g,...w(x,z))===name,'room name '+name+' in hall '+g+': '+roomAt(g,...w(x,z)));
  // From the pavement in front of the open bay, never through the outer walls.
  const start=w(-21,-31.8);commons();
  const lost=reach(...start,list.map(([,x,z])=>w(x,z)),(x,z)=>{const [p,q]=u(x,z);return Math.abs(p)<23.9&&q<-31.4&&q>-52.8});
  assert(!lost.length,'every room of hall '+g+' can be walked to, not: '+lost.map(i=>list[i][0]))
 }
 for(const key of ['garage','lobby','reception','waiting','lesson','office2','restroom','lecture']){openStop(key);tick(1);assert(walkable(spawn.x,spawn.z),'standing room at '+key)}
 assert($('place').textContent==='Lecture hall'&&Math.abs(spawn.y-3.11)<.01,'top of the lecture hall aisle');
 const [ox,oz]=lecture.outside();commons();
 const lost=reach(ox,oz,[lecture.world(0,11),lecture.world(-5.6,2.6),lecture.world(0,-9)],(x,z)=>lecture.near(x,z)<27);
 assert(!lost.length,'the lecture hall can be walked into and climbed: '+lost);
 assert(!walkable(...lecture.world(0,0)),'the car on the stage is solid');
 console.log('Rooms in four halls and the lecture hall can be walked to')
}

if(fitted(lifts[0])){
toBay(1);tick(1);action();frame(time+=600);assert(Math.abs(target.group.position.y-.552)<.001&&$('walk').hidden,'elapsed lift motion');
action();frame(time+=1800);assert(target.group.position.y===0,'reverse lift on slow graphics');
action();frame(time+=2500);assert(canInspect(target)&&!$('walk').hidden,'slow frame completes full stroke');
action();frame(time+=2500);assert(target.group.position.y===0,'full stroke down');
console.log('Slow frame and mid-stroke reversal checks passed');
}
for(let i=0;i<4;i++){
 toGarage(i);tick(1);assert(walkable(spawn.x,spawn.z),'garage '+i);let f=new T.Vector3();camera.getWorldDirection(f);
 assert(f.dot(spawn.clone().normalize())>.89,'garage look '+i)
}
for(const name of ['detail','billiards','garage','cafe','gallery','commons']) {openStop(name);tick(1);assert(walkable(spawn.x,spawn.z),'open '+name)}
for(let [x,z] of [[-9.83,3.35],[10.1,-3.44],[0,9.68]])assert(walkable(x,z),'commons stop '+x);
commons();tick(1);keys.add('w');tick(75);assert(spawn.z>3.5&&spawn.z<3.9,'stopped at plinth');keys.clear();
console.log('Four hall orientations, new lounge stops and plinth collision passed');
for(const name of ['headquarters','pool','roof','office']){
 openStop(name);tick(1);assert(walkable(spawn.x,spawn.z),'spawn '+name);
 assert(spawn.y===height(spawn.x,spawn.z),'level height '+name)
}
openStop('headquarters');tick(1);
for(const i of [1,2,3]){
 action();tick(1);assert(level===i&&walkable(spawn.x,spawn.z)&&!target&&!parked,'elevator '+i);
 assert(!walkable(0,-30)&&!walkable(-25,-41),'building limits');
 if(i<3)assert(!walkable(-8.36,-39)&&walkable(-8.36,-43),'glass and doorway');
 else assert(height(-5,-40.5)>19.5&&height(-10,-41)>19.5,'helipad');
}
$('walk').onclick();tick(1);assert(!level&&spawn.y===1.64,'ground floor');
openStop('pool');tick(1);assert(!walkable(0,21.5)&&!walkable(0,26.03),'water and apron');
for(const d of [-1,1]){
 for(let j=0;j<125;j++)assert(walkable(d*7.5,16.8+.072*j),'pool side aisle '+d+' at '+j);
 for(let x=9;x>=0;x-=.08)assert(walkable(d*x,29.31),'cross stage '+d+' at '+x);
}
action();tick(1);assert(spawn.y===2.52&&walkable(spawn.x,spawn.z),'on stage');
action();tick(1);assert(spawn.z===14.3,'pool return');
console.log('Office levels, glass, helipad, deck, stairs and stage passed');
for(const i of [1,2,3]){
 toClass(i);tick(1);
 assert(level===i+3&&walkable(spawn.x,spawn.z)&&spawn.y===8.25+1.64&&!target&&!parked,'classroom floor '+i);
 assert($('area').textContent===subjects[i]&&$('place').textContent==='Classroom floor','subject label '+i);
 const f=camera.getWorldDirection(new T.Vector3());
 assert(f.dot(spawn.clone().setY(0).normalize())>.9,'faces the classrooms '+i);
 for(const room of [1,2,3]){
  action();tick(1);
  assert(level===i+3&&walkable(spawn.x,spawn.z)&&$('place').textContent==='Classroom '+room,'room '+room+' of '+i);
  const [a,b]=academy[i].local(spawn.x,spawn.z);
  assert(!academy[i].walkable(...academy[i].world(a+3.3,b-1.2)),'table collision '+i);
  assert(!academy[i].walkable(...academy[i].world(a,-52.6))&&!academy[i].walkable(...academy[i].world(24,b)),'floor limits '+i);
 }
 keys.add('s');tick(40);keys.clear();
 assert(academy[i].room(spawn.x,spawn.z)===0&&walkable(spawn.x,spawn.z),'walk out through the classroom door '+i);
 $('walk').onclick();tick(1);assert(!level&&spawn.y===1.64&&walkable(spawn.x,spawn.z),'back to hall '+i);
 assert($('interact').textContent===subjects[i]+' · upstairs','upstairs from the forecourt '+i);
 action();tick(1);assert(level===i+3,'forecourt lift '+i);$('walk').onclick();tick(1);
}
for(const key of ['dvi','advisor','tools','owner','classroom']){openStop(key);tick(1);assert(level&&walkable(spawn.x,spawn.z),'tour stop '+key)}
commons();tick(1);
console.log('Three classroom floors, nine rooms, doors, tables and returns passed');
assert(lifts.every((l,i)=>l.door.open===(i%4===0)&&(l.door.clearance===0)===(i%4!==0)),'the first door of each hall stands open, the others are shut');
for(const l of lifts){l.door.open=true;l.door.step(4,null)}
for(let i=0;i<16;i++){
 const a=Math.floor(i/4)*pi/2,c=Math.cos(a),s=Math.sin(a);
 const x=(i%4)*6-21;
 const spot=z=>[c*x+s*z,c*z-s*x],door=lifts[i].door;
 const doorway=spot(-33.69);
 go(...spot(-31.23),-a);tick(1);
 assert(threshold===lifts[i]&&!$('door').hidden&&!$('door').disabled,'approach door '+i);
 assert(walkable(...doorway),'open clearance '+i);
 $('door').onclick();tick(1);if(i)door.step(4,null);else tick(72);
 assert(!door.open&&door.clearance===0&&!walkable(...doorway),'closed barrier '+i);
 assert(lifts.filter(l=>!l.door.open).length===1,'independent door '+i);
 go(...spot(-34.4),pi-a);tick(1);assert(threshold===lifts[i],'inside door '+i);
 adjustDoor();if(i)door.step(4,null);else tick(72);tick(1);assert(door.clearance>4.5&&walkable(...doorway),'open inside '+i);
 go(...doorway);tick(1);adjustDoor();assert(door.open&&$('door').disabled,'threshold lockout '+i);
 door.open=false;door.step(1.2,null);assert(door.clearance>2&&door.clearance<4.2,'intermediate door position');
 door.step(.05,spawn);assert(door.open,'entry reverses closing door');
 door.step(4,null);
}
console.log('All 16 overhead doors passed approach, collision, inside release and reversal checks');
// The road out: both tour stops, the walk over the bridge and the limits beside it.
openStop('bridge');tick(1);
assert(spawn.y===1.64&&walkable(spawn.x,spawn.z)&&$('place').textContent==='Bridge over the race track'&&$('interact').textContent==='Walk onto the bridge','bridge seen from the lawn');
action();tick(1);
assert(spawn.y===6+1.64&&walkable(spawn.x,spawn.z)&&$('place').textContent==='Bridge over the race track','on the bridge');
assert(!walkable(39.9,96)&&!walkable(52.2,96),'bridge parapets');
assert($('interact').textContent==='Main entrance'&&$('walk').hidden,'bridge action');
action();tick(1);
assert(spawn.y===1.64&&spawn.z>400&&$('place').textContent==='Main entrance'&&walkable(spawn.x,spawn.z),'main entrance stop');
assert(walkable(46,430)&&!walkable(46,460)&&!walkable(10,300)&&!walkable(80,300),'limits at the entrance and the buildings');
assert($('interact').textContent==='Bridge over the race track','entrance action');
go(-44,71,pi/2,0);tick(1);assert(spawn.y===1.64&&walkable(spawn.x,spawn.z),'foot of the ramp');
keys.add('w');keys.add('shift');
for(let j=0;j<400&&spawn.x<45;j++)tick(1);
assert(spawn.x>=45&&Math.abs(spawn.y-7.64)<1e-9&&$('place').textContent==='Bridge over the race track','walk up the ramp '+spawn.x.toFixed(1)+' '+spawn.y.toFixed(2));
keys.clear();yaw=pi;keys.add('w');keys.add('shift');
for(let j=0;j<900&&spawn.z<200;j++)tick(1);
assert(spawn.z>=200&&spawn.y===1.64&&$('place').textContent==='Road to the outside world','walk down to the roundabout '+spawn.z.toFixed(1)+' '+spawn.y.toFixed(2));
keys.clear();
go(0,71,0,0);tick(1);assert(Math.abs(spawn.y-(1.64+6*42/80))<1e-9&&$('place').textContent==='Bridge ramp','height halfway up the ramp');
assert(!walkable(0,64)&&!walkable(0,78),'no stepping off the side of the ramp');
go(0,62,0,0);tick(1);assert(spawn.y===1.64&&walkable(0,62)&&!walkable(0,67),'no climbing the ramp wall');
// The drag strip: the stop, the walls, the walk in from the boulevard, and hills that stay clear of it.
openStop('strip');tick(1);
assert(spawn.y===1.64&&walkable(spawn.x,spawn.z)&&$('place').textContent==='Drag strip'&&$('interact').textContent==='Finish line','drag strip stop '+$('place').textContent);
assert(!walkable(-149.35,300)&&!walkable(-130.65,300)&&walkable(-140,380)&&walkable(-134,300),'drag strip walls');
action();tick(1);assert(walkable(spawn.x,spawn.z)&&spawn.z<220&&$('interact').textContent==='Start line','finish line');
for(const [x,z] of [[34,293],[20,293],[0,293],[-12,293],[-50,293],[-91,303],[-100,303],[-100,350],[-100,408],[-125,408],[-140,400],[-140,374]])assert(walkable(x,z),'the walk to the drag strip is open at '+x+','+z);
{
 let near=0,seen=0;scene.traverse(o=>{if(o.isMesh&&o.material?.name==='Wooded hills'){const p=o.geometry.getAttribute('position');for(let i=0;i<p.count;i++){seen++;const x=p.getX(i),z=p.getZ(i);if(p.getY(i)>.5&&x>-158&&x<-100&&z>-112&&z<408)near++}}});
 assert(seen&&!near,'the hills stand clear of the drag strip. landscape.js must keep the extra valley floor on the west side ('+near+')')
}
console.log('Drag strip: stop, walls, finish line, the walk in and the hills round it passed');
// The 4x4 ground: the stop on the hill, a walk in from the boulevard, and the whole loop on foot.
openStop('trail');tick(1);
assert(spawn.y>7&&walkable(spawn.x,spawn.z)&&$('place').textContent==='4x4 area'&&$('interact').textContent==='Rock garden','4x4 stop '+$('place').textContent+' '+spawn.y.toFixed(1));
action();tick(1);assert(walkable(spawn.x,spawn.z)&&spawn.y<6&&$('interact').textContent==='Top of the hill','rock garden');
for(const [x,z] of [[59,293],[80,293],[103.8,293],[140,293],[183.8,305],[200,305],[212.5,305],[216,305],[221,305]])assert(walkable(x,z)||(go(x,z,0,0),walkable(x,z)),'the walk to the 4x4 area is open at '+x+','+z);
{
 const loop=[[-29,12],[-22,2],[-20,-14],[-20,-32],[-13,-52],[1,-69],[16,-70],[17,-48],[16,-24],[18,-4],[20,16],[14,34],[5,48],[1,62],[-10,72],[-23,66],[-27,48],[-26,30],[-29,12]];let last=null;
 for(let i=1;i<loop.length;i++)for(let k=0;k<40;k++){const x=250+loop[i-1][0]+(loop[i][0]-loop[i-1][0])*k/40,z=293+loop[i-1][1]+(loop[i][1]-loop[i-1][1])*k/40,y=surfaceAt(x,z);assert(y!==null&&(last===null||Math.abs(y-last)<.62),'the 4x4 loop can be walked at '+x.toFixed(1)+','+z.toFixed(1));last=y}
 let near=0;scene.traverse(o=>{if(o.isMesh&&o.material?.name==='Wooded hills'){const p=o.geometry.getAttribute('position');for(let i=0;i<p.count;i++){const x=p.getX(i),z=p.getZ(i);if(p.getY(i)>.5&&x>205&&x<283&&z>215&&z<360)near++}}});
 assert(!near,'the hills stand clear of the 4x4 ground. landscape.js must keep the extra valley floor on the south-east side')
}
commons();tick(1);assert(!trail.root.visible,'the 4x4 ground is not drawn from the Commons');sky();tick(1);assert(trail.root.visible,'the 4x4 ground shows from the air');
console.log('4x4 ground: stop, hill, rock garden, the walk in and the loop passed');
sky();tick(1);assert(zoom===1.8&&camera.near===3&&camera.position.z>300,'overview takes in the whole campus');
commons();tick(1);assert(camera.near===.095,'near plane restored on the ground');
console.log('Bridge, ramps, boulevard, main entrance and wide overview passed');
// The Commons stations, and the stairs and elevators of the classroom buildings.
for(const [key,title] of [['foodtruck','Food truck'],['electronics','Electronics wall'],['toolwall','Tool wall'],['simulators','Racing simulators']]){
 openStop(key);tick(1);assert(walkable(spawn.x,spawn.z)&&$('place').textContent===title&&$('area').textContent==='The Commons','plaza stop '+key+' '+$('place').textContent);
}
assert(!walkable(18.56,18.56)&&walkable(16.27,17.54),'the food truck is solid and its front is open');
openStop('stairs');tick(1);assert(walkable(spawn.x,spawn.z)&&spawn.y===1.64,'stairs stop');
for(const i of [1,2,3]){
 const a=academy[i].angle,w=(x,z)=>academy[i].world(x,z),at=()=>academy[i].local(spawn.x,spawn.z);
 const away=-a,back=pi-a,inward=Math.atan2(-Math.cos(a),-Math.sin(a)),outward=Math.atan2(Math.cos(a),Math.sin(a));
 go(...w(28.6,-34.2),away,0);tick(1);assert(spawn.y===1.64&&walkable(spawn.x,spawn.z),'foot of the stairs '+i);
 assert(!walkable(...w(28.6,-39))&&!walkable(...w(26.8,-39)),'no jumping onto the stairs from the ground '+i);
 keys.add('w');for(let j=0;j<260&&at()[1]>-43.1;j++)tick(1);keys.clear();
 assert(Math.abs(spawn.y-1.64-4.125)<1e-9&&$('place').textContent==='Stairs'&&$('area').textContent===subjects[i],'half landing '+i+' '+spawn.y.toFixed(3));
 go(...w(26.8,-43.1),back,0);tick(1);assert(Math.abs(spawn.y-1.64-4.125)<1e-9,'second flight starts at the half landing '+i);
 keys.add('w');for(let j=0;j<260&&at()[1]<-34.2;j++)tick(1);keys.clear();
 assert(Math.abs(spawn.y-1.64-8.25)<1e-9&&!level,'top landing '+i+' '+spawn.y.toFixed(3));
 assert(!walkable(...w(28.6,-34.2))&&!walkable(...w(23.4,-35.2)),'no stepping off the landing or through the glass '+i);
 yaw=inward;keys.add('w');for(let j=0;j<120&&level!==i+3;j++)tick(1);for(let j=0;j<12;j++)tick(1);keys.clear();
 assert(level===i+3&&spawn.y===8.25+1.64&&at()[0]<23.6&&$('place').textContent==='Classroom floor','through the gallery door '+i);
 yaw=outward;keys.add('w');for(let j=0;j<160&&(level||at()[0]<26);j++)tick(1);keys.clear();
 assert(!level&&Math.abs(spawn.y-1.64-8.25)<1e-9&&at()[0]>=26,'back out to the landing '+i);
 assert($('place').textContent==='Elevator'&&$('interact').textContent==='Ride down to the Commons','elevator call at the top '+i);
 action();tick(1);assert(ride&&$('interact').hidden,'riding down '+i);tick(52);assert(spawn.y<8.25+1.64&&spawn.y>1.64,'between floors '+i);tick(56);
 assert(!ride&&spawn.y===1.64&&!level&&Math.abs(stairs.towers[i].cab.position.y)<1e-9&&walkable(spawn.x,spawn.z),'down at the Commons '+i);
 assert($('place').textContent==='Elevator'&&$('interact').textContent==='Ride up to the classrooms','elevator call at the ground '+i);
 action();tick(110);assert(!ride&&Math.abs(spawn.y-1.64-8.25)<1e-9&&stairs.towers[i].cab.position.y===8.25,'up at the classrooms '+i);
}
commons();tick(1);
// A sign at the foot of each stair names the subject and points upstairs.
for(const i of [1,2,3]){
 const [sx,sz]=facades.signs[i],[fx,fz]=academy[i].world(31.7-2.4*Math.sin(.7),-33.9+2.4*Math.cos(.7));
 assert(!walkable(sx,sz)&&walkable(fx,fz)&&walkable(...academy[i].world(28.6,-34.2)),'classroom sign is solid, its face and the foot of the stairs are open '+i);
}
console.log('Food truck, simulators, electronics, tools, three stairs, three elevators and three classroom signs passed');
// Finished pieces: each kind the campus asks for is on the list, with its files, its source and its licence.
{const {readFileSync,existsSync,statSync}=await import('node:fs'),dir='exhibits/props/',list=existsSync(dir+'props.json')?JSON.parse(readFileSync(dir+'props.json','utf-8')):{},asked=new Set(api.placed.map(p=>p.name));
for(const name of asked){const e=list[name];assert(e&&e.source&&e.licence&&e.author,'piece on the list with its source: '+name);
 for(const f of [e.bin||name+'.bin',...e.parts.flatMap(q=>[q.color,q.bumps,q.orm])].filter(Boolean))assert(existsSync(dir+f)&&statSync(dir+f).size<900000,'file of '+name+': '+f)}
assert(api.placed.every(p=>p.at&&p.at.elements.every(Number.isFinite)),'every piece has a place');console.log('Finished pieces',api.placed.length,'of',asked.size,'kinds')}
drive();tick(90);let start=lap;action();tick(4);assert(lap===start,'lap paused');action();tick(1010);assert(remaining===0,'lap finished');assert(Math.abs(lap-.965)<.00001,'lap returns');
recoverGraphics();if(shown){openStop('cockpit');tick(1);assert(simpleMaterials&&mode==='seat','low graphics seat');stepOut();tick(1);assert(target.number===1,'low graphics exit');action();tick(38);inspect();tick(1);assert(mode==='inspect'&&workLight.value>0,'low graphics inspection')}else{commons();tick(1);assert(simpleMaterials&&walkable(spawn.x,spawn.z),'low graphics')}
for(const [key,eye,ahead] of ${JSON.stringify(lookAround)}){
 const dx=ahead[0]-eye[0],dz=ahead[2]-eye[2],far=Math.hypot(dx,dz);
 if(${JSON.stringify(betweenStops)}.includes(key)){go(eye[0],eye[2],Math.atan2(dx,-dz));assert(walkable(eye[0],eye[2]),'a visitor can stand at '+key)}else openStop(key);
 tick(1);
 // The overview hangs in the air over the grounds, and Champion Circuit stands on the grid: nobody walks there.
 if(key==='campus'){assert(mode==='aerial'&&eye[1]>20&&Math.hypot(eye[0],eye[2])<400,'the overview picture hangs over the campus');continue}
 if(key==='track'){let near=1e9;for(let i=0;i<=2000;i++){const p=curve.getPointAt(i/2000);near=Math.min(near,Math.hypot(p.x-eye[0],p.z-eye[2]))}assert(mode==='lap'&&near<4&&Math.abs(eye[1]-1.64)<.02,'the circuit picture stands on the track');continue}
 assert(Math.hypot(spawn.x-eye[0],spawn.y-eye[1],spawn.z-eye[2])<.02,'look-around picture stands at the '+key+' stop');
 assert(Math.hypot(Math.sin(yaw)-dx/far,-Math.cos(yaw)-dz/far)<.002,'look-around picture faces the way the '+key+' stop faces');
}
console.log('Look-around pictures match their tour stops: '+${JSON.stringify(lookAround.map(v=>v[0]).join(', '))});
// Report links: every place a link can name opens, and anything else is refused and moves nothing.
assert(see('go:-18.92,-34.05,-.298,.016')&&mode==='walk'&&Math.abs(spawn.x+18.92)<1e-9&&Math.abs(spawn.z+34.05)<1e-9&&Math.abs(yaw+.298)<1e-9&&Math.abs(pitch-.016)<1e-9,'a link opens one exact spot');tick(1);
assert(see('aerial:.5,.74,1.2')&&mode==='aerial'&&orbit===.5&&zoom===1.2,'a link opens the view from the air');tick(1);
assert(see('toClass:2,1')&&level===5,'a link opens a classroom');tick(1);
assert(see('toFloor:2')&&level===2,'a link opens a headquarters floor');tick(1);
assert(see('toBay:9')&&mode==='walk'&&!level,'a link opens a bay');tick(1);
assert(see('toGarage:1')&&see('ride:.5')&&mode==='lap'&&lap===.5,'a link opens a hall and the circuit');tick(1);
assert(see('garage')&&mode==='walk'&&Math.abs(spawn.x+17.9)<1e-9,'a link opens a tour stop');tick(1);
for(const bad of ['toggle:1','info:','go:1','go:a,b','go:1,2,3,4,5','go:1e9,2','go:9000,0','aerial:1,2','toBay:99','toFloor:0','toClass:4','ride:2','','a b']){const was=[mode,spawn.x,spawn.z,yaw].join();assert(!see(bad)&&was===[mode,spawn.x,spawn.z,yaw].join(),'a link refuses "'+bad+'" and moves nothing')}
console.log('Report links open '+${JSON.stringify(seeTool.names.join(', '))}+' and every tour stop, and refuse the rest');
console.log('Lap, pause, resume, endpoint passed');console.log('elapsed',performance.now());process.exit(0)
`);
import('./verify.mjs').catch(e=>{console.error(e);process.exit(1)})
