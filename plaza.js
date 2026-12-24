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
   const wall=lit(1024,440,(c,w,h)=>{
     c.fillStyle='#070c14';c.fillRect(0,0,w,h);
     c.fillStyle='#0b1f3b';c.fillRect(0,0,w,52);c.fillStyle='#800000';c.fillRect(0,52,w,4);
     c.fillStyle='#f1f2f4';c.font='bold 30px Arial, sans-serif';c.fillText('DIGITAL VEHICLE INSPECTION',22,36);
     c.fillStyle='#9fb1c2';c.font='600 18px Arial, sans-serif';c.textAlign='right';c.fillText('CHAMPION UNIVERSITY',w-22,34);c.textAlign='left';
     // Vehicle seen from above with the points that were checked.
     c.strokeStyle='#5f7f9e';c.lineWidth=3;rr(c,52,96,170,300,46);c.stroke();
     rr(c,76,160,122,150,18);c.stroke();
     for(const [x,y] of [[40,140],[214,140],[40,330],[214,330]]){c.fillStyle='#1d2c3d';rr(c,x,y,20,46,6);c.fill()}
     for(const [x,y,k] of [[60,150,2],[214,150,1],[137,120,0],[137,236,0],[60,340,1],[214,340,0],[137,376,0]]){c.fillStyle=['#39c46a','#f0bd2e','#e23b3b'][k];c.beginPath();c.arc(x,y,9,0,7);c.fill();c.strokeStyle='#070c14';c.lineWidth=2;c.stroke()}
     // Measured findings, one row for each point.
     const rows=[['Front brake pads','3 mm',2],['Rear brake pads','7 mm',0],['Front tires','5/32 in',1],['Rear tires','8/32 in',0],['Battery','12.1 V',1],['Coolant','-34 F',0],['Wiper blades','torn',2],['Cabin filter','clean',0]];
     rows.forEach(([name,value,k],i)=>{
       const y=82+i*43;c.fillStyle=i%2?'#0d1622':'#101c2b';c.fillRect(262,y,400,37);
       c.fillStyle=['#39c46a','#f0bd2e','#e23b3b'][k];c.beginPath();c.arc(284,y+19,9,0,7);c.fill();
       c.fillStyle='#e8eef4';c.font='600 20px Arial, sans-serif';c.fillText(name,306,y+26);
       c.fillStyle='#9fb1c2';c.textAlign='right';c.fillText(value,650,y+26);c.textAlign='left'
     });
     // A live trace from the scope.
     c.fillStyle='#04080d';c.fillRect(690,82,312,190);c.strokeStyle='#14283a';c.lineWidth=1;
     for(let i=1;i<8;i++){c.beginPath();c.moveTo(690+i*39,82);c.lineTo(690+i*39,272);c.stroke()}
     for(let i=1;i<5;i++){c.beginPath();c.moveTo(690,82+i*38);c.lineTo(1002,82+i*38);c.stroke()}
     c.strokeStyle='#46f08a';c.lineWidth=2.4;c.beginPath();
     for(let x=0;x<=312;x++){const t=x/312*6*pi,y=177-60*Math.sin(t)*Math.exp(-((x%104)/70))-(x%104<6?52:0);x?c.lineTo(690+x,y):c.moveTo(690+x,y)}
     c.stroke();
     c.strokeStyle='#f0bd2e';c.lineWidth=2;c.beginPath();for(let x=0;x<=312;x++){const y=236-(Math.floor(x/39)%2?26:0);x?c.lineTo(690+x,y):c.moveTo(690+x,y)}c.stroke();
     c.fillStyle='#9fb1c2';c.font='600 16px Arial, sans-serif';c.fillText('IGNITION  CH 1',698,100);c.fillText('CAM  CH 2',698,266);
     for(const [i,[k,v]] of [['RPM','742'],['MAP','31 kPa'],['O2 B1','0.71 V'],['FUEL TRIM','+2.3 %']].entries()){
       c.fillStyle='#101c2b';c.fillRect(690+(i%2)*158,286+Math.floor(i/2)*68,150,60);
       c.fillStyle='#9fb1c2';c.font='600 15px Arial, sans-serif';c.fillText(k,700+(i%2)*158,306+Math.floor(i/2)*68);
       c.fillStyle='#e8eef4';c.font='bold 26px Arial, sans-serif';c.fillText(v,700+(i%2)*158,336+Math.floor(i/2)*68)
     }
   });
   box(g,0,1.95,-1.5,6.1,2.9,.28,navy);box(g,0,1.95,-1.36,5.84,2.62,.04,dark);panel(g,wall,0,1.95,-1.335,5.7,2.45);
   fascia(g,'ELECTRONICS',2.6);
   // Bench with scan tools, laptops, a scope and a meter.
   box(g,0,.44,.25,4.4,.84,.72,dark);box(g,0,.885,.25,4.5,.05,.8,inox);box(g,0,.1,.62,4.4,.06,.04,warm);
   const trace=lit(256,160,(c,w,h)=>{
     c.fillStyle='#04080d';c.fillRect(0,0,w,h);c.strokeStyle='#14283a';for(let i=1;i<8;i++){c.beginPath();c.moveTo(i*32,0);c.lineTo(i*32,h);c.stroke()}
     c.strokeStyle='#46f08a';c.lineWidth=2.5;c.beginPath();for(let x=0;x<=w;x++){const y=h/2-48*Math.sin(x/15)*Math.cos(x/61);x?c.lineTo(x,y):c.moveTo(x,y)}c.stroke();
     c.fillStyle='#f0bd2e';c.fillRect(8,8,60,10)
   });
   const codes=lit(160,256,(c,w,h)=>{
     c.fillStyle='#0b1f3b';c.fillRect(0,0,w,h);c.fillStyle='#f1f2f4';c.font='bold 18px Arial, sans-serif';c.fillText('LIVE DATA',12,26);
     for(let i=0;i<7;i++){c.fillStyle=i%2?'#132c4f':'#0f2543';c.fillRect(8,40+i*29,w-16,25);c.fillStyle=['#39c46a','#39c46a','#f0bd2e','#39c46a','#e23b3b','#39c46a','#39c46a'][i];c.fillRect(14,47+i*29,10,10);c.fillStyle='#dfe8f1';c.fillRect(32,49+i*29,60+((i*37)%50),6)}
   });
   for(const x of [-1.55,1.25]){
     box(g,x,.92,.3,.38,.02,.27,chrome);const lid=box(g,x,1.045,.165,.38,.25,.015,chrome);lid.rotation.x=-.22;
     const view=panel(g,trace,x,1.047,.176,.34,.215);view.rotation.x=-.22
   }
   for(const x of [-.75,-.2,.35]){
     box(g,x,1.07,.2,.19,.32,.035,red);box(g,x,.93,.2,.1,.06,.1,dark);const s=panel(g,codes,x,1.085,.22,.15,.24);s.rotation.x=-.12
   }
   box(g,1.95,1.02,.2,.4,.24,.24,pale);panel(g,trace,1.9,1.03,.322,.26,.16);for(const y of [.96,1.03,1.1])cyl(g,2.1,y,.33,.015,.015,.02,dark,8).rotation.x=pi/2;
   box(g,-2.02,.935,.38,.1,.045,.19,amber);box(g,-2.02,.962,.35,.07,.004,.06,dark);cyl(g,-2.02,.962,.43,.025,.025,.006,dark,10);
   for(const x of [-1.3,0,1.3])stool(g,x,1.0);
   for(const x of [-2,0,2]){block(g,x,-1.5,2.2,.5);block(g,x*.75,.25,1.6,.9)}
   if(decals)shadow(g,0,-.6,8,4.4,.5,.016)
 }

 // ---------- Tool wall ----------
 {
   const g=station(2,'tools');
   const board=printed(1024,420,(c,w,h)=>{
     c.fillStyle='#d9dcdf';c.fillRect(0,0,w,h);
     c.fillStyle='rgba(60,68,78,.5)';for(let y=10;y<h;y+=14)for(let x=10;x<w;x+=14){c.beginPath();c.arc(x,y,1.5,0,7);c.fill()}
     // Combination wrenches, small to large.
     for(let i=0;i<12;i++){
       const x=40+i*44,len=120+i*13,y=40;c.save();c.translate(x,y);
       c.fillStyle='rgba(0,0,0,.22)';c.fillRect(-3+4,6,10,len);
       c.fillStyle='#b8c0c6';c.fillRect(-4,0,9,len);c.fillStyle='#e3e8eb';c.fillRect(-4,0,3,len);
       c.fillStyle='#b8c0c6';c.beginPath();c.arc(.5,0,11+i*.5,0,7);c.fill();c.fillStyle='#d9dcdf';c.beginPath();c.arc(.5,-2,5.5+i*.3,0,7);c.fill();c.fillRect(-4,-16,9,12);
       c.fillStyle='#b8c0c6';c.beginPath();c.arc(.5,len,10+i*.5,0,7);c.fill();c.fillStyle='#d9dcdf';c.beginPath();c.arc(.5,len,5+i*.3,0,7);c.fill();
       c.restore()
     }
     // Screwdrivers with red handles.
     for(let i=0;i<8;i++){const x=600+i*30;c.fillStyle='rgba(0,0,0,.2)';c.fillRect(x+3,48,6,150);c.fillStyle='#c9d0d5';c.fillRect(x-1,110,5,96);c.fillStyle=i%3?'#c8141f':'#0b1f3b';rr(c,x-7,40,17,74,7);c.fill();c.fillStyle='rgba(255,255,255,.25)';c.fillRect(x-4,46,4,60)}
     // Hammers and a mallet.
     for(const [x,head,grip] of [[880,'#4b545c','#9a6a3f'],[930,'#4b545c','#c8141f'],[984,'#14181b','#9a6a3f']]){c.fillStyle='rgba(0,0,0,.2)';c.fillRect(x+3,66,9,150);c.fillStyle=grip;c.fillRect(x-4,60,9,150);c.fillStyle=head;rr(c,x-24,36,49,28,6);c.fill()}
     // Pliers, a ratchet set and a torque wrench along the bottom.
     for(let i=0;i<6;i++){const x=60+i*58,y=250;c.strokeStyle=i%2?'#c8141f':'#0b1f3b';c.lineWidth=9;c.lineCap='round';c.beginPath();c.moveTo(x-12,y+120);c.quadraticCurveTo(x-2,y+70,x+4,y+48);c.moveTo(x+12,y+120);c.quadraticCurveTo(x+2,y+70,x-4,y+48);c.stroke();c.strokeStyle='#b8c0c6';c.lineWidth=8;c.beginPath();c.moveTo(x+4,y+48);c.lineTo(x-5,y+6);c.moveTo(x-4,y+48);c.lineTo(x+5,y+6);c.stroke();c.fillStyle='#4b545c';c.beginPath();c.arc(x,y+50,5,0,7);c.fill()}
     for(let i=0;i<3;i++){const x=440+i*54,y=252;c.fillStyle='rgba(0,0,0,.2)';c.fillRect(x+4,y+8,12,124);c.fillStyle='#b8c0c6';c.fillRect(x-5,y+24,11,96);c.beginPath();c.arc(x,y+16,17+i*3,0,7);c.fill();c.fillStyle='#4b545c';c.beginPath();c.arc(x,y+16,7+i,0,7);c.fill();c.fillStyle='#14181b';rr(c,x-8,y+104,17,38,6);c.fill()}
     c.fillStyle='#0b1f3b';c.fillRect(612,270,330,14);for(let i=0;i<13;i++){c.fillStyle='#b8c0c6';rr(c,620+i*25,246+ (12-i)*.8,10+i*.8,30,3);c.fill();c.fillStyle='#e3e8eb';c.fillRect(621+i*25,248,3,24)}
     c.fillStyle='rgba(0,0,0,.2)';c.fillRect(604,346,392,12);c.fillStyle='#b8c0c6';c.fillRect(600,338,330,10);c.fillStyle='#14181b';rr(c,900,330,96,26,8);c.fill();c.fillStyle='#b8c0c6';c.beginPath();c.arc(604,343,15,0,7);c.fill();c.fillStyle='#c8141f';c.fillRect(880,333,16,20)
   });
   box(g,0,1.95,-1.5,6.1,2.9,.28,navy);box(g,0,1.95,-1.36,5.84,2.62,.04,steel);panel(g,board,0,1.95,-1.335,5.7,2.45);
   fascia(g,'TOOLS',1.3);
   // Roller cabinets with a top chest, a bench with a vise, a jack and a stack of tires.
   const cabinet=(x,z,w)=>{
     box(g,x,.6,z,w,.94,.56,red);box(g,x,1.085,z,w+.04,.035,.6,rubber);
     for(let k=0;k<6;k++){box(g,x,.2+k*.15,z+.282,w-.06,.012,.01,dark);box(g,x,.27+k*.15,z+.292,w-.3,.022,.03,chrome)}
     for(const dx of [-w/2+.12,w/2-.12])for(const dz of [-.2,.2]){cyl(g,x+dx,.06,z+dz,.06,.06,.05,rubber,12).rotation.z=pi/2;box(g,x+dx,.115,z+dz,.07,.03,.07,chrome)}
     box(g,x,1.36,z-.03,w-.18,.5,.46,red);for(let k=0;k<3;k++)box(g,x,1.22+k*.15,z+.212,w-.42,.02,.03,chrome);
     block(g,x,z,w+.1,.7)
   };
   cabinet(-2.05,-.55,1.35);cabinet(2.1,-.55,1.05);
   box(g,0,.46,-.5,2.2,.86,.66,dark);box(g,0,.92,-.5,2.3,.07,.74,oak);block(g,0,-.5,2.3,.8);
   box(g,-.7,1.02,-.4,.2,.13,.3,maroon);box(g,-.7,1.12,-.27,.2,.16,.05,maroon);box(g,-.7,1.12,-.47,.2,.16,.05,maroon);cyl(g,-.7,1.06,-.2,.012,.012,.3,chrome,8);
   box(g,.5,.985,-.45,.44,.06,.2,red);cyl(g,.36,.98,-.3,.035,.035,.3,chrome,10).rotation.z=pi/2;box(g,.95,.97,-.62,.06,.03,.42,chrome);
   for(let k=0;k<3;k++){cyl(g,2.75,.14+k*.27,.75,.34,.34,.26,rubber,22);cyl(g,2.75,.14+k*.27,.75,.19,.19,.265,chrome,16)}
   block(g,2.75,.75,.7,.7);
   box(g,-2.7,.12,.8,.34,.14,.74,red);box(g,-2.7,.24,.62,.2,.1,.3,red);cyl(g,-2.7,.2,1.14,.05,.05,.3,rubber,10).rotation.z=pi/2;
   const handle=box(g,-2.7,.52,1.05,.035,.035,.9,chrome);handle.rotation.x=-.9;block(g,-2.7,.85,.5,.9);
   for(const x of [-2,0,2])block(g,x,-1.5,2.2,.5);
   if(decals)shadow(g,0,-.6,8,4.4,.5,.016)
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
     // Dash read-outs.
     c.fillStyle='rgba(7,12,20,.82)';rr(c,vx-190,h-66,380,56,10);c.fill();
     c.fillStyle='#f1f2f4';c.font='bold 30px Arial, sans-serif';c.fillText('142 MPH',vx-104,h-28);c.fillText('1:42.318',vx+96,h-28);
     c.fillStyle='#f0bd2e';c.font='bold 34px Arial, sans-serif';c.fillText('4',vx,h-26);
     for(let i=0;i<14;i++){c.fillStyle=i<9?'#39c46a':i<12?'#f0bd2e':'#e23b3b';c.fillRect(vx-182+i*26,h-62,20,7)}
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
   spots.push({x,z,title:names[i],view:[vx,vz,Math.atan2(x-vx,vz-z),.02]})
 }
 return {spots}
}
