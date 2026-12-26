// Roofs, outer walls and wayfinding for the three classroom buildings.
// Hall space, as in academy.js: local +Z faces the Commons. Units are metres.
// ctx carries what the campus has already built: {plant, stairs, approach}. It is empty in offline exports.
export function buildFacades(api,academy,ctx={}){
 const {T,scene,box,mat,label,texture,block}=api;
 const F=8.25,H=4.2,DECK=F+H+.9,CAP=F+H+1.9,pi=Math.PI;
 let seed=60125;
 const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
 const finish=(name,w,h,rx,ry,opt,draw)=>{
   const map=texture(w,h,draw);map.wrapS=map.wrapT=T.RepeatWrapping;map.repeat.set(rx,ry);
   const m=new T.MeshStandardMaterial({map,...opt});m.name=name;return m
 };
 // Light single-ply roof laid in lapped sheets.
 const membrane=finish('Roof membrane',256,256,12,5,{roughness:.93,metalness:0},(c,w,h)=>{
   c.fillStyle='#c6c8c5';c.fillRect(0,0,w,h);
   for(let i=0;i<60;i++){
     const x=rand()*w,y=rand()*h,r=14+rand()*46,g=c.createRadialGradient(x,y,0,x,y,r);
     g.addColorStop(0,rand()<.5?'rgba(255,255,255,.07)':'rgba(70,74,78,.07)');g.addColorStop(1,'rgba(0,0,0,0)');
     c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r)
   }
   c.fillStyle='rgba(88,94,98,.5)';c.fillRect(0,0,2,h);c.fillRect(128,0,2,h);c.fillRect(0,0,w,1);
   c.fillStyle='rgba(255,255,255,.35)';c.fillRect(2,0,1,h);c.fillRect(130,0,1,h)
 });
 // One solar module per repeat: sixty cells in an aluminium frame.
 const solar=finish('Solar panel',120,200,21,1,{roughness:.2,metalness:.35},(c,w,h)=>{
   c.fillStyle='#aeb7be';c.fillRect(0,0,w,h);
   c.fillStyle='#0a1428';c.fillRect(3,3,w-6,h-6);
   for(let j=0;j<10;j++)for(let i=0;i<6;i++){
     const n=Math.round(rand()*10),x=5+i*18.4,y=5+j*19.1;
     c.fillStyle='rgb('+(14+n)+','+(32+n)+','+(72+n)+')';c.fillRect(x,y,17,17.7);
     c.fillStyle='rgba(170,186,210,.22)';c.fillRect(x,y+5.6,17,.8);c.fillRect(x,y+11.6,17,.8)
   }
 });
 // Planted roof: low sedum in spring colour.
 const sedum=finish('Sedum roof',256,256,12,1,{roughness:1,metalness:0},(c,w,h)=>{
   c.fillStyle='#5f7b3c';c.fillRect(0,0,w,h);
   const greens=['#6f8f42','#4f6c33','#7d9a4a','#8aa04e','#5a7a45','#6b8a52'],accents=['#93784a','#a4566a','#c8bd4f','#b9708a','#d8d27a'];
   for(let i=0;i<1700;i++){
     const set=rand()<.86?greens:accents,r=set===greens?3+rand()*8:1.5+rand()*3.5;
     c.globalAlpha=.55+rand()*.4;c.fillStyle=set[Math.floor(rand()*set.length)];
     c.beginPath();c.ellipse(rand()*w,rand()*h,r,r*(.6+rand()*.6),rand()*pi,0,2*pi);c.fill()
   }
   c.globalAlpha=1
 });
 // Louvred screen around the roof plant.
 const louvre=finish('Roof louvre',32,64,1,6,{roughness:.55,metalness:.3},(c,w,h)=>{
   c.fillStyle='#868d93';c.fillRect(0,0,w,h);c.fillStyle='#3a4046';c.fillRect(0,h*.62,w,h*.38);
   c.fillStyle='rgba(255,255,255,.3)';c.fillRect(0,0,w,3)
 });
 const cap=mat(0xc4cacf,.5,.25),curb=mat(0xb1b5b8,.72,.08),rail=mat(0x9aa1a7,.5,.5),post=mat(0x565d64,.5,.4);
 const navy=mat(0x0b1f3b,.5,.2),red=mat(0x800000,.36,.3),steel=mat(0x0d1116,.46,.5);
 const batten=api.woods(api.CEDAR,'Cedar',{worn:.4}),cedar=[batten,batten,batten];
 const skyglass=new T.MeshStandardMaterial({color:0x2c4d66,roughness:.1,metalness:.45});skyglass.name='Glass skylight';
 const warm=new T.MeshBasicMaterial({color:0xffdcae});warm.name='LED warm sign';
 // Lettering at its natural width, so no name is stretched or squeezed.
 const EM={A:.722,B:.722,C:.722,D:.722,E:.667,F:.611,G:.778,H:.722,I:.278,J:.556,K:.722,L:.611,M:.833,N:.722,O:.778,P:.667,Q:.778,R:.722,S:.667,T:.611,U:.722,V:.667,W:.944,X:.667,Y:.667,Z:.611,' ':.278};
 const em=text=>[...text].reduce((sum,ch)=>sum+(EM[ch]||.6),0);
 function letters(p,text,x,y,z,h,rot=0,max=1e9){
   const natural=em(text)*.88/.98;
   if(natural*h>max)h=max/natural;
   return label(p,text,x,y,z,natural*h,h,rot)
 }
 const [sunX,,sunZ]=api.sun||[-40,46,-24],signs=[null];
 for(let i=1;i<4;i++){
   const hall=academy[i],name=hall.title.toUpperCase(),angle=hall.angle;
   const root=new T.Group();root.name='Roof and walls '+'ABCD'[i];root.rotation.y=angle;scene.add(root);
   // Roof: light deck, a bright cap on the parapet.
   box(root,0,DECK+.008,-43,49,.016,20.8,membrane);
   for(const z of [-32.45,-53.55])box(root,0,CAP+.03,z,49.94,.06,.46,cap);
   for(const d of [-1,1])box(root,d*24.65,CAP+.03,-43,.46,.06,21.56,cap);
   for(const z of [-32.28,-53.72])box(root,0,CAP-.07,z,49.98,.14,.05,cap);
   for(const d of [-1,1])box(root,d*24.82,CAP-.07,-43,.05,.14,21.48,cap);
   // Two rows of solar modules lean toward the sun on the outer half of the roof.
   const toward=sunX*Math.sin(angle)+sunZ*Math.cos(angle)>0?1:-1;
   for(const cx of [-12.5,12.5])for(const z of [-51.9,-49.6]){
     box(root,cx,DECK+.42,z,22.05,.045,1.75,solar).rotation.x=toward*.14;
     box(root,cx,DECK+.14,z+toward*.8,22.05,.28,.05,rail);
     box(root,cx,DECK+.26,z-toward*.8,22.05,.52,.05,rail)
   }
   // Screens hide the two air handlers that academy.js places on the roof.
   for(const ux of [-12,11]){
     for(const s of [-1,1]){box(root,ux,DECK+.78,-46+s*1.25,4.5,1.56,.07,louvre);box(root,ux+s*2.25,DECK+.78,-46,.07,1.56,2.57,louvre)}
     for(const a of [-1,1])for(const b of [-1,1])box(root,ux+a*2.25,DECK+.8,-46+b*1.25,.1,1.6,.1,post)
   }
   // One skylight over each classroom.
   for(const cx of [-15.72,0,15.72]){
     box(root,cx,DECK+.24,-42.9,7.4,.48,2.1,curb);
     box(root,cx,DECK+.5,-42.9,7.1,.05,1.8,skyglass);
     for(const s of [-1,1])box(root,cx,DECK+.53,-42.9+s*.93,7.3,.06,.07,cap);
     for(let k=-3;k<=3;k++)box(root,cx+k*1.2,DECK+.53,-42.9,.06,.06,1.9,cap)
   }
   // The subject name that academy.js lays flat on the roof sits on a navy field.
   const wide=Math.min(42,name.length*1.62);
   box(root,0,DECK+.033,-39.4,wide+2.6,.034,3.4,navy);
   box(root,0,DECK+.045,-41.16,wide+2.6,.058,.12,red);
   // Planted strip along the Commons edge.
   box(root,0,DECK+.09,-35.05,47.6,.18,3.7,sedum);
   for(const z of [-36.95,-33.15])box(root,0,DECK+.11,z,47.8,.22,.1,curb);
   for(const d of [-1,1])box(root,d*23.85,DECK+.11,-35.05,.1,.22,3.9,curb);
   // Outer wall of the classroom floor: the subject in tall letters between cedar battens.
   const tall=name.length>16?1.9:name.length>8?2.3:2.7,nameW=em(name)*.88*tall/.98;
   label(root,name,0,F+H/2+.12,-52.95,nameW,tall,pi);
   box(root,0,F+H/2+.12-tall/2-.2,-52.93,nameW*.6,.07,.04,red);
   const bw=Math.max(5,Math.min(13,(47.6-nameW)/2-3.2));
   for(const d of [-1,1]){
     for(let t=.2;t<bw;t+=.32)box(root,d*(23.8-t),F+H/2,-53,.11,H-.24,.12,cedar[Math.floor(rand()*3)]);
     for(const y of [F+.3,F+H-.3])box(root,d*(23.8-bw/2),y,-52.93,bw,.07,.05,steel)
   }
   box(root,0,F-.03,-53.71,49.62,.05,.04,red);
   // Commons side: cedar at both corners of the glass and a warm line of light under the roof.
   for(const d of [-1,1])for(let t=.1;t<2.8;t+=.32)box(root,d*(23.95-t),F+H/2,-32.6,.11,H-.1,.12,cedar[Math.floor(rand()*3)]);
   box(root,0,F+H-.1,-33.02,47.6,.05,.05,warm);
   // A sign at the foot of the stairs tells a visitor the classrooms are one floor up.
   const sign=new T.Group();sign.position.set(31.7,0,-33.9);sign.rotation.y=-.7;root.add(sign);
   box(sign,0,.06,0,2.95,.12,.5,curb);
   box(sign,0,1.27,0,2.7,2.3,.26,navy);
   box(sign,0,2.45,0,2.7,.06,.28,red);
   box(sign,0,.17,.145,2.4,.03,.03,warm);
   letters(sign,'CHAMPION UNIVERSITY',0,2.12,.14,.1);
   box(sign,0,1.98,.135,2.3,.016,.01,red);
   letters(sign,name,0,1.66,.14,.3,0,2.34);
   letters(sign,'CLASSROOMS',0,1.2,.14,.2);
   letters(sign,'UP ONE FLOOR',0,.92,.14,.14);
   letters(sign,'STAIRS AND ELEVATOR',0,.62,.14,.14);
   block(sign,0,0,2.7,.3);
   signs.push(hall.world(31.7,-33.9))
 }
 return {signs}
}
