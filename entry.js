// The pre-rendered stops use the same models as the interactive walkthrough.
// Look-around views are listed in around.js.
import {around} from './around.js?v=cc260cdd';
const get=id=>document.getElementById(id),entry=get('entry'),photo=get('photograph'),walk=get('walk3d'),status=get('status');
const stops=[['campus','Campus overview'],['entrance','Main entrance'],['bridge','Bridge over the race track'],['headquarters','Headquarters'],['garage','Training garage'],['lobby','Hanging engine'],['reception','Reception'],['waiting','Waiting room'],['lecture','Lecture hall'],['lesson','Ground floor classroom'],['office2','Service office'],['restroom','Restrooms'],['advisor','Service Advisor Training'],['dvi','DVI Training'],['owner','Shop Owner Training'],['tools','Tools'],['pool','Pool terrace & stage'],['roof','Helipad'],['office','Executive offices'],['v8','V8 exhibit'],['commons','The Commons'],['foodtruck','Food truck'],['simulators','Racing simulators'],['electronics','Electronics wall'],['toolwall','Tool wall'],['stairs','Stairs and elevator'],['cockpit','Driver’s seat'],['gallery','Classic car gallery'],['detail','Turntable close-up'],['cafe','Pit Lane Coffee'],['billiards','Billiards'],['track','Champion Circuit']];
const source=k=>'./views/'+k+'.jpg';
let page=0,touchStart,app,busy=false,failed=false;
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
let view=null,asked=0,drag=null,hintTimer=0;
function endLook(){
 asked++;drag=null;clearTimeout(hintTimer);
 entry.classList.remove('around','turning');get('lookHint').hidden=true;get('tourKind').textContent='Rendered tour';
 if(view){view.close();view=null}
}
async function look(key){
 endLook();
 const want=asked,spec=around[key];
 if(!spec||entry.hidden)return;
 try{
   const {lookAround}=await import('./panorama.js?v=3da9e5c8');
   const next=await lookAround(get('around'),spec[0],{yaw:innerWidth<innerHeight?spec[3]:spec[1],pitch:spec[2],drift:reduced?0:.03,lost:endLook});
   if(want!==asked||entry.hidden){next.close();return}
   view=next;entry.classList.add('around');get('tourKind').textContent='Look-around view';
   const hint=get('lookHint');hint.hidden=false;hintTimer=setTimeout(()=>{hint.hidden=true},7000)
 }catch(e){/* The still stays in place when the look-around view cannot open. */}
}
const buttons=stops.map(([key,title],i)=>{
 const button=document.createElement('button'),image=new Image();
 image.src='./thumbs/'+key+'.jpg';image.decoding='async';image.fetchPriority='low';image.alt='';image.draggable=false;button.append(image);
 button.title=title;button.setAttribute('aria-label',title);button.onclick=()=>show(i);
 get('tape').append(button);return button
});
function show(i,still){
 page=(i+stops.length)%stops.length;
 const [key,title]=stops[page];photo.src=source(key);photo.alt=title;get('stopName').textContent=title;
 entry.dataset.view=key;
 buttons.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===page)));
 const row=get('tape'),b=buttons[page];
 row.scrollTo({left:b.offsetLeft-row.offsetLeft-(row.clientWidth-b.clientWidth)/2,behavior:'instant'});
 if(still)endLook();else look(key)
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
 look(stops[page][0])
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
     for(const file of ['three.module.js','cars.js?v=483ba1de','vehicle-surfaces.js?v=95af61fd','studio.js?v=0689c162','garages.js?v=0b527b27','headquarters.js?v=ad91fd52','academy.js?v=01de647b','approach.js?v=ed3c66f1','plaza.js?v=34725431','stairs.js?v=6d3272f5','facades.js?v=917ca7ce','pavilion.js?v=5816d495']){
       const link=document.createElement('link');link.rel='modulepreload';link.href='./'+file;document.head.append(link)
     }
     app=await import('./campus.js?v=5adf4b0f');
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
   const exact=place;place=null;delete entry.dataset.see;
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
