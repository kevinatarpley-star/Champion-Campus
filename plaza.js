// The Commons at play. A food truck, racing simulators, an electronics wall and a tool wall
// stand where four of the car displays used to be. Lettering only, no brand names.
import {foodTruck} from './plaza-truck.js?v=b0149b6d';
import {racingRigs} from './plaza-rigs.js?v=b623416a';
export function buildPlaza(api){
 const {T,scene,box,cyl,mat,mesh,label,block,texture,shadow}=api;
 const pi=Math.PI,tau=2*pi,R=24.8;
 // Fine parts that only a visitor in or near the Commons can make out.
 const near=[];
 // The offline export replaces contact shadows with nothing.
 const decals=!!shadow(new T.Group(),0,0,1,1);
 let seed=90417;
 const rnd=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
 const navy=api.clad(mat(0x0b1f3b,.34,.42)),steel=mat(0x0d1116,.46,.5),chrome=mat(0xbdc6c9,.26,.78),inox=mat(0xaeb7bd,.28,.8);
 const red=mat(0xc8141f,.3,.3),maroon=mat(0x800000,.36,.3),rubber=mat(0x14181b,.82),dark=mat(0x0a0d11,.6,.2),pale=mat(0xe9e7df,.55,.05);
 const {oak}=api.salonFinishes,glassy=mat(0x101820,.12,.7),amber=mat(0xd69a2c,.5,.1);
 const warm=new T.MeshBasicMaterial({color:0xffdcae});warm.name='LED warm plaza';
 const plane=new T.PlaneGeometry();
 const lit=(w,h,draw)=>{const m=new T.MeshBasicMaterial({map:texture(w,h,draw),toneMapped:false});m.name='Screen';return m};
 const printed=(w,h,draw)=>{const m=new T.MeshStandardMaterial({map:texture(w,h,draw),roughness:.62,metalness:.04});m.name='Printed panel';return m};
 const panel=(p,m,x,y,z,w,h,r=0)=>{const o=mesh(p,plane,m,x,y,z,r);o.scale.set(w,h,1);return o};
 // Rounded rectangle path, for canvases without roundRect.
 const rr=(c,x,y,w,h,r)=>{c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath()};
 const up=new T.Vector3(0,0,1);
 // A thin member between two points in the parent's own space.
 function strut(p,a,b,t,m){
   const va=new T.Vector3(...a),vb=new T.Vector3(...b),d=vb.clone().sub(va),o=box(p,(a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2,t,t,d.length(),m);
   o.quaternion.setFromUnitVectors(up,d.normalize());return o
 }
 // A string of warm bulbs that sags between two points.
 function festoon(p,a,b,sag=.45){
   const n=Math.max(4,Math.round(Math.hypot(b[0]-a[0],b[2]-a[2])/.42));let last=a;
   for(let i=1;i<=n;i++){
     const t=i/n,q=[a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t-sag*4*t*(1-t),a[2]+(b[2]-a[2])*t];
     strut(p,last,q,.012,steel);if(i<n){box(p,q[0],q[1]-.05,q[2],.03,.05,.03,steel);cyl(p,q[0],q[1]-.11,q[2],.045,.03,.09,warm,8)}
     last=q
   }
 }
 const post=(p,x,z,h)=>{cyl(p,x,h/2,z,.045,.06,h,steel,10);cyl(p,x,.03,z,.2,.22,.06,steel,16);block(p,x,z,.3,.3)};
 // Each station faces the middle of the Commons: +z is toward the turntable.
 function station(i,name){
   const a=(i+.5)*pi/2,g=new T.Group();g.name='Plaza '+name;
   g.position.set(Math.sin(a)*R,0,Math.cos(a)*R);g.rotation.y=a+pi;scene.add(g);return g
 }
 const stool=(p,x,z)=>{cyl(p,x,.74,z,.19,.19,.05,dark,18);cyl(p,x,.37,z,.022,.022,.72,chrome,8);cyl(p,x,.02,z,.2,.22,.03,chrome,18);cyl(p,x,.28,z,.15,.15,.012,chrome,14)};
 const fascia=(p,text,w,y=3.55,z=-1.33)=>{
   box(p,0,y,z-.1,6.4,.62,.26,navy);box(p,0,y-.33,z+.04,6.4,.05,.03,maroon);
   label(p,text,0,y,z+.04,w,.34);
   for(const x of [-3,3]){cyl(p,x,1.6,z-.1,.07,.07,3.2,steel,12);cyl(p,x,.04,z-.1,.26,.3,.08,steel,16)}
 };

 // ---------- Food truck ----------
 {
   const g=station(0,'food truck'),Z=-1.45;
   const menu=lit(256,384,(c,w,h)=>{
     c.fillStyle='#11161b';c.fillRect(0,0,w,h);c.strokeStyle='#c8141f';c.lineWidth=6;c.strokeRect(5,5,w-10,h-10);
     c.fillStyle='#ffdcae';c.textAlign='center';c.font='bold 44px Arial, sans-serif';c.fillText('MENU',w/2,58);
     c.fillStyle='#c8141f';c.fillRect(46,72,w-92,4);
     c.fillStyle='#f1f2f4';c.font='bold 30px Arial, sans-serif';
     ['TACOS','BURGERS','BBQ','HOT DOGS','FRIES','COLD DRINKS','COFFEE'].forEach((t,i)=>c.fillText(t,w/2,122+i*40))
   });
   // The van stands with its curb side, and so its serving window, toward the middle of the Commons.
   near.push(foodTruck(api,g,{menu,z:Z}).fine);
   // Lights strung from the roof to two posts, and tables to stand at.
   post(g,-4.3,2.7,3.7);post(g,4.5,2.7,3.7);
   festoon(g,[-3.1,3.16,Z+1.1],[-4.3,3.66,2.7]);festoon(g,[2.3,3.16,Z+1.1],[4.5,3.66,2.7]);festoon(g,[-4.3,3.66,2.7],[4.5,3.66,2.7],.6);
   for(const [x,z] of [[-2.7,1.5],[-.5,2.35],[2.2,2.2],[4.0,.9]]){
     cyl(g,x,1.08,z,.36,.36,.04,oak,22);cyl(g,x,.55,z,.03,.03,1.06,chrome,8);cyl(g,x,.02,z,.24,.26,.04,chrome,18);block(g,x,z,.66,.66);
     cyl(g,x+.12,1.16,z+.05,.04,.035,.12,red,10);box(g,x-.12,1.115,z-.06,.13,.03,.13,pale)
   }
   const sign=box(g,-4.15,.5,.55,.62,1.0,.04,dark);sign.rotation.x=-.2;
   const chalk=lit(128,192,(c,w,h)=>{c.fillStyle='#161b20';c.fillRect(0,0,w,h);c.fillStyle='#ffdcae';c.textAlign='center';c.font='bold 40px Arial, sans-serif';c.fillText('OPEN',w/2,70);c.fillStyle='#f1f2f4';c.font='bold 22px Arial, sans-serif';c.fillText('ORDER',w/2,118);c.fillText('HERE',w/2,146)});
   const board=panel(g,chalk,-4.15,.52,.585,.54,.86);board.rotation.x=-.2;
   cyl(g,-3.75,.42,1.75,.24,.2,.84,steel,24);cyl(g,-3.75,.85,1.75,.25,.25,.03,maroon,24);block(g,-3.75,1.75,.5,.5);
   // Small blocks follow the truck closely, since each one is squared up to the campus grid.
   for(let x=-3;x<=3.01;x+=1.2)for(const z of [Z-.55,Z+.55])block(g,x,z,1.25,1.0);
   if(decals)shadow(g,0,Z,8.8,4.4,.62,.016)
 }

 // ---------- Electronics wall ----------
 {
   const g=station(1,'electronics');
   // The screen carries only what Kev has given: the subject and the name. No made-up readings.
   const wall=lit(1024,440,(c,w,h)=>{
     const k=c.createLinearGradient(0,0,w,h);k.addColorStop(0,'#0a1626');k.addColorStop(.6,'#0f2742');k.addColorStop(1,'#08111d');c.fillStyle=k;c.fillRect(0,0,w,h);
     c.fillStyle='#800000';c.fillRect(74,118,10,204);
     c.fillStyle='#b9c7d4';c.font='600 27px Arial, sans-serif';c.fillText('C H A M P I O N    U N I V E R S I T Y',112,146);
     c.fillStyle='#f4f6f8';c.font='bold 104px Arial, sans-serif';c.fillText('DVI TRAINING',106,262,840);
     c.fillStyle='#d9c3a0';c.font='600 34px Arial, sans-serif';c.fillText('Raise the Standard',112,320)
   });
   box(g,0,1.95,-1.5,6.1,2.9,.28,navy);box(g,0,1.95,-1.36,5.84,2.62,.04,dark);panel(g,wall,0,1.95,-1.335,5.7,2.45);
   fascia(g,'ELECTRONICS',2.6);
   // A bench to stand at. Scan tools and meters come back when they are accurate to the real ones.
   box(g,0,.44,.25,4.4,.84,.72,dark);box(g,0,.885,.25,4.5,.05,.8,inox);box(g,0,.1,.62,4.4,.06,.04,warm);
   for(const x of [-1.3,0,1.3])stool(g,x,1.0);
   for(const x of [-2,0,2]){block(g,x,-1.5,2.2,.5);block(g,x*.75,.25,1.6,.9)}
   if(decals)shadow(g,0,-.6,8,4.4,.5,.016)
 }

 // ---------- Tool wall ----------
 // One set of combination wrenches, 8 to 24 mm, and nothing else. A tool stands here only when it
 // is built from published dimensions (Kev, 2026-12-25). Source: the maker's table for the Stubai
 // 2045 combination wrench, DIN 3113 A / ISO 3318 (stubai.com, read 2026-12-25), one row per size:
 // size across flats, ring thickness and width, open-end thickness and width, overall length, in mm.
 // The ring is a true twelve-point (two hexagons across the size, 30 degrees apart), it is cranked
 // 15 degrees, and the jaw stands 15 degrees off the handle. The table does not give the section of
 // the handle between the heads: that one part is drawn to blend into them.
 const WRENCHES=[[8,6,13.2,3.8,20.8,120],[9,6.5,14.5,4,23,130],[10,7,16,4.2,24,140],[11,7.5,17.5,4.5,27,150],[12,8,19,4.8,28.5,160],[13,8.5,20,5,31,170],[14,9,21.5,5.2,32.8,180],[15,9.5,23,5.5,35,190],[16,10,24,5.8,36,200],[17,10.5,26,6,39,210],[18,11,27,6.2,41,220],[20,12,30,6.8,45.2,240],[21,12.5,31,7,46.5,252],[22,13,33,7.2,49,262],[23,13.5,34,7.6,50.5,270],[24,14,36,8,53.5,282]];
 const wrenchChrome=new T.MeshStandardMaterial({color:0xc9ced2,roughness:.2,metalness:1});wrenchChrome.name='Chrome vanadium';
 function wrench(p,x,y,z,[S,ringThick,ringWide,openThick,openWide,length]){
   const g=new T.Group();g.position.set(x,y,z);g.scale.setScalar(.001);p.add(g);
   const solid=(shape,thick,round)=>{const a=new T.ExtrudeGeometry(shape,{depth:thick-2*round,bevelEnabled:true,bevelThickness:round,bevelSize:round,bevelOffset:-round,bevelSegments:3,curveSegments:22});a.translate(0,0,-(thick-2*round)/2);return a};
   // Handle axis: +y runs to the open end. The two centres are as far apart as the overall length allows.
   const tilt=pi/12,ringY=-(length/2-ringWide/2*Math.cos(tilt)),openY=length/2-openWide/2;
   const R=openWide/2,h=S/2,deep=.56*S,edge=Math.sqrt(R*R-h*h),a0=Math.atan2(edge,h),f=.22*S;
   const jaw=new T.Shape();jaw.moveTo(h,edge);jaw.lineTo(h,-deep+f);jaw.quadraticCurveTo(h,-deep,h-f,-deep);jaw.lineTo(-h+f,-deep);jaw.quadraticCurveTo(-h,-deep,-h,-deep+f);jaw.lineTo(-h,edge);jaw.absarc(0,0,R,pi-a0,tau+a0,false);
   mesh(g,solid(jaw,openThick,openThick*.16),wrenchChrome,0,openY,0).rotation.z=-tilt;
   const ring=new T.Shape();ring.absarc(0,0,ringWide/2,0,tau,false);
   const bore=new T.Path();for(let k=0;k<=24;k++){const r=k%2?h/Math.cos(tilt):S/Math.sqrt(3),a=k*tilt;k?bore.lineTo(r*Math.cos(a),r*Math.sin(a)):bore.moveTo(r,0)}
   ring.holes.push(bore);mesh(g,solid(ring,ringThick,ringThick*.12),wrenchChrome,0,ringY,ringThick*.18).rotation.x=tilt;
   const w0=(.68*S+1)/2,w1=(.60*S+1)/2,thick=.3*S+1,y0=openY-R*.72,y1=ringY+ringWide/2*.62,bar=new T.Shape();
   bar.moveTo(-w0*1.45,y0+R*.2);bar.quadraticCurveTo(-w0,y0-S*.5,-w0,y0-S);bar.lineTo(-w1,y1+S*.5);bar.quadraticCurveTo(-w1*1.02,y1,-w1*1.25,y1-S*.12);bar.lineTo(w1*1.25,y1-S*.12);bar.quadraticCurveTo(w1*1.02,y1,w1,y1+S*.5);bar.lineTo(w0,y0-S);bar.quadraticCurveTo(w0,y0-S*.5,w0*1.45,y0+R*.2);
   mesh(g,solid(bar,thick,thick*.42),wrenchChrome,0,0,0)
 }
 {
   const g=station(2,'tools'),slat=api.salonFinishes?.walnut||oak;
   box(g,0,1.4,-1.5,3.9,2.8,.24,navy);box(g,0,2.83,-1.5,4.0,.06,.3,steel);box(g,0,.07,-1.44,3.96,.14,.3,steel);
   for(let i=0;i<9;i++)for(const s of [-1,1])box(g,s*(1.13+i*.1),1.45,-1.36,.055,2.6,.05,slat);
   label(g,'TOOLS',0,2.36,-1.37,1.0,.3);
   // The set lies on a dark board in a black frame, under its own lamp.
   box(g,0,1.5,-1.365,1.74,.52,.03,steel);box(g,0,1.5,-1.346,1.68,.46,.012,mat(0x24282c,.96));
   box(g,0,1.80,-1.276,1.74,.03,.16,steel);{const glow=new T.MeshBasicMaterial({color:0xfff0dc});glow.name='LED warm tools';box(g,0,1.783,-1.262,1.66,.008,.05,glow)}
   WRENCHES.forEach((row,i)=>{const x=-.765+i*.102;wrench(g,x,1.525,-1.329,row);label(g,String(row[0]),x,1.325,-1.338,.05,.026)});
   api.litSpace?.(g,[0,1.52,-1.27],[.9,.27,.11],1);
   box(g,0,.45,-1.12,2.2,.06,.5,slat);for(const s of [-1,1])box(g,s*.98,.22,-1.12,.05,.44,.44,steel);
   for(const x of [-1,1])block(g,x,-1.4,2.0,.6);
   if(decals)shadow(g,0,-1.2,5,2.6,.5,.016)
 }

 // ---------- Racing simulators ----------
 {
   const g=station(3,'simulators');
   box(g,0,.11,-.55,8.6,.22,3.7,navy);box(g,0,.205,1.305,8.6,.03,.02,warm);box(g,0,.225,-.55,8.4,.012,3.5,mat(0x474c52,.94,0));
   // The driver faces away from the Commons, so the crowd sees the screens over a shoulder.
   near.push(racingRigs(api,g));
   for(const x of [-4.1,4.1])for(const z of [-2.2,1.1]){cyl(g,x,1.72,z,.06,.06,3.0,steel,12);block(g,x,z,.3,.3)}
   box(g,0,3.28,-.55,8.6,.12,3.7,navy);box(g,0,3.2,-.55,8.3,.03,3.4,dark);const lamp=new T.MeshBasicMaterial({color:0xfff0dc});lamp.name='LED warm rigs';for(const x of [-2.8,0,2.8])for(const z of [-1.5,.35])box(g,x,3.17,z,1.8,.02,.1,lamp);
   box(g,0,3.52,1.24,8.6,.5,.1,navy);box(g,0,3.25,1.3,8.6,.05,.03,maroon);label(g,'RACING SIMULATORS',0,3.52,1.3,5.2,.32);
   for(let x=-3.6;x<=3.61;x+=1.2)for(const z of [-1.7,-.55,.6])block(g,x,z,1.1,1.0);
   if(decals)shadow(g,0,-.55,10,5,.5,.016)
 }
 // Each station also has a place to stand and look at it, a little to one side.
 const names=['Food truck','Electronics wall','Tool wall','Racing simulators'],spots=[];
 for(let i=0;i<4;i++){
   const a=(i+.5)*pi/2,x=Math.sin(a)*R,z=Math.cos(a)*R,b=a+(i%2?-.32:.32),vx=Math.sin(b)*17.6,vz=Math.cos(b)*17.6;
   // The tool wall is looked at from close by: its wrenches are life size, the smallest no longer than a hand is wide.
   const view=i===2?[x-Math.sin(a)*.12,z-Math.cos(a)*.12,Math.atan2(Math.sin(a),-Math.cos(a)),-.03]:[vx,vz,Math.atan2(x-vx,vz-z),.02];
   spots.push({x,z,title:names[i],view})
 }
 return {spots,
  // Shows or hides the fine parts for where the visitor stands. True when that changed.
  nearBy({x,y,z}){const show=Math.hypot(x,y,z)<78;if(near[0].visible===show)return false;for(const o of near)o.visible=show;return true}}
}
