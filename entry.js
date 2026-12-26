// The pre-rendered stops use the same models as the interactive walkthrough.
// Look-around views are listed in around.js.
import {around,places,ways,spots} from './around.js?v=3d08be5a';
const get=id=>document.getElementById(id),entry=get('entry'),photo=get('photograph'),walk=get('walk3d'),status=get('status');
const stops=[['campus','Campus overview'],['entrance','Main entrance'],['bridge','Bridge over the race track'],['strip','Drag strip'],['trail','4x4 area'],['headquarters','Headquarters'],['advisor','Service Advisor Training'],['dvi','DVI Training'],['owner','Shop Owner Training'],['tools','Tools'],['pool','Pool terrace & stage'],['roof','Helipad'],['office','Executive offices'],['commons','The Commons'],['foodtruck','Food truck'],['simulators','Racing simulators'],['electronics','Electronics wall'],['toolwall','Tool wall'],['stairs','Stairs and elevator'],['garage','Training garage'],['lobby','Hanging engine'],['reception','Reception'],['waiting','Waiting room'],['lesson','Ground floor classroom'],['office2','Service office'],['restroom','Restrooms'],['lecture','Lecture hall'],['gallery','Courtyard garden'],['detail','The lounge'],['cafe','Pit Lane Coffee'],['billiards','Billiards'],['track','Champion Circuit']];
const source=k=>'./views/'+k+'.jpg';
// page is the tour stop. between is a standing place that is no stop of the tour, reached by an arrow.
let page=0,between=null,touchStart,app,busy=false,failed=false;
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
let view=null,asked=0,drag=null,hintTimer=0;
function endLook(){
 asked++;drag=null;clearTimeout(hintTimer);
 entry.classList.remove('around','turning');get('lookHint').hidden=true;get('tourKind').textContent='Rendered tour';
 setWays();if(view){view.close();view=null}
}
async function look(key){
 endLook();
 const want=asked,spec=around[key];
 if(!spec||entry.hidden)return;
 try{
   const {lookAround}=await import('./panorama.js?v=57605f86');
   const next=await lookAround(get('around'),spec[0],{yaw:innerWidth<innerHeight?spec[3]:spec[1],pitch:spec[2],drift:reduced?0:.03,lost:endLook,drawn:layWays});
   if(want!==asked||entry.hidden){next.close();return}
   view=next;entry.classList.add('around');get('tourKind').textContent='Look-around view';setWays(key);
   const hint=get('lookHint');hint.hidden=false;hintTimer=setTimeout(()=>{hint.hidden=true},7000)
 }catch(e){/* The still stays in place when the look-around view cannot open. */}
}
// The ways on from a picture: an arrow on the ground for a place on the same level, a name pin at its true
// spot for a place higher up or lower down. around.js lists them. The arrows move with every frame.
const signs=[],titles={...Object.fromEntries(stops),...spots},current=()=>between||stops[page][0];
let stepping=false;
function setWays(key){
 const box=get('ways');box.replaceChildren();signs.length=0;box.classList.remove('going');
 const from=places[key];if(!view||!from)return;
 for(const k of (ways[key]||'').split(' ')){
   const to=places[k];if(!to||!around[k]||!titles[k])continue;
   const dx=to[0]-from[0],dz=to[2]-from[2],far=Math.hypot(dx,dz),rise=to[1]-from[1],level=Math.abs(rise)<3;
   const button=document.createElement('button'),name=document.createElement('span');
   button.className=level?'way':'way pin';button.innerHTML='<svg viewBox="0 0 48 30" aria-hidden="true">'+(level?'<path d="M24 3 45 23l-6 5-15-14L9 28l-6-5z"/>':'<circle cx="24" cy="15" r="6"/>')+'</svg>';
   name.textContent=titles[k];button.append(name);button.setAttribute('aria-label','Go to '+titles[k]);
   button.onclick=()=>step(k);button.onpointerenter=()=>ready(k);box.append(button);
   signs.push({button,level,far,turn:Math.atan2(dx,-dz)-from[3],tilt:level?-Math.atan(1.64/Math.min(15,Math.max(8,far*.7))):Math.atan2(rise,far)})
 }
 // Two arrows that point nearly the same way: the farther place lies farther out.
 const flat=signs.filter(s=>s.level).sort((a,b)=>a.far-b.far),apart=(a,b)=>Math.abs(Math.atan2(Math.sin(a.turn-b.turn),Math.cos(a.turn-b.turn)));
 flat.forEach((s,i)=>{for(const near of flat.slice(0,i))if(apart(s,near)<.26&&s.tilt<near.tilt+.1)s.tilt=Math.min(-.04,near.tilt+.1)});
 view.redraw();const soon=asked;setTimeout(()=>{if(soon===asked&&view&&!navigator.connection?.saveData)(ways[key]||'').split(' ').slice(0,2).forEach(ready)},2500)
}
function layWays(spot){
 const box=get('ways');box.classList.toggle('going',!spot);if(!spot)return;
 // Nothing hides behind the title and the row of pictures at the foot of the screen.
 const w=innerWidth,h=entry.querySelector('.lead').getBoundingClientRect().top-34;
 for(const s of signs){
   const at=spot(s.turn,s.tilt),on=at&&at[0]>44&&at[0]<w-44&&at[1]>40&&at[1]<h;
   s.button.hidden=!on;if(on)s.button.style.transform='translate('+at[0].toFixed(1)+'px,'+at[1].toFixed(1)+'px)'
 }
}
const fetched=new Set();
function ready(k){if(!fetched.has(k)&&around[k]){fetched.add(k);new Image().src=around[k][0]}}
async function step(k){
 if(!view||stepping)return;stepping=true;
 const mine=asked,now=view,from=places[current()],to=places[k],spec=around[k],dx=to[0]-from[0],dz=to[2]-from[2];
 const level=Math.abs(to[1]-from[1])<3,tilt=level?-.03:Math.max(-.6,Math.min(.6,Math.atan2(to[1]-from[1],Math.hypot(dx,dz))));
 clearTimeout(hintTimer);get('lookHint').hidden=true;get('ways').classList.add('going');now.face(Math.atan2(dx,-dz)-from[3],tilt);
 try{
   // On one level the visitor keeps facing the way they walk. Up or down, the place shows its best side.
   const there=await now.step(spec[0],([turn,tip])=>level?[turn+from[3]-to[3],tip*.5-.02]:[innerWidth<innerHeight?spec[3]:spec[1],spec[2]]);
   if(there&&mine===asked&&view===now){arrive(k);setWays(k)}
 }catch(e){/* The picture could not be fetched: the visitor stays where they are. */if(mine===asked)setWays(current())}
 finally{stepping=false}
}
const buttons=stops.map(([key,title],i)=>{
 const button=document.createElement('button'),image=new Image();
 image.src='./thumbs/'+key+'.jpg';image.decoding='async';image.fetchPriority='low';image.alt='';image.draggable=false;button.append(image);
 button.title=title;button.setAttribute('aria-label',title);button.onclick=()=>show(i);
 get('tape').append(button);return button
});
function arrive(k){
 const i=stops.findIndex(([key])=>key===k);if(i>=0)return mark(i);
 between=k;get('stopName').textContent=titles[k];entry.dataset.view=k;buttons.forEach(b=>b.setAttribute('aria-pressed','false'))
}
function mark(i){
 page=(i+stops.length)%stops.length;between=null;
 const [key,title]=stops[page];photo.src=source(key);photo.alt=title;get('stopName').textContent=title;
 entry.dataset.view=key;
 buttons.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===page)));
 const row=get('tape'),b=buttons[page];
 row.scrollTo({left:b.offsetLeft-row.offsetLeft-(row.clientWidth-b.clientWidth)/2,behavior:'instant'});
}
function show(i,still){
 mark(i);if(still)endLook();else look(stops[page][0])
}
// A link can name one place. #garage opens that stop in the tour. #see=garage opens it in the
// walk. #see=go:x,z,turn,tilt, #see=aerial:turn,tilt,zoom and the like open one exact spot
// (see() in campus.js has the list). render/see.cjs writes these links for the reports to Kev.
const spot=/^(go|aerial|toClass|toFloor|toBay|toGarage|ride):-?(\d+\.?\d*|\.\d+)(,-?(\d+\.?\d*|\.\d+)){0,3}$/;
const behind={go:'commons',aerial:'campus',toClass:'advisor',toFloor:'headquarters',toBay:'garage',toGarage:'garage',ride:'track'};
function linked(){
 let hash=location.hash.slice(1);
 try{hash=decodeURIComponent(hash)}catch(e){}
 const see=hash.startsWith('see=')?hash.slice(4):null,exact=see!==null&&spot.test(see)?see:null;
 const key=exact?behind[exact.split(':')[0]]:see??hash;
 return {stop:stops.findIndex(([k])=>k===key),exact,walk:see!==null||hash==='walk'}
}
const first=linked();
let place=first.exact;
if(place)entry.dataset.see=place;
show(Math.max(0,first.stop),first.walk);
const fit=get('fit');
function framePhoto(value){
  entry.classList.toggle('fit',value);
  fit.setAttribute('aria-pressed',String(value));
  fit.setAttribute('aria-label',value?'Fill screen':'Show entire image');
  fit.title=fit.getAttribute('aria-label');
}
fit.onclick=()=>framePhoto(!entry.classList.contains('fit'));
get('prev').onclick=()=>show(page-1);get('next').onclick=()=>show(page+1);
// A swipe changes the stop, except in a look-around view, where a drag turns the visitor.
entry.addEventListener('touchstart',e=>{touchStart=view||e.target.closest('#tape')?null:e.touches[0].clientX},{passive:true});
entry.addEventListener('touchend',e=>{if(touchStart==null)return;let d=e.changedTouches[0].clientX-touchStart;if(Math.abs(d)>48)show(page+(d<0?1:-1));touchStart=null},{passive:true});
entry.addEventListener('pointerdown',e=>{
 if(!view||drag||e.button||e.target.closest('button,a,#tape'))return;
 drag={id:e.pointerId,x:e.clientX,y:e.clientY};
 try{entry.setPointerCapture(e.pointerId)}catch(error){}
 view.hold();entry.classList.add('turning');get('lookHint').hidden=true
});
entry.addEventListener('pointermove',e=>{
 if(!drag||!view||e.pointerId!==drag.id)return;
 view.turn(e.clientX-drag.x,e.clientY-drag.y);drag.x=e.clientX;drag.y=e.clientY
});
const letGo=e=>{if(drag&&e.pointerId===drag.id){drag=null;entry.classList.remove('turning');view?.release()}};
entry.addEventListener('pointerup',letGo);entry.addEventListener('pointercancel',letGo);
entry.addEventListener('wheel',e=>{if(view&&!e.target.closest('#tape')){e.preventDefault();view.zoom(Math.exp(e.deltaY*.0012))}},{passive:false});
function showGallery(){
 entry.hidden=false;get('directory').close();get('walk3d').focus({preventScroll:true});
 look(current())
}
addEventListener('keydown',e=>{
 if(entry.hidden)return;
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();e.stopImmediatePropagation();show(page+(e.key==='ArrowRight'?1:-1))}
 // In a look-around view A and D turn, W and S tilt.
 const turn=view&&!e.ctrlKey&&!e.metaKey&&!e.altKey&&{a:[64,0],d:[-64,0],w:[0,48],s:[0,-48]}[e.key.toLowerCase()];
 if(turn){e.preventDefault();e.stopImmediatePropagation();get('lookHint').hidden=true;view.turn(...turn)}
},true);
get('galleryReturn').onclick=showGallery;
function fallback(){
 failed=true;showGallery();get('load').hidden=true;get('error').hidden=true;get('simLink').hidden=false;walk.hidden=true;
 status.textContent='3D is unavailable in this browser. Browse the campus views or try the original simulator.';
}
let interrupted=false;
function offerResume(){
 if(!interrupted||!app||busy||get('world').getContext('webgl2')?.isContextLost())return;
 failed=false;walk.hidden=false;walk.disabled=false;
 walk.querySelector('span').textContent='Resume 3D';
 status.textContent='Graphics restored. Resume at lower resolution or keep browsing.';
}
get('world').addEventListener('webglcontextlost',e=>{
 e.preventDefault();interrupted=true;fallback();get('simLink').focus({preventScroll:true})
});
get('world').addEventListener('webglcontextrestored',()=>{
 // Let Three rebuild its internal state before enabling the button.
 requestAnimationFrame(offerResume)
});
async function launch(){
 if(busy||failed)return;busy=true;walk.disabled=true;walk.querySelector('span').textContent='Loading 3D…';
 const message=document.querySelector('#load small');
 const observer=new MutationObserver(()=>{if(!failed)status.textContent=message.textContent});
 observer.observe(message,{subtree:true,childList:true,characterData:true});
 try{
   const loaded=!!app;
   if(!loaded){
     // Keep the lightweight still tour independent. Only fetch the engine and
     // model code once the visitor actually asks to walk.
     for(const file of ['three.module.js','cars.js?v=483ba1de','vehicle-surfaces.js?v=95af61fd','studio.js?v=dd244886','garages.js?v=6e6cc029','headquarters.js?v=7fd69fe4','academy.js?v=df1e990b','approach.js?v=4a04d741','plaza.js?v=49b498cf','stairs.js?v=9734d666','facades.js?v=2e43626e','pavilion.js?v=e530e9f8']){
       const link=document.createElement('link');link.rel='modulepreload';link.href='./'+file;document.head.append(link)
     }
     app=await import('./campus.js?v=4fefb015');
   }
   if(entry.dataset.interrupted){
     delete entry.dataset.interrupted;
     interrupted=true;fallback();
   }
   if(failed)return;
   if(interrupted){
     app.recoverGraphics();
     interrupted=false;get('simLink').hidden=true;
   }
   // A link's exact spot is used once. On a first load campus.js opened it before its first frame.
   const spot=between&&places[between],exact=place||(spot&&Math.abs(spot[1]-1.64)<.01?'go:'+[spot[0],spot[2],spot[3]].join(','):null);place=null;delete entry.dataset.see;
   if(exact)app.see(exact);
   else if(loaded||app.firstStop!==stops[page][0])app.openStop(stops[page][0]);
   entry.hidden=true;endLook();get('world').focus({preventScroll:true});status.textContent='';
 }catch(e){console.error(e);fallback()}
 finally{observer.disconnect();busy=false;walk.disabled=false;walk.querySelector('span').textContent='Walk in 3D';if(interrupted)offerResume()}
}
walk.onclick=launch;
if(first.walk)launch();
// A second link opened in the same tab moves the visitor without loading the page again.
addEventListener('hashchange',()=>{
 const next=linked();
 if(next.walk){
   place=next.exact;
   if(place&&!app)entry.dataset.see=place;
   if(next.stop>=0)show(next.stop,true);
   launch()
 }else if(next.stop>=0){
   if(entry.hidden)showGallery();
   show(next.stop)
 }
});
