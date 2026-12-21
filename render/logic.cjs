const fs=require('fs'),{createCanvas}=require('@napi-rs/canvas');
globalThis.window=globalThis;globalThis.innerWidth=450;globalThis.innerHeight=900;globalThis.devicePixelRatio=2;globalThis.matchMedia=()=>({matches:true});globalThis.addEventListener=()=>{};globalThis.Option=class{constructor(name,value){Object.assign(this,{name,value})}};
let ids=new Map(),update;
function element(id){if(!ids.has(id))ids.set(id,{style:{},addEventListener(){},append(){},add(){},setAttribute(){},querySelector(){return element('label')},focus(){},close(){this.open=false},showModal(){this.open=true}});return ids.get(id)}
globalThis.document={getElementById:element,createElement:(n)=>n==='canvas'?createCanvas(100,100):element(n),querySelector:element};
globalThis.requestAnimationFrame=fn=>{if(fn.name==='frame')update=fn;else setTimeout(fn,1)};
const code=fs.readFileSync('campus.js','utf-8').replaceAll("from './","from '../").replace('new T.WebGLRenderer({canvas,antialias:true,powerPreference:\'high-performance\',alpha:false})','{shadowMap:{},capabilities:{getMaxAnisotropy(){return 4}},setPixelRatio(){},setSize(){},render(){},getContext(){return {readPixels(){},isContextLost(){return false}}}}').replace("document.querySelector('progress').value=p","console.log(t,performance.now().toFixed(0));document.querySelector('progress').value=p");
fs.writeFileSync('render/verify.mjs',code+`
document.getElementById('entry').hidden=true;function assert(test,why){if(!test)throw new Error('Test failure '+why)}
let time=performance.now();function tick(n){for(let j=0;j<n;j++)frame(time+=50)}
assert(lifts.length===32,'32 lifts');assert(exhibits.length===9,'9 exhibits');
console.log('Lifts',lifts.length,'displays',exhibits.length,'perimeter',length);
for(let n=1;n<=32;n++){
 toBay(n);tick(1);assert(walkable(spawn.x,spawn.z),'bay spot '+n);assert(target?.number===n,'nearest bay '+n);action();tick(40);assert(lifts[n-1].group.position.y===1.55,'raise '+n);action();tick(40);assert(!lifts[n-1].group.position.y,'lower '+n)
}
console.log('32 destination, raise and lower checks passed');
for(let i=0;i<4;i++){
 toGarage(i);tick(1);assert(walkable(spawn.x,spawn.z),'garage '+i);let f=new T.Vector3();camera.getWorldDirection(f);
 assert(f.dot(spawn.clone().normalize())>.89,'garage look '+i)
}
for(const name of ['detail','billiards','garage','cafe','gallery','commons']) {openStop(name);tick(1);assert(walkable(spawn.x,spawn.z),'open '+name)}
for(let [x,z] of [[-9.83,3.35],[10.1,-3.44],[0,9.68]])assert(walkable(x,z),'commons stop '+x);
commons();tick(1);keys.add('w');tick(75);assert(spawn.z>3.5&&spawn.z<3.9,'stopped at plinth');keys.clear();
console.log('Four hall orientations, new lounge stops and plinth collision passed');
drive();tick(90);let start=lap;action();tick(4);assert(lap===start,'lap paused');action();tick(1010);assert(remaining===0,'lap finished');assert(Math.abs(lap-.965)<.00001,'lap returns');
console.log('Lap, pause, resume, endpoint passed');console.log('elapsed',performance.now());process.exit(0)
`);
import('./verify.mjs').catch(e=>{console.error(e);process.exit(1)})
