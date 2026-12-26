// Champion drag strip: a true eighth mile, west of the circuit, run from south to north.
// Every measure below is published. Sources are listed in log/grounds.md, 2026-12-25.
//   Race distance 660 ft (201.168 m), measured from the guard beam, which is the start line.
//   18.5 m between the walls. Two 100 mm lines with a 100 mm gap mark the centre.
//   Walls of 4 m blocks, 200 mm thick, 20 mm joints: 760 mm tall to the finish, 990 mm beside the braking area.
//   Water box 15 to 20 m behind the start line. Braking area longer than the race distance. Then a 50 m sand
//   trap, 2 m wider than the track on each side. The public stands at least 10 m from the wall.
//   Christmas Tree 40 ft in front of the guard beam: pre-stage centre 95 in, first amber 84 in above the track,
//   bulbs 7 in apart, a black 5 x 5 in body, 18 in wide at the top. Blue ring, three ambers, green, red.
export const STRIP={x:-140,start:372,race:201.168,brake:232,trap:50,wide:18.5};
export function buildStrip(api,plant={}){
 const {T,scene,box,cyl,mat,mesh,label,block,texture,shadow,plate,prop}=api,pi=Math.PI;
 const {x:CX,start:S0,race:RACE,brake:BRAKE,trap:TRAP,wide:WIDE}=STRIP,HALF=WIDE/2,Z=d=>S0-d,FT=.3048;
 const root=new T.Group();root.name='Drag strip';root.userData.dynamic=true;scene.add(root);
 const decals=!!shadow(new T.Group(),0,0,1,1);
 let seed=66013;const rnd=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
 const noise=(c,w,h,k)=>{const raw=c.getImageData(0,0,w,h),p=raw.data;for(let i=0;i<p.length;i+=4){const a=(rnd()-.5)*k;p[i]+=a;p[i+1]+=a;p[i+2]+=a}c.putImageData(raw,0,0)};
 const steel=mat(0x14181d,.5,.55),alloy=mat(0xaeb5ba,.36,.8),navy=mat(0x0c1a33,.55,.2),red=mat(0x800000,.42,.25),white=mat(0xe9e8e2,.6,.02),black=mat(0x0b0c0e,.6,.2);
 const warm=new T.MeshBasicMaterial({color:0xffe3b8});
 // ---------- Surfaces ----------
 const repeat=(map,m)=>{map.wrapS=map.wrapT=T.RepeatWrapping;return m};
 function patchy(c,w,h,base,dark,light){
   c.fillStyle=base;c.fillRect(0,0,w,h);
   for(let i=0;i<70;i++){
     const x=rnd()*w,y=rnd()*h,r=24+rnd()*110,k=rnd()<.5?dark:light;
     for(const ox of [-w,0,w])for(const oy of [-h,0,h]){
       if(x+ox+r<0||x+ox-r>w||y+oy+r<0||y+oy-r>h)continue;
       const g=c.createRadialGradient(x+ox,y+oy,0,x+ox,y+oy,r);g.addColorStop(0,k);g.addColorStop(1,k.replace(/[\d.]+\)$/,'0)'));c.fillStyle=g;c.fillRect(x+ox-r,y+oy-r,2*r,2*r)
     }
   }
 }
 // Poured concrete, one lane wide and nine metres long, with a sawn joint across it.
 const pour=texture(1024,1024,(c,w,h)=>{
   patchy(c,w,h,'#a6a39b','rgba(70,68,64,.10)','rgba(232,228,216,.10)');
   for(let i=0;i<5200;i++){const y=rnd()*h;c.fillStyle=rnd()<.5?'rgba(60,58,54,.10)':'rgba(240,236,226,.10)';c.fillRect(rnd()*w,y,26+rnd()*120,1)}
   for(let i=0;i<7;i++){const x=rnd()*w,y=rnd()*h,r=5+rnd()*26,g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,'rgba(28,26,24,.13)');g.addColorStop(1,'rgba(28,26,24,0)');c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r)}
   c.fillStyle='rgba(52,50,46,.75)';c.fillRect(0,0,w,3);c.fillStyle='rgba(255,252,240,.22)';c.fillRect(0,3,w,2);
   noise(c,w,h,20)
 });
 const concrete=repeat(pour,new T.MeshStandardMaterial({map:pour,roughness:.78,metalness:.02}));concrete.name='Strip concrete';
 const tar=texture(1024,1024,(c,w,h)=>{
   patchy(c,w,h,'#45474a','rgba(16,17,19,.16)','rgba(150,150,148,.07)');
   for(let i=0;i<30000;i++){c.fillStyle=rnd()<.62?'rgba(22,23,26,.5)':'rgba(176,174,168,.34)';const s=.7+rnd()*1.7;c.fillRect(rnd()*w,rnd()*h,s,s)}
   for(let i=0;i<9;i++){let x=rnd()*w,y=rnd()*h;c.strokeStyle='rgba(18,18,20,.55)';c.lineWidth=1.2+rnd()*1.6;c.beginPath();c.moveTo(x,y);for(let j=0;j<14;j++)c.lineTo(x+=(rnd()-.5)*34,y+=8+rnd()*26);c.stroke()}
   noise(c,w,h,16)
 });
 const asphalt=repeat(tar,new T.MeshStandardMaterial({map:tar,roughness:.93,metalness:.01}));asphalt.name='Strip asphalt';api.tarmac?.(asphalt);
 // A flat strip along the track. Texture runs across it once per `across` metres and along it once per `along`.
 function lay(x0,x1,d0,d1,y,material,across,along,steps=1,shade){
   const pos=[],uv=[],col=[],idx=[],w=x1-x0,L=d1-d0;
   for(let i=0;i<=steps;i++){
     const d=d0+L*i/steps;
     pos.push(CX+x0,y,Z(d),CX+x1,y,Z(d));uv.push(0,d/along,w/across,d/along);
     if(shade){const a=shade(d);col.push(1,1,1,a,1,1,1,a)}
     if(i){const k=2*i-2;idx.push(k,k+1,k+2,k+1,k+3,k+2)}
   }
   const g=new T.BufferGeometry();
   g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
   if(shade)g.setAttribute('color',new T.Float32BufferAttribute(col,4));
   g.setIndex(idx);g.computeVertexNormals();const o=new T.Mesh(g,material);o.receiveShadow=true;root.add(o);return o
 }
 const BOX0=-20,PAD=-24;
 lay(-HALF,HALF,PAD,RACE,.03,concrete,9.25,9);
 lay(-HALF,HALF,RACE,RACE+BRAKE,.03,asphalt,8,8);
 lay(-HALF-1,HALF+13,-44,PAD,.028,asphalt,8,8);
 // Rubber: two dark tracks in each lane, laid down hardest at the launch and thinning toward the finish.
 const laid=texture(1024,1024,(c,w,h)=>{
   const px=w/WIDE,mid=[HALF/2,HALF*1.5];
   c.clearRect(0,0,w,h);
   for(const m of mid){
     const wash=c.createLinearGradient((m-2.7)*px,0,(m+2.7)*px,0);wash.addColorStop(0,'rgba(26,25,26,0)');wash.addColorStop(.25,'rgba(26,25,26,.34)');wash.addColorStop(.75,'rgba(26,25,26,.34)');wash.addColorStop(1,'rgba(26,25,26,0)');
     c.fillStyle=wash;c.fillRect((m-2.7)*px,0,5.4*px,h);
     for(const s of [-1,1]){
       const x=(m+s*.84)*px,g=c.createLinearGradient(x-.62*px,0,x+.62*px,0);
       g.addColorStop(0,'rgba(15,14,16,0)');g.addColorStop(.24,'rgba(15,14,16,.72)');g.addColorStop(.76,'rgba(15,14,16,.72)');g.addColorStop(1,'rgba(15,14,16,0)');c.fillStyle=g;c.fillRect(x-.62*px,0,1.24*px,h);
       // Each pass leaves its own streak, a little to one side of the last.
       for(let i=0;i<95;i++){const u=x+(rnd()+rnd()-1)*.6*px,y=rnd()*h,l=120+rnd()*700,t=.8+rnd()*3.4;c.fillStyle='rgba('+(rnd()<.8?'8,8,10':'96,94,92')+','+(.10+rnd()*.2).toFixed(2)+')';c.fillRect(u,y,t,l);if(y+l>h)c.fillRect(u,0,t,y+l-h)}
     }
   }
   for(let i=0;i<1100;i++){c.fillStyle='rgba(12,12,13,'+(.10+rnd()*.3).toFixed(2)+')';c.fillRect(rnd()*w,rnd()*h,.6+rnd()*1.1,.5+rnd()*.7)}
 });
 const rubber=repeat(laid,new T.MeshStandardMaterial({map:laid,vertexColors:true,transparent:true,depthWrite:false,roughness:.5,metalness:.02,polygonOffset:true,polygonOffsetFactor:-1}));rubber.name='Laid rubber';
 lay(-HALF,HALF,-19,RACE+BRAKE*.55,.034,rubber,WIDE,34,60,d=>d<-12?Math.max(0,(d+19)/7)*.95:d<18?.97:d<RACE?.97-.5*(d-18)/(RACE-18):.47*Math.max(0,1-(d-RACE)/(BRAKE*.55))).renderOrder=1;
 // Water box: a shallow wet patch in each lane.
 const wet=texture(256,256,(c,w,h)=>{
   for(let i=0;i<46;i++){const a=rnd()*6.283,r=Math.sqrt(rnd())*w*.27,x=w/2+Math.cos(a)*r*1.15,y=h/2+Math.sin(a)*r,q=18+rnd()*36,g=c.createRadialGradient(x,y,0,x,y,q);g.addColorStop(0,'rgba(20,24,28,.34)');g.addColorStop(.7,'rgba(20,24,28,.24)');g.addColorStop(1,'rgba(20,24,28,0)');c.fillStyle=g;c.fillRect(x-q,y-q,2*q,2*q)}
 });
 const water=new T.MeshStandardMaterial({map:wet,transparent:true,depthWrite:false,roughness:.06,metalness:.1,envMapIntensity:1.4});water.name='Water box';
 for(const s of [-1,1]){const o=mesh(root,new T.PlaneGeometry(4.4,5),water,CX+s*HALF/2,.036,Z(BOX0+2.5));o.rotation.x=-pi/2;o.renderOrder=2}
 // Centre line and start line.
 const paint=new T.MeshStandardMaterial({color:0xe8e6dc,roughness:.8});paint.name='Strip paint';
 for(const s of [-1,1])lay(s*.1-.05,s*.1+.05,2.2,RACE+BRAKE,.038,paint,1,1);
 // The finish line, with the red that marks the end of the race on both walls for 20 m.
 lay(-HALF,HALF,RACE-.15,RACE+.15,.039,paint,1,1);
 // ---------- Walls ----------
 const cast=texture(512,128,(c,w,h)=>{
   c.fillStyle='#c9c6bd';c.fillRect(0,0,w,h);
   for(let i=0;i<240;i++){c.fillStyle=rnd()<.5?'rgba(80,78,72,.07)':'rgba(255,253,244,.10)';c.fillRect(rnd()*w,rnd()*h,2+rnd()*60,1+rnd()*2)}
   for(let i=0;i<40;i++){const x=rnd()*w,l=8+rnd()*50;const g=c.createLinearGradient(0,0,0,l);g.addColorStop(0,'rgba(66,62,54,.26)');g.addColorStop(1,'rgba(66,62,54,0)');c.fillStyle=g;c.fillRect(x,0,1.5+rnd()*5,l)}
   const f=c.createLinearGradient(0,h*.7,0,h);f.addColorStop(0,'rgba(38,36,34,0)');f.addColorStop(1,'rgba(38,36,34,.42)');c.fillStyle=f;c.fillRect(0,h*.7,w,h*.3);
   for(let i=0;i<9;i++){c.fillStyle='rgba(20,20,22,.3)';c.fillRect(rnd()*w,h*(.35+.5*rnd()),20+rnd()*90,1+rnd()*2.4)}
   noise(c,w,h,14)
 });
 const barrier=new T.MeshStandardMaterial({map:cast,roughness:.9,metalness:.01});barrier.name='Strip wall';
 const RUN0=-10,low=new T.BoxGeometry(.2,.76,3.98),high=new T.BoxGeometry(.2,.99,3.98);
 for(const s of [-1,1]){
   const wx=CX+s*(HALF+.1);
   for(let d=RUN0;d<RACE+BRAKE-1;d+=4){
     // The return road leaves the braking area through an opening in the east wall.
     if(s>0&&d>RACE+BRAKE-18&&d<RACE+BRAKE-5)continue;
     const tall=d+2>RACE;mesh(root,tall?high:low,barrier,wx,(tall?.99:.76)/2+.02,Z(d+2))
   }
   for(let d=RUN0;d<RACE+BRAKE;d+=40)block(root,wx,Z(Math.min(d+20,RACE+BRAKE-20)),.3,40);
   for(let k=0;k<5;k++)box(root,wx,1.02,Z(RACE+2+k*4),.215,.06,3.98,red);
   // Distance boards on the track side of the wall, where the timers stand.
   for(const [ft,text] of [[60,'60 FT'],[330,'330 FT'],[660,'660 FT']]){
     box(root,wx-s*.108,.42,Z(ft*FT)+1.1,.012,.44,1.7,navy);
     label(root,text,wx-s*.118,.42,Z(ft*FT)+1.1,1.36,.3,-s*pi/2)
   }
   // Photocells in low housings at the pre-stage, stage and guard beams, and at each timing point.
   for(const d of [-.518,-.34,0,60*FT,330*FT,RACE-66*FT,RACE])box(root,wx-s*.17,.085,Z(d),.13,.11,.075,black)
 }
 for(const d of [-.518,-.34,0])box(root,CX,.075,Z(d),.16,.09,.06,black);
 // ---------- Sand trap ----------
 const sandMap=texture(512,512,(c,w,h)=>{patchy(c,w,h,'#cdb68b','rgba(120,92,52,.12)','rgba(255,240,206,.16)');for(let i=0;i<120;i++){const y=i*h/120;c.strokeStyle=i%2?'rgba(110,84,46,.17)':'rgba(255,244,214,.2)';c.lineWidth=1.6;c.beginPath();c.moveTo(0,y);for(let x=0;x<=w;x+=16)c.lineTo(x,y+Math.sin(x*6.283/w*3+i)*1.6);c.stroke()}noise(c,w,h,26)});
 const sand=repeat(sandMap,new T.MeshStandardMaterial({map:sandMap,roughness:1,metalness:0}));sand.name='Sand trap';
 lay(-HALF-2,HALF+2,RACE+BRAKE,RACE+BRAKE+TRAP,.05,sand,4,4);
 for(const s of [-1,1])for(let k=0;k<13;k++){const d=RACE+BRAKE+2+k*4;if(d>RACE+BRAKE+TRAP)break;mesh(root,high,barrier,CX+s*(HALF+2.1),.515,Z(d))}
 // ---------- Return road, staging lanes and the public side ----------
 const RX=HALF+4.6;
 lay(RX-2.6,RX+2.6,-44,RACE+BRAKE-6,.026,asphalt,5.2,8);
 lay(HALF,RX-2.6,RACE+BRAKE-17.6,RACE+BRAKE-6,.026,asphalt,8,8);
 for(const s of [-1,1])lay(RX+s*2.45-.05,RX+s*2.45+.05,-24,RACE+BRAKE-18,.036,paint,1,1);
 for(let k=0;k<4;k++)lay(-HALF+2.3+k*4.6-.05,-HALF+2.3+k*4.6+.05,-43,-27,.036,paint,1,1);
 // The Christmas Tree. One side for each lane, facing the drivers.
 const TD=40*FT,treeAt=new T.Group();treeAt.name='Christmas Tree';treeAt.position.set(CX,.03,Z(TD));root.add(treeAt);
 const lamp=(on,off)=>({on:new T.Color(on),off:new T.Color(off),m:new T.MeshBasicMaterial({color:off,toneMapped:false})});
 const lights={pre:lamp(0x6fb4ff,0x14263d),stage:lamp(0x6fb4ff,0x14263d),a1:lamp(0xffb21f,0x4a3208),a2:lamp(0xffb21f,0x4a3208),a3:lamp(0xffb21f,0x4a3208),go:lamp(0x27f06a,0x0c3a1d),foul:lamp(0xff2b26,0x47100e)};
 box(treeAt,0,.03,0,.46,.06,.91,black);box(treeAt,0,1.2,0,.127,2.34,.127,black);
 for(const y of [1.36,2.2])box(treeAt,0,y,0,.33,.05,.06,black);
 const lens=new T.CylinderGeometry(.062,.062,.03,28);lens.rotateX(pi/2);
 const rim=new T.TorusGeometry(.069,.009,8,28),hood=new T.CylinderGeometry(.076,.076,.11,24,1,true,-pi/2,pi);hood.rotateX(pi/2);
 const dark=new T.MeshStandardMaterial({color:0x0b0c0e,roughness:.55,metalness:.25,side:T.DoubleSide}),small=new T.SphereGeometry(.0125,10,8);
 for(const s of [-1,1]){
   const x=s*.165;
   box(treeAt,x,1.775,0,.127,.93,.1,black);
   cyl(treeAt,x,2.41,0,.105,.105,.1,black,32).rotation.x=pi/2;
   for(let i=0;i<16;i++){const a=(i+.5)*pi/8;mesh(treeAt,small,Math.sin(a)>0?lights.pre.m:lights.stage.m,x+.08*Math.cos(a),2.41+.08*Math.sin(a),.054)}
   [lights.a1,lights.a2,lights.a3,lights.go,lights.foul].forEach((l,i)=>{const y=2.13-i*.1778;mesh(treeAt,lens,l.m,x,y,.06);mesh(treeAt,rim,dark,x,y,.062);mesh(treeAt,hood,dark,x,y,.105)})
 }
 block(root,CX,Z(TD),.7,.5);
 // The full tree: pre-stage, stage, three ambers half a second apart, then green half a second later.
 let shown='';
 const lit=t=>t<1.2?'':t<2.6?'pre':t<4.4?'pre,stage':t<4.9?'pre,stage,a1':t<5.4?'pre,stage,a2':t<5.9?'pre,stage,a3':t<8.4?'go':'';
 api.animate?.push((seconds,dt,eye)=>{
   if(Math.hypot(eye.x-CX,eye.z-Z(TD))>95)return false;
   const now=lit(seconds%12);if(now===shown)return false;shown=now;
   const on=now.split(',');for(const k in lights)lights[k].m.color.copy(on.includes(k)?lights[k].on:lights[k].off);return true
 });
 if(!api.animate)for(const k of ['pre','stage'])lights[k].m.color.copy(lights[k].on);
 // ---------- Painted shadows, from the same sun as the sky ----------
 const sun=api.sun||[-40,46,-24],SX=-sun[0]/sun[1],SZ=-sun[2]/sun[1];
 const dusk=new T.MeshBasicMaterial({color:0x05070b,transparent:true,opacity:.34,depthWrite:false});
 function shade(x0,z0,x1,z1,top,base=0,y=.044){
   if(!decals)return;
   const a=[base*SX,base*SZ],b=[top*SX,top*SZ],s=new T.Shape();
   [[x0+a[0],z0+a[1]],[x1+a[0],z0+a[1]],[x1+b[0],z0+b[1]],[x1+b[0],z1+b[1]],[x0+b[0],z1+b[1]],[x0+a[0],z1+a[1]]].forEach(([x,z],i)=>i?s.lineTo(x,-z):s.moveTo(x,-z));s.closePath();
   const o=new T.Mesh(new T.ShapeGeometry(s),dusk);o.rotation.x=-pi/2;o.position.y=y;o.renderOrder=2;root.add(o)
 }
 for(const s of [-1,1]){const x=CX+s*(HALF+.1);shade(x-.1,Z(RACE),x+.1,Z(RUN0),.76);shade(x-.1,Z(RACE+BRAKE),x+.1,Z(RACE),.99)}
 // ---------- Finish line bridge: a truss 6.6 m clear of the track ----------
 function truss(z,clear,depth,wide){
   const y0=clear,y1=clear+depth,x0=CX-wide/2,x1=CX+wide/2;
   for(const dz of [-.55,.55])for(const y of [y0,y1])box(root,CX,y,z+dz,wide,.11,.11,steel);
   const n=Math.round(wide/1.5);
   for(let i=0;i<=n;i++){
     const x=x0+wide*i/n;for(const dz of [-.55,.55])box(root,x,(y0+y1)/2,z+dz,.07,depth,.07,steel);
     box(root,x,y1,z,.06,.06,1.1,steel);
     if(i<n)for(const dz of [-.55,.55])box(root,x+wide/n/2,(y0+y1)/2,z+dz,.05,Math.hypot(depth,wide/n),.05,steel).rotation.z=(i%2?1:-1)*Math.atan2(wide/n,depth)
   }
   for(const x of [x0,x1]){
     for(const dx of [-.4,.4])for(const dz of [-.55,.55])box(root,x+dx,y1/2,z+dz,.12,y1,.12,steel);
     for(let k=0;k<Math.floor(y1/1.1);k++)for(const dz of [-.55,.55])box(root,x,.6+k*1.1,z+dz,.05,1.3,.05,steel).rotation.z=(k%2?1:-1)*.72;
     box(root,x,.14,z,1.5,.28,1.7,barrier);block(root,x,z,1.5,1.7);shade(x-.45,z-.6,x+.45,z+.6,y1)
   }
   shade(x0,z-.6,x1,z+.6,y1,y0)
 }
 const FZ=Z(RACE)-.9,SPAN=WIDE+4.6;
 truss(FZ,6.6,1.5,SPAN);
 for(const s of [-1,1]){
   box(root,CX,7.36,FZ+s*.66,13.6,1.9,.08,navy);box(root,CX,6.36,FZ+s*.66,13.6,.09,.1,red);
   label(root,'CHAMPION UNIVERSITY',CX+.9,7.36,FZ+s*.712,10.6,.92,s>0?0:pi);
   plate(root,CX-s*5.75,7.36,FZ+s*.716,1.66,s>0?0:pi)
 }
 // ---------- Lights, stands, fence and tower on the public side ----------
 function mast(x,z,h,side){
   cyl(root,x,h/2,z,.09,.16,h,steel,12);cyl(root,x,.25,z,.3,.34,.5,barrier,16);
   box(root,x,h-.1,z,.1,.1,2.6,steel);
   for(const k of [-1,0,1]){const o=box(root,x+side*.26,h-.05,z+k*.95,.5,.09,.62,steel);o.rotation.z=-side*.34;const g=box(root,x+side*.28,h-.11,z+k*.95,.42,.02,.54,warm);g.rotation.z=-side*.34}
   block(root,x,z,.6,.6);shade(x-.1,z-.1,x+.1,z+.1,h,0,.03);shade(x-.2,z-1.2,x+.2,z+1.2,h,h-.2,.03)
 }
 for(let k=0;k<7;k++){mast(CX-HALF-10.4,Z(-14+k*36),13,1);mast(CX+HALF+11.3,Z(-14+k*36),13,-1)}
 const wire=texture(128,128,(c,w,h)=>{c.clearRect(0,0,w,h);c.strokeStyle='rgba(168,176,182,.95)';c.lineWidth=2.6;for(let i=-4;i<=8;i++){c.beginPath();c.moveTo(i*32,0);c.lineTo(i*32+128,128);c.moveTo(i*32+128,0);c.lineTo(i*32,128);c.stroke()}});
 wire.wrapS=wire.wrapT=T.RepeatWrapping;
 const link=new T.MeshStandardMaterial({map:wire,transparent:true,alphaTest:.12,side:T.DoubleSide,roughness:.5,metalness:.6});link.name='Chain link';
 const FX=CX+HALF+.2+10.2;
 {
   // Chain link 1.2 m high between posts 3 m apart: 50 mm wire diamonds.
   const a=Z(-4),b=Z(RACE+24),L=a-b,g=new T.PlaneGeometry(L,1.2),u=g.getAttribute('uv');for(let i=0;i<u.count;i++)u.setXY(i,u.getX(i)*L/.24,u.getY(i)*5);
   mesh(root,g,link,FX,.66,(a+b)/2,pi/2);
   for(const y of [.07,1.27])box(root,FX,y,(a+b)/2,.04,.04,L,alloy);
   for(let z=b;z<=a+.1;z+=3)cyl(root,FX,.66,z,.03,.03,1.32,alloy,8);
   block(root,FX,(a+b)/2,.2,L)
 }
 // Aluminium stands: ten rows, each a foot plank and a seat plank on angle frames, with a rail at the back.
 function stand(z0,len){
   const x0=FX+1.8,rows=10,rise=.21,run=.62;
   for(let i=0;i<rows;i++){
     const x=x0+i*run,y=.28+i*rise;
     box(root,x,y,z0,.28,.04,len,alloy);box(root,x+.36,y+.42,z0,.25,.042,len,alloy);
     box(root,x+.2,y+.1,z0,.02,.12,len,alloy)
   }
   const n=Math.round(len/1.83),top=.28+(rows-1)*rise,deep=(rows-1)*run;
   for(let k=0;k<=n;k++){
     const z=z0-len/2+len*k/n;
     box(root,x0+deep/2+.1,top/2+.2,z,Math.hypot(deep,top),.06,.06,alloy).rotation.z=Math.atan2(top,deep);
     box(root,x0+deep/2+.2,.05,z,deep+.6,.06,.06,alloy);
     for(const f of [.35,.68,1])box(root,x0+deep*f+.3,(.28+top*f)/2,z,.05,.28+top*f,.05,alloy);
     box(root,x0+deep+.62,top+.75,z,.05,1.5,.05,alloy)
   }
   for(const y of [.55,.95,1.45])box(root,x0+deep+.62,top+y,z0,.045,.045,len,alloy);
   for(const s of [-1,1])for(const y of [.5,.95])box(root,x0+deep/2+.3,top/2+.3+y,z0+s*len/2,Math.hypot(deep,top),.045,.045,alloy).rotation.z=Math.atan2(top,deep);
   block(root,x0+deep/2+.3,z0,deep+1.4,len+.3);shade(x0-.2,z0-len/2,x0+deep+.7,z0+len/2,top+.9,.1,.03)
 }
 stand(Z(22),25.6);stand(Z(52),25.6);
 // Race control: a block base, a stair, and a glazed room under a deep roof that looks down both lanes.
 {
   const tx=FX+5.4,tz=Z(-14),w=6.4,d=5.4,f=5.4,h=2.9;
   box(root,tx,f/2,tz,w-.8,f,d-.8,navy);box(root,tx,.12,tz,w-.5,.24,d-.5,barrier);
   for(let k=0;k<4;k++)box(root,tx,.96+k*1.2,tz,w-.77,.018,d-.77,steel);
   box(root,tx,f+.1,tz,w,.24,d,steel);box(root,tx,f+.62,tz,w-.1,.8,d-.1,navy);
   const pane=new T.MeshStandardMaterial({color:0x5b8295,roughness:.05,metalness:.7,transparent:true,opacity:.62,envMapIntensity:1.5});pane.name='Tower glass';
   box(root,tx,f+1.92,tz,w-.24,1.8,d-.24,pane);
   for(const a of [-1,1])for(const b of [-1,1])box(root,tx+a*(w/2-.1),f+1.9,tz+b*(d/2-.1),.12,1.86,.12,steel);
   for(let k=-1;k<=1;k++){for(const b of [-1,1])box(root,tx+k*w/4,f+1.9,tz+b*(d/2-.1),.06,1.86,.08,steel);for(const a of [-1,1])box(root,tx+a*(w/2-.1),f+1.9,tz+k*d/4,.08,1.86,.06,steel)}
   box(root,tx,f+h,tz,w+1.7,.2,d+1.7,steel);box(root,tx,f+h-.12,tz,w+1.4,.03,d+1.4,warm);box(root,tx,f+h+.13,tz,w+1.76,.07,d+1.76,red);
   plate(root,tx-(w-.8)/2-.015,3.5,tz,2.1,-pi/2);plate(root,tx-.7,3.5,tz+(d-.8)/2+.015,2.1,0);
   box(root,tx+1.75,1.29,tz+(d-.8)/2+.01,1.06,2.16,.05,steel);box(root,tx+1.75,1.27,tz+(d-.8)/2+.03,.92,2.04,.05,navy);box(root,tx+2.1,1.22,tz+(d-.8)/2+.075,.03,.2,.05,alloy);
   // The stair climbs the back wall.
   for(let k=0;k<27;k++){box(root,tx+w/2+.32,.2+k*.2,tz+3.1-k*.245,.9,.04,.27,alloy)}
   for(const e of [-.13,.77])for(const y of [0,.95])box(root,tx+w/2+e,2.75+y,tz-.1,.05,y?.05:.24,8.3,steel).rotation.x=Math.atan2(5.2,6.4);
   box(root,tx+w/2+.32,f+.06,tz-4.0,.95,.06,1.4,alloy);
   block(root,tx+.3,tz,w+1.6,d+3);shade(tx-w/2,tz-d/2,tx+w/2,tz+d/2,f+h+.2,0,.03)
 }
 // ---------- Trees and grass margins ----------
 if(prop){
   const rows=[];
   for(let k=0;k<17;k++)rows.push([CX-HALF-13.5-rnd()*4.5,Z(-34+k*24+rnd()*9),1+.55*rnd()]);
   for(let k=0;k<6;k++)rows.push([FX+15+rnd()*7,Z(84+k*17+rnd()*6),.95+.5*rnd()]);
   rows.forEach(([x,z,s],i)=>{prop(root,i%5===2?'ash':i%2?'pine':'pine-2',x,-.05,z,rnd()*6.283,s,'strip');shadow(root,x+1.4*s,z+.9*s,6.4*s,5.2*s,.5,.02);block(root,x,z,.8,.8)})
 }
 // The way in: a road from the west parking field, round behind the stands, to the staging lanes.
 const W=x=>x-CX;
 lay(W(-103.5),W(-91.8),S0-307,S0-300,.025,asphalt,8,8);lay(W(-103.5),W(-96.5),-43,S0-307,.025,asphalt,7,8);lay(HALF+12.8,W(-103.5),-43,-36,.025,asphalt,8,8);
 // ---------- Where a visitor can walk ----------
 const zones=[
   [CX-HALF,Z(RACE+BRAKE+TRAP-4),CX+HALF+.3,Z(-43.5),'Drag strip'],
   [CX+HALF+.3,Z(RACE+40),-92,Z(-43.5),'Drag strip'],
   [-92,252,-12,359,'Drag strip'],[-12.2,291.4,34.8,294.6,'Drag strip']
 ];
 const at=(x,z)=>zones.find(s=>x>=s[0]&&x<=s[2]&&z>=s[1]&&z<=s[3])||null;
 return {surface:(x,z)=>at(x,z)?0:null,name:(x,z)=>at(x,z)?.[4]||null,
   view:[CX+HALF/2-1.2,Z(-9.4),-.09,-.01],finish:[CX-2.3,Z(RACE-34),.03,.07],root}
}
