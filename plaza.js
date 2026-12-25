// The Commons at play. A food truck, racing simulators, an electronics wall and a tool wall
// stand where four of the car displays used to be. Lettering only, no brand names.
export function buildPlaza(api){
 const {T,scene,box,cyl,mat,mesh,label,block,texture,shadow}=api;
 const pi=Math.PI,tau=2*pi,R=24.8;
 // The offline export replaces contact shadows with nothing.
 const decals=!!shadow(new T.Group(),0,0,1,1);
 let seed=90417;
 const rnd=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
 const navy=mat(0x0b1f3b,.34,.42),steel=mat(0x0d1116,.46,.5),chrome=mat(0xbdc6c9,.26,.78),inox=mat(0xaeb7bd,.28,.8);
 const red=mat(0xc8141f,.3,.3),maroon=mat(0x800000,.36,.3),rubber=mat(0x14181b,.82),dark=mat(0x0a0d11,.6,.2),pale=mat(0xe9e7df,.55,.05);
 const oak=mat(0x9a6a3f,.58,.05),glassy=mat(0x101820,.12,.7),amber=mat(0xd69a2c,.5,.1);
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
   box(g,0,.56,Z,6.5,.26,2.0,steel);
   box(g,.55,1.96,Z,5.3,2.52,2.3,navy);box(g,.55,3.25,Z,5.34,.07,2.34,pale);
   // Cab with a raked windscreen.
   box(g,-2.7,1.42,Z,1.3,1.46,2.2,navy);box(g,-2.6,2.5,Z,1.1,.7,2.16,navy);
   const screen=box(g,-3.27,2.42,Z,.05,.86,2.0,glassy);screen.rotation.z=-.2;
   for(const s of [-1,1])box(g,-2.72,2.47,Z+s*1.105,.8,.6,.02,glassy);
   box(g,-3.4,.78,Z,.14,.26,2.3,chrome);box(g,3.25,.7,Z,.12,.22,2.3,chrome);
   for(const s of [-1,1]){cyl(g,-3.37,1.22,Z+s*.78,.13,.13,.05,warm,14).rotation.z=pi/2;box(g,3.21,1.3,Z+s*.9,.03,.3,.16,red)}
   for(const x of [-2.45,2.05])for(const s of [-1,1]){
     cyl(g,x,.43,Z+s*.92,.43,.43,.3,rubber,22).rotation.x=pi/2;cyl(g,x,.43,Z+s*1.08,.2,.2,.03,chrome,16).rotation.x=pi/2;
     box(g,x,.94,Z+s*1.16,1.14,.1,.04,navy)
   }
   for(const s of [-1,1]){box(g,.55,1.12,Z+s*1.16,5.3,.2,.02,red);box(g,.55,.96,Z+s*1.16,5.3,.05,.02,pale)}
   // Service side: the lit kitchen, a steel counter, a striped awning and the menu.
   const kitchen=lit(512,192,(c,w,h)=>{
     const k=c.createLinearGradient(0,0,0,h);k.addColorStop(0,'#ffe2b0');k.addColorStop(.6,'#f0b56a');k.addColorStop(1,'#8a5a2c');c.fillStyle=k;c.fillRect(0,0,w,h);
     c.fillStyle='#5a4a3a';c.fillRect(0,34,w,7);c.fillRect(0,86,w,6);
     for(let i=0;i<22;i++){c.fillStyle=['#c8141f','#e9e7df','#2f5a2c','#d69a2c','#6b4a2c'][i%5];const x=14+i*23;c.fillRect(x,i%2?14:54,15,i%2?20:32)}
     c.fillStyle='#9aa3a8';c.fillRect(300,96,170,60);c.fillStyle='#2a3036';c.fillRect(312,104,146,8);
     c.fillStyle='#3a2a1e';c.fillRect(0,150,w,42);c.fillStyle='#aeb7bd';c.fillRect(40,112,120,40);c.fillStyle='#c8141f';c.fillRect(190,120,26,30);c.fillStyle='#e9e7df';c.fillRect(224,124,22,26)
   });
   box(g,1.05,2.15,Z+1.12,3.1,1.3,.1,dark);panel(g,kitchen,1.05,2.15,Z+1.176,2.9,1.1);
   box(g,1.05,1.52,Z+1.36,3.2,.05,.46,inox);box(g,1.05,1.3,Z+1.2,3.2,.4,.04,inox);
   const stripe=printed(256,64,(c,w,h)=>{for(let i=0;i<8;i++){c.fillStyle=i%2?'#f1f2f4':'#c8141f';c.fillRect(i*w/8,0,w/8,h)}c.fillStyle='rgba(0,0,0,.12)';c.fillRect(0,h-6,w,6)});
   stripe.side=T.DoubleSide;
   const awning=box(g,1.05,3.0,Z+1.85,3.4,.04,1.5,stripe);awning.rotation.x=.3;
   for(const x of [-.6,2.7])strut(g,[x,2.86,Z+1.17],[x,2.82,Z+2.52],.03,chrome);
   box(g,1.05,2.74,Z+1.2,3.0,.04,.05,warm);
   const menu=lit(256,384,(c,w,h)=>{
     c.fillStyle='#11161b';c.fillRect(0,0,w,h);c.strokeStyle='#c8141f';c.lineWidth=6;c.strokeRect(5,5,w-10,h-10);
     c.fillStyle='#ffdcae';c.textAlign='center';c.font='bold 44px Arial, sans-serif';c.fillText('MENU',w/2,58);
     c.fillStyle='#c8141f';c.fillRect(46,72,w-92,4);
     c.fillStyle='#f1f2f4';c.font='bold 30px Arial, sans-serif';
     ['TACOS','BURGERS','BBQ','HOT DOGS','FRIES','COLD DRINKS','COFFEE'].forEach((t,i)=>c.fillText(t,w/2,122+i*40))
   });
   box(g,-1.42,2.0,Z+1.17,1.08,1.6,.04,steel);panel(g,menu,-1.42,2.0,Z+1.195,1.0,1.5);
   label(g,'FOOD TRUCK',1.05,2.6,Z-1.165,3.4,.46,pi);
   box(g,1.05,3.52,Z+1.08,3.2,.5,.08,navy);box(g,1.05,3.3,Z+1.13,3.2,.05,.03,maroon);label(g,'FOOD TRUCK',1.05,3.54,Z+1.13,2.5,.32);
   // Roof kit.
   box(g,1.6,3.5,Z,.9,.42,.9,inox);cyl(g,-.4,3.5,Z+.3,.2,.24,.44,inox,14);box(g,2.6,3.42,Z-.4,.7,.28,.6,pale);
   // Lights strung from the roof to two posts, and tables to stand at.
   post(g,-4.3,2.7,3.7);post(g,4.5,2.7,3.7);
   festoon(g,[-2.05,3.28,Z+1.15],[-4.3,3.66,2.7]);festoon(g,[3.15,3.28,Z+1.15],[4.5,3.66,2.7]);festoon(g,[-4.3,3.66,2.7],[4.5,3.66,2.7],.6);
   for(const [x,z] of [[-2.7,1.5],[-.5,2.35],[2.2,2.2],[4.0,.9]]){
     cyl(g,x,1.08,z,.36,.36,.04,oak,22);cyl(g,x,.55,z,.03,.03,1.06,chrome,8);cyl(g,x,.02,z,.24,.26,.04,chrome,18);block(g,x,z,.66,.66);
     cyl(g,x+.12,1.16,z+.05,.04,.035,.12,red,10);box(g,x-.12,1.115,z-.06,.13,.03,.13,pale)
   }
   const sign=box(g,-4.15,.5,.55,.62,1.0,.04,dark);sign.rotation.x=-.2;
   const chalk=lit(128,192,(c,w,h)=>{c.fillStyle='#161b20';c.fillRect(0,0,w,h);c.fillStyle='#ffdcae';c.textAlign='center';c.font='bold 40px Arial, sans-serif';c.fillText('OPEN',w/2,70);c.fillStyle='#f1f2f4';c.font='bold 22px Arial, sans-serif';c.fillText('ORDER',w/2,118);c.fillText('HERE',w/2,146)});
   const board=panel(g,chalk,-4.15,.52,.585,.54,.86);board.rotation.x=-.2;
   cyl(g,3.75,.42,-.2,.24,.2,.84,steel,16);cyl(g,3.75,.85,-.2,.25,.25,.03,maroon,16);block(g,3.75,-.2,.5,.5);
   // Small blocks follow the truck closely, since each one is squared up to the campus grid.
   for(let x=-3;x<=3.01;x+=1.2)for(const z of [Z-.5,Z+.5])block(g,x,z,1.1,.9);
   if(decals)shadow(g,0,Z,8.2,4.4,.62,.016)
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
   box(g,0,1.80,-1.29,1.74,.03,.13,steel);box(g,0,1.783,-1.29,1.66,.008,.05,warm);
   WRENCHES.forEach((row,i)=>{const x=-.765+i*.102;wrench(g,x,1.525,-1.329,row);label(g,String(row[0]),x,1.325,-1.338,.05,.026)});
   box(g,0,.45,-1.12,2.2,.06,.5,slat);for(const s of [-1,1])box(g,s*.98,.22,-1.12,.05,.44,.44,steel);
   for(const x of [-1,1])block(g,x,-1.4,2.0,.6);
   if(decals)shadow(g,0,-1.2,5,2.6,.5,.016)
 }

 // ---------- Racing simulators ----------
 {
   const g=station(3,'simulators');
   const view=texture(1536,288,(c,w,h)=>{
     const sky=c.createLinearGradient(0,0,0,h*.5);sky.addColorStop(0,'#2c64bd');sky.addColorStop(1,'#cfe1f1');c.fillStyle=sky;c.fillRect(0,0,w,h*.5);
     c.fillStyle='#2f5a2c';c.beginPath();c.moveTo(0,h*.5);for(let x=0;x<=w;x+=24)c.lineTo(x,h*.5-18-14*Math.sin(x/90)-8*Math.sin(x/37));c.lineTo(w,h*.5);c.fill();
     c.fillStyle='#588f3e';c.fillRect(0,h*.5,w,h*.5);
     // The road runs to a vanishing point in the centre screen.
     const vx=w*.5,vy=h*.5;c.fillStyle='#3c3e42';c.beginPath();c.moveTo(vx-10,vy);c.lineTo(vx+10,vy);c.lineTo(vx+470,h);c.lineTo(vx-470,h);c.fill();
     for(let i=0;i<9;i++){const t0=(i/9)**2.2,t1=((i+.5)/9)**2.2;for(const s of [-1,1]){c.fillStyle=i%2?'#f1f2f4':'#c8141f';c.beginPath();c.moveTo(vx+s*(10+460*t0),vy+(h-vy)*t0);c.lineTo(vx+s*(10+460*t1),vy+(h-vy)*t1);c.lineTo(vx+s*(10+520*t1),vy+(h-vy)*t1);c.lineTo(vx+s*(10+520*t0),vy+(h-vy)*t0);c.fill()}}
     c.fillStyle='#e7e5dc';for(let i=1;i<9;i++){const t0=(i/9)**2.2,t1=((i+.35)/9)**2.2;c.beginPath();c.moveTo(vx-1-3*t0,vy+(h-vy)*t0);c.lineTo(vx+1+3*t0,vy+(h-vy)*t0);c.lineTo(vx+1+3*t1,vy+(h-vy)*t1);c.lineTo(vx-1-3*t1,vy+(h-vy)*t1);c.fill()}
     c.fillStyle='#0b1f3b';c.fillRect(vx-150,vy-64,300,30);c.fillStyle='#800000';c.fillRect(vx-150,vy-36,300,4);c.fillStyle='#f1f2f4';c.font='bold 19px Arial, sans-serif';c.textAlign='center';c.fillText('CHAMPION UNIVERSITY',vx,vy-43);
     c.fillStyle='#e8e9e5';c.fillRect(vx-140,vy-34,6,34);c.fillRect(vx+134,vy-34,6,34);
   });
   const part=k=>{const map=view.clone();map.repeat.set(1/3,1);map.offset.set(k/3,0);map.needsUpdate=true;const m=new T.MeshBasicMaterial({map,toneMapped:false});m.name='Screen';return m};
   const screens=[part(0),part(1),part(2)];
   box(g,0,.11,-.55,8.6,.22,3.7,navy);box(g,0,.205,1.305,8.6,.03,.02,warm);box(g,0,.225,-.55,8.4,.012,3.5,rubber);
   const wheelRim=new T.TorusGeometry(.155,.02,8,22);
   for(const x of [-2.8,0,2.8]){
     // Driver faces away from the Commons, so the crowd sees the screens over a shoulder.
     box(g,x,.3,-.2,.62,.07,1.9,steel);
     box(g,x,.52,.62,.5,.1,.5,dark);const back=box(g,x,.98,.9,.5,.82,.09,dark);back.rotation.x=.22;
     box(g,x,.98,.862,.2,.74,.03,red).rotation.x=.22;box(g,x,1.44,.99,.28,.2,.08,dark).rotation.x=.22;
     for(const s of [-1,1]){box(g,x+s*.27,.62,.62,.05,.2,.5,red);box(g,x+s*.27,1.0,.86,.05,.5,.14,red).rotation.x=.22}
     box(g,x,.74,-.36,.5,.05,.3,steel);box(g,x,.52,-.42,.07,.42,.07,steel);
     const rim=mesh(g,wheelRim,dark,x,.98,-.2);rim.rotation.x=-.3;cyl(g,x,.95,-.27,.05,.05,.12,dark,10).rotation.x=pi/2-.3;
     box(g,x,.37,-.86,.42,.05,.16,steel);for(const dx of [-.12,.02,.15])box(g,x+dx,.46,-.82,.07,.16,.02,chrome).rotation.x=.5;
     for(const [k,dx,z,r] of [[1,0,-1.42,0],[0,-.98,-1.16,.52],[2,.98,-1.16,-.52]]){
       const backing=box(g,x+dx,1.5,z-.025,1.14,.66,.035,dark);backing.rotation.y=r;
       const pane=panel(g,screens[k],x+dx,1.5,z,1.1,.62,r)
     }
     box(g,x,.72,-1.5,.08,1.0,.08,steel);box(g,x,.26,-1.5,.9,.06,.4,steel)
   }
   for(const x of [-4.1,4.1])for(const z of [-2.2,1.1]){cyl(g,x,1.72,z,.06,.06,3.0,steel,12);block(g,x,z,.3,.3)}
   box(g,0,3.28,-.55,8.6,.12,3.7,navy);box(g,0,3.2,-.55,8.3,.03,3.4,dark);for(const x of [-2.8,0,2.8])box(g,x,3.17,-.3,1.6,.02,.1,warm);
   box(g,0,3.52,1.24,8.6,.5,.1,navy);box(g,0,3.25,1.3,8.6,.05,.03,maroon);label(g,'RACING SIMULATORS',0,3.52,1.3,5.2,.32);
   for(let x=-3.6;x<=3.61;x+=1.2)for(const z of [-1.7,-.55,.6])block(g,x,z,1.1,1.0);
   if(decals)shadow(g,0,-.55,10,5,.5,.016)
 }
 // Each station also has a place to stand and look at it, a little to one side.
 const names=['Food truck','Electronics wall','Tool wall','Racing simulators'],spots=[];
 for(let i=0;i<4;i++){
   const a=(i+.5)*pi/2,x=Math.sin(a)*R,z=Math.cos(a)*R,b=a+(i%2?-.32:.32),vx=Math.sin(b)*17.6,vz=Math.cos(b)*17.6;
   // The tool wall is looked at from arm's length and a half: its wrenches are life size.
   const view=i===2?[x-Math.sin(a)*1.05,z-Math.cos(a)*1.05,Math.atan2(Math.sin(a),-Math.cos(a)),-.03]:[vx,vz,Math.atan2(x-vx,vz-z),.02];
   spots.push({x,z,title:names[i],view})
 }
 return {spots}
}
