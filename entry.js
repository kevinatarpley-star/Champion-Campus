// The pre-rendered stops use the same models as the interactive walkthrough.
const get=id=>document.getElementById(id),entry=get('entry'),photo=get('photograph'),walk=get('walk3d'),status=get('status');
const stops=[['campus','Campus overview'],['entrance','Main entrance'],['bridge','Bridge over the race track'],['headquarters','Headquarters'],['advisor','Service Advisor Training'],['dvi','DVI Training'],['owner','Shop Owner Training'],['tools','Tools'],['pool','Pool terrace & stage'],['roof','Helipad'],['office','Executive offices'],['v8','V8 exhibit'],['commons','The Commons'],['garage','Training garage'],['cockpit','Driver’s seat'],['gallery','Classic car gallery'],['detail','Turntable close-up'],['cafe','Pit Lane Coffee'],['billiards','Billiards'],['track','Champion Circuit']];
const source=k=>'./views/'+k+'.jpg';
let page=0,touchStart,app,busy=false,failed=false;
const buttons=stops.map(([key,title],i)=>{
 const button=document.createElement('button'),image=new Image();
 image.src='./thumbs/'+key+'.jpg';image.decoding='async';image.fetchPriority='low';image.alt='';image.draggable=false;button.append(image);
 button.title=title;button.setAttribute('aria-label',title);button.onclick=()=>show(i);
 get('tape').append(button);return button
});
function show(i){
 page=(i+stops.length)%stops.length;
 const [key,title]=stops[page];photo.src=source(key);photo.alt=title;get('stopName').textContent=title;
 entry.dataset.view=key;
 buttons.forEach((b,i)=>b.setAttribute('aria-pressed',String(i===page)));
 const row=get('tape'),b=buttons[page];
 row.scrollTo({left:b.offsetLeft-row.offsetLeft-(row.clientWidth-b.clientWidth)/2,behavior:'instant'})
}
const direct=stops.findIndex(([k])=>k===location.hash.slice(1));
show(Math.max(0,direct));
const fit=get('fit');
function framePhoto(value){
  entry.classList.toggle('fit',value);
  fit.setAttribute('aria-pressed',String(value));
  fit.setAttribute('aria-label',value?'Fill screen':'Show entire image');
  fit.title=fit.getAttribute('aria-label');
}
fit.onclick=()=>framePhoto(!entry.classList.contains('fit'));
get('prev').onclick=()=>show(page-1);get('next').onclick=()=>show(page+1);
entry.addEventListener('touchstart',e=>{touchStart=e.target.closest('#tape')?null:e.touches[0].clientX},{passive:true});
entry.addEventListener('touchend',e=>{if(touchStart==null)return;let d=e.changedTouches[0].clientX-touchStart;if(Math.abs(d)>48)show(page+(d<0?1:-1));touchStart=null},{passive:true});
function showGallery(){
 entry.hidden=false;get('directory').close();get('walk3d').focus({preventScroll:true});
}
addEventListener('keydown',e=>{
 if(entry.hidden)return;
 if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();e.stopImmediatePropagation();show(page+(e.key==='ArrowRight'?1:-1))}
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
     for(const file of ['three.module.js','cars.js?v=6','vehicle-surfaces.js?v=6','studio.js?v=11','garages.js?v=12','headquarters.js?v=12','academy.js?v=14','approach.js?v=15','pavilion.js']){
       const link=document.createElement('link');link.rel='modulepreload';link.href='./'+file;document.head.append(link)
     }
     app=await import('./campus.js?v=15');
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
   if(loaded||app.firstStop!==stops[page][0])app.openStop(stops[page][0]);
   entry.hidden=true;get('world').focus({preventScroll:true});status.textContent='';
 }catch(e){console.error(e);fallback()}
 finally{observer.disconnect();busy=false;walk.disabled=false;walk.querySelector('span').textContent='Walk in 3D';if(interrupted)offerResume()}
}
walk.onclick=launch;
if(location.hash==='#walk')launch();
