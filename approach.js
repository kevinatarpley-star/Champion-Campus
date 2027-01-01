// The road in from the outside world: main entrance, boulevard, roundabout,
// the bridge over the circuit and the ramp down into campus. Meter scale.
// Everything here is made on the device. Lettering only, no crest or logo.
export function buildApproach(api,plant={}) {
 const {T,scene,box,cyl,mat,mesh,label,block,texture,shadow,plate}=api;
 const pi=Math.PI,tau=2*pi;
 // The offline export replaces contact shadows with nothing. Skip every painted shadow there.
 const decals=!!shadow(new T.Group(),0,0,1,1);
 const AX=46,DECK=6,RUN=80,slope=Math.atan(DECK/RUN);
 const group=name=>{const g=new T.Group();g.name=name;g.userData.dynamic=true;scene.add(g);return g};
 const span=group('Approach bridge'),outer=group('Approach boulevard'),lots=group('Approach parking'),horizon=group('Approach horizon');
 let seed=5179;
 const rnd=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
 function grain(c,w,h,strength){
   const raw=c.getImageData(0,0,w,h),p=raw.data;
   for(let i=0;i<p.length;i+=4){const a=(rnd()-.5)*strength;p[i]+=a;p[i+1]+=a;p[i+2]+=a}
   c.putImageData(raw,0,0)
 }
 const steel=mat(0x0d1116,.46,.5),band=api.clad(mat(0x0b1622,.42,.34)),red=mat(0x800000,.36,.3);
 const concrete=api.stonework(0xb4b1a8),kerb=api.stonework(0xa6a39a),rubber=mat(0x14181b,.82),soil=api.earth();
 const cedar=api.woods(api.CEDAR,'Cedar',{worn:.4}),roofing=mat(0x8c9196,.92,.02),glassy=mat(0x0f151b,.16,.6);
 const warm=new T.MeshBasicMaterial({color:0xffdcae});warm.name='LED warm street';
 // Asphalt with the markings painted in. One tile is twelve metres of road.
 function pavement(kind){
   const map=texture(256,512,(c,w,h)=>{
     c.fillStyle='#3c3e42';c.fillRect(0,0,w,h);
     for(let i=0;i<26;i++){
       const x=rnd()*w,y=rnd()*h,r=20+rnd()*70,g=c.createRadialGradient(x,y,0,x,y,r);
       g.addColorStop(0,rnd()<.5?'rgba(255,255,255,.035)':'rgba(0,0,0,.07)');g.addColorStop(1,'rgba(0,0,0,0)');
       c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r)
     }
     grain(c,w,h,24);
     const walk=kind==='deck'?.13:0;
     if(walk){
       // Raised walks on both sides of a deck or ramp.
       for(const x of [0,w*(1-walk)]){
         c.fillStyle='#b3b0a7';c.fillRect(x,0,w*walk,h);
         c.fillStyle='rgba(60,60,58,.5)';for(let j=0;j<6;j++)c.fillRect(x,j*h/6,w*walk,2);
       }
       c.fillStyle='#8f8c84';c.fillRect(w*walk-3,0,3,h);c.fillRect(w*(1-walk),0,3,h)
     }
     const a=walk+.03,b=1-walk-.03;
     c.fillStyle='#e7e5dc';
     if(kind!=='plain'){c.fillRect(w*a,0,w*.016,h);c.fillRect(w*b-w*.016,0,w*.016,h)}
     if(kind==='lanes')c.fillRect(w*.493,0,w*.014,h*.27);
     if(kind==='two'||kind==='deck'){c.fillStyle='#d6a326';c.fillRect(w*.484,0,w*.011,h);c.fillRect(w*.505,0,w*.011,h)}
   });
   map.wrapT=T.RepeatWrapping;
   const m=new T.MeshStandardMaterial({map,roughness:.9,metalness:.02,side:T.DoubleSide});m.name='Road '+kind;return api.tarmac?.(m)||m
 }
 const road={plain:pavement('plain'),edge:pavement('edge'),two:pavement('two'),lanes:pavement('lanes'),deck:pavement('deck')};
 const tarmac=(u,v)=>{
   const map=road.plain.map.clone();map.wrapS=map.wrapT=T.RepeatWrapping;map.repeat.set(u,v);map.needsUpdate=true;
   const m=new T.MeshStandardMaterial({map,roughness:.92,metalness:.02});m.name='Parking surface';return api.tarmac?.(m)||m
 };
 const paving=(()=>{
   const map=texture(128,128,(c,w,h)=>{
     c.fillStyle='#b6b3aa';c.fillRect(0,0,w,h);grain(c,w,h,14);
     c.fillStyle='rgba(70,70,66,.55)';c.fillRect(0,0,w,2);c.fillRect(0,0,2,h)
   });
   map.wrapS=map.wrapT=T.RepeatWrapping;
   const m=new T.MeshStandardMaterial({map,roughness:.86,metalness:.02,side:T.DoubleSide});m.name='Walk paving';return api.slabs?.(m)||m
 })();
 // Mown lawn: light and dark passes of the mower, running the length of the lawn.
 function stripes(n,along=1){
   const map=texture(256,64,(c,w,h)=>{
     for(let i=0;i<n;i++){c.fillStyle=i%2?'rgb(82,98,50)':'rgb(100,117,59)';c.fillRect(Math.round(i*w/n),0,Math.ceil(w/n),h)}
     grain(c,w,h,18)
   });
   map.wrapS=map.wrapT=T.RepeatWrapping;map.repeat.set(1,along);
   const m=new T.MeshStandardMaterial({map,roughness:.96,metalness:0,side:T.DoubleSide});m.name='Mown lawn';
   // The same blades as every other lawn; the picture above only says which way the mower went.
   if(api.lawn){m.customProgramCacheKey=()=>'mown lawn';m.onBeforeCompile=s=>{Object.assign(s.uniforms,api.lawn.uniforms);s.fragmentShader=api.lawn.glsl+s.fragmentShader.replace('#include <map_fragment>','{vec3 at=cameraPosition-(vec4(vViewPosition,0.)*viewMatrix).xyz;float way=clamp((dot(texture2D(map,vMapUv).rgb,vec3(.3,.6,.1))-.102)/.047,0.,1.);diffuseColor.rgb=lawnAt(at.xz)*mix(.88,1.12,way);}').replace('#include <lights_fragment_end>',api.lawn.end)}}
   return m
 }
 const lawn=stripes(4,26),green=stripes(8);
 // Tulips in clumps of two crossed cards, red and white.
 const tuft=new T.PlaneGeometry(1,1);tuft.translate(0,.5,0);
 function tulip(hue){
   const map=texture(128,128,(c,w,h)=>{
     for(let i=0;i<11;i++){
       const x=12+rnd()*(w-24),top=16+rnd()*44,lean=(rnd()-.5)*10;
       c.fillStyle=rnd()<.5?'#4c9440':'#3a7c36';c.beginPath();c.ellipse(x+(rnd()-.5)*10,h-15-rnd()*14,3.4,18,(rnd()-.5)*.7,0,tau);c.fill();
       c.strokeStyle='#3c7a34';c.lineWidth=2.4;c.beginPath();c.moveTo(x,h);c.quadraticCurveTo(x+lean*.3,(h+top)/2,x+lean,top+8);c.stroke();
       const g=c.createLinearGradient(0,top-7,0,top+11);g.addColorStop(0,hue[0]);g.addColorStop(1,hue[1]);
       c.fillStyle=g;c.beginPath();c.ellipse(x+lean,top+2,6.4,8.8,0,0,tau);c.fill();
       c.fillStyle=hue[2];c.beginPath();c.ellipse(x+lean-2.1,top,2.1,5.6,0,0,tau);c.fill()
     }
   });
   const m=new T.MeshStandardMaterial({map,alphaTest:.5,side:T.DoubleSide,roughness:.85,metalness:0});m.name='Tulips';return m
 }
 const tulips=[tulip(['#e2253d','#a61026','#f46476']),tulip(['#fffdf6','#e4e0cd','#ffffff'])];
 // pattern 0 red, 1 white, 2 mixed, 3 broad red and white bands.
 function bed(parent,x0,z0,x1,z1,pattern=0,y=0){
   const w=x1-x0,d=z1-z0,nx=Math.max(1,Math.round(w/.46)),nz=Math.max(1,Math.round(d/.46));
   box(parent,(x0+x1)/2,y+.07,(z0+z1)/2,w,.14,d,soil);
   for(let i=0;i<nx;i++)for(let j=0;j<nz;j++){
     const x=x0+(i+.5+(rnd()-.5)*.5)*w/nx,z=z0+(j+.5+(rnd()-.5)*.5)*d/nz,r=rnd()*pi,h=.42+.2*rnd();
     const m=tulips[pattern===2?(i+j)%2:pattern===3?Math.floor(Math.max(i,j)/7)%2:pattern];
     for(const a of [0,pi/2])mesh(parent,tuft,m,x,y+.13,z,r+a).scale.set(.62,h,1)
   }
 }
 // Painted block in the same navy as the halls. One texture is 3.2 m by 1.6 m.
 const courses=texture(1024,512,(c,w,h)=>{
   c.fillStyle='#070d1a';c.fillRect(0,0,w,h);
   for(let j=0;j<8;j++)for(let i=-1;i<8;i++){
     const x=128*i+64*(j%2),y=64*j,n=Math.round(rnd()*6);
     c.fillStyle='rgb('+(13+n)+','+(29+n)+','+(56+n)+')';c.fillRect(x+1,y+1,126,62);
     c.fillStyle='rgba(180,196,210,.10)';c.fillRect(x+2,y+2,124,1);
     c.fillStyle='rgba(0,0,0,.4)';c.fillRect(x+1,y+61,126,2)
   }
   grain(c,w,h,9)
 });
 courses.wrapS=courses.wrapT=T.RepeatWrapping;
 const blockwork=new T.MeshStandardMaterial({map:courses,roughness:.82,metalness:.03,side:T.DoubleSide});
 blockwork.name='Block wall approach';
 function geometry(pos,uv,idx){
   const g=new T.BufferGeometry();
   g.setAttribute('position',new T.Float32BufferAttribute(pos,3));
   g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
   g.setIndex(idx);g.computeVertexNormals();return g
 }
 // A ribbon of constant width along a centreline of [x,y,z] points.
 function ribbon(parent,pts,width,material,tile=12,closed=false){
   const pos=[],uv=[],idx=[],n=pts.length;let run=0;
   for(let i=0;i<n+(closed?1:0);i++){
     const p=pts[i%n],a=closed?pts[(i-1+n)%n]:pts[Math.max(0,i-1)],b=closed?pts[(i+1)%n]:pts[Math.min(n-1,i+1)];
     let tx=b[0]-a[0],tz=b[2]-a[2];const l=Math.hypot(tx,tz)||1;tx/=l;tz/=l;
     if(i){const q=pts[(i-1)%n];run+=Math.hypot(p[0]-q[0],p[1]-q[1],p[2]-q[2])}
     pos.push(p[0]+tz*width/2,p[1],p[2]-tx*width/2,p[0]-tz*width/2,p[1],p[2]+tx*width/2);
     uv.push(0,run/tile,1,run/tile);
     if(i){const k=2*i-2;idx.push(k,k+1,k+2,k+1,k+3,k+2)}
   }
   const o=new T.Mesh(geometry(pos,uv,idx),material);parent.add(o);return o
 }
 const ring=(cx,cz,r,y,n=64)=>Array.from({length:n},(_,i)=>[cx+r*Math.cos(tau*i/n),y,cz+r*Math.sin(tau*i/n)]);
 // A wall face from three or four corners. Texture units are metres.
 function face(parent,pts,material=blockwork,su=3.2,sv=1.6){
   const pos=[],uv=[],o=pts[0];
   for(const p of pts){pos.push(...p);uv.push(Math.hypot(p[0]-o[0],p[2]-o[2])/su,p[1]/sv)}
   const m=new T.Mesh(geometry(pos,uv,pts.length===3?[0,1,2]:[0,1,2,0,2,3]),material);parent.add(m);return m
 }
 // Four block faces and a cap around a rectangle.
 function walls(parent,x0,z0,x1,z1,y0,y1,cap=concrete){
   face(parent,[[x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0]]);
   face(parent,[[x1,y0,z0],[x1,y0,z1],[x1,y1,z1],[x1,y1,z0]]);
   face(parent,[[x1,y0,z1],[x0,y0,z1],[x0,y1,z1],[x1,y1,z1]]);
   face(parent,[[x0,y0,z1],[x0,y0,z0],[x0,y1,z0],[x0,y1,z1]]);
   if(cap)box(parent,(x0+x1)/2,y1+.07,(z0+z1)/2,x1-x0+.16,.14,z1-z0+.16,cap)
 }
 // Sun-side shadows for the parts of campus beyond the reach of the shadow map.
 const dusk=new T.MeshBasicMaterial({color:0x05070b,transparent:true,opacity:.32,depthWrite:false});
 // Painted shadows follow the same sun as the sky and the shadow map.
 const sunAt=api.sun||[-40,46,-24],SUN=[-sunAt[0]/sunAt[1],-sunAt[2]/sunAt[1]];
 function shade(parent,pts,y=.055){
   if(!decals)return null;
   const s=new T.Shape();pts.forEach(([x,z],i)=>i?s.lineTo(x,-z):s.moveTo(x,-z));s.closePath();
   const o=new T.Mesh(new T.ShapeGeometry(s),dusk);o.rotation.x=-pi/2;o.position.y=y;o.renderOrder=1;parent.add(o);return o
 }
 function cast(parent,x0,z0,x1,z1,top,base=0,y=.055){
   const a=[base*SUN[0],base*SUN[1]],b=[top*SUN[0],top*SUN[1]];
   return shade(parent,[[x0+a[0],z0+a[1]],[x1+a[0],z0+a[1]],[x1+b[0],z0+b[1]],[x1+b[0],z1+b[1]],[x0+b[0],z1+b[1]],[x0+a[0],z1+a[1]]],y)
 }
 const softShadows=new T.Group();softShadows.name='Approach soft shadows';softShadows.visible=false;scene.add(softShadows);
 const tree=(x,y,z,s,flower)=>{if(plant.tree){plant.tree(x,y,z,s,flower);block(outer,x,z,.7,.7)}};
 function pole(parent,x,z,h,arms){
   cyl(parent,x,h/2,z,.075,.11,h,steel,10);cyl(parent,x,.2,z,.2,.24,.4,steel,10);
   for(const [dx,dz] of arms){
     box(parent,x+dx*.75,h-.08,z+dz*.75,Math.abs(dx)*1.5+.08,.07,Math.abs(dz)*1.5+.08,steel);
     box(parent,x+dx*1.45,h-.14,z+dz*1.45,dx?.72:.3,.07,dz?.72:.3,steel);
     box(parent,x+dx*1.45,h-.185,z+dz*1.45,dx?.6:.22,.025,dz?.6:.22,warm)
   }
   block(parent,x,z,.4,.4)
 }

 // Open steel railing on a low kerb between two points, level or sloping.
 function railing(parent,a,b){
   const dx=b[0]-a[0],dy=b[1]-a[1],dz=b[2]-a[2],run=Math.hypot(dx,dz),len=Math.hypot(run,dy),alongX=Math.abs(dx)>Math.abs(dz);
   const bar=(y,h,t,m)=>{
     const o=box(parent,(a[0]+b[0])/2,(a[1]+b[1])/2+y,(a[2]+b[2])/2,alongX?len:t,h,alongX?t:len,m);
     if(alongX)o.rotation.z=Math.atan(dy/dx);else o.rotation.x=-Math.atan(dy/dz);
   };
   bar(.13,.26,.3,concrete);bar(1.12,.06,.09,steel);for(const y of [.5,.72,.94])bar(y,.025,.03,steel);
   const n=Math.max(1,Math.round(run/2.4));
   for(let i=0;i<=n;i++){const t=i/n;box(parent,a[0]+dx*t,a[1]+dy*t+.69,a[2]+dz*t,.06,.86,.06,steel)}
 }
 // ---------- Inside the circuit: arrival loop, ramp and overlook ----------
 const LX=-56,LZ=71;
 ribbon(span,ring(LX,LZ,7.3,.03),5.4,road.edge,tau*7.3/4,true);
 cyl(span,LX,.16,LZ,4.6,4.6,.32,kerb,40);cyl(span,LX,.33,LZ,4.35,4.35,.04,soil,40);
 block(span,LX,LZ,6.4,6.4);
 if(plant.tree)plant.tree(LX,.33,LZ,1.25,'pink');
 ribbon(span,[[LX+9.6,.025,71],[-42,.025,71]],7,road.two);
 ribbon(span,[[LX,.04,LZ-9.6],[LX,.04,55.9]],5,paving,2);
 // Ramp: eighty metres at 7.5 percent, held by block walls.
 ribbon(span,[[-42,.03,71],[38,DECK+.03,71]],10,road.deck);
 for(const z of [66,76])face(span,[[-42,0,z],[38,0,z],[38,DECK,z]]);
 for(const z of [66.17,75.83])railing(span,[-42,0,z],[38,DECK,z]);
 // Overlook where the road turns onto the bridge.
 walls(span,38,65.5,51.5,80,0,DECK,null);
 ribbon(span,[[38,DECK+.03,72.75],[51.5,DECK+.03,72.75]],14.5,road.plain);
 railing(span,[38,DECK,65.67],[51.5,DECK,65.67]);railing(span,[51.33,DECK,65.5],[51.33,DECK,80]);
 railing(span,[38.17,DECK,76],[38.17,DECK,80]);railing(span,[38,DECK,79.83],[40.5,DECK,79.83]);
 label(span,'CHAMPION UNIVERSITY',51.53,3.5,72.75,11.4,.98,pi/2);
 box(span,51.53,2.82,72.75,.04,.08,12.2,red);
 label(span,'CHAMPION UNIVERSITY',44.75,3.5,65.47,11.4,.98,pi);
 box(span,44.75,2.82,65.47,12.2,.08,.04,red);
 // ---------- The bridge over the circuit ----------
 box(span,AX,DECK-.2,96.75,11,.4,33.5,concrete);
 ribbon(span,[[AX,DECK+.035,79.9],[AX,DECK+.035,113.5]],11,road.deck);
 for(const x of [40.8,51.2]){
   box(span,x,4.952,95.25,.6,1.304,30.5,band);
   box(span,x,4.33,95.25,.72,.07,30.5,red);
   railing(span,[x<AX?40.67:51.33,DECK,80],[x<AX?40.67:51.33,DECK,113.5])
 }
 for(const x of [43.4,46,48.6])box(span,x,5.2,95.25,.45,1.2,30.5,steel);
 label(span,'CHAMPION UNIVERSITY',40.49,5.12,95.13,14.6,.86,-pi/2);
 label(span,'CHAMPION UNIVERSITY',51.51,5.12,95.13,14.6,.86,pi/2);
 // South abutment and the ramp down to the roundabout.
 walls(span,40.5,110.5,51.5,113.5,0,DECK,null);
 ribbon(span,[[AX,DECK+.03,113.5],[AX,.03,193.5],[AX,.03,199]],11,road.deck);
 for(const x of [40.5,51.5])face(span,[[x,0,193.5],[x,0,113.5],[x,DECK,113.5]]);
 for(const x of [40.67,51.33])railing(span,[x,DECK,113.5],[x,0,193.5]);
 // Shadows for phones, where the sun casts none.
 cast(softShadows,40.5,80,51.5,110.5,DECK,4.3);
 cast(softShadows,38,65.5,51.5,80,DECK);
 shade(softShadows,[[-42,76],[38,76],[38+DECK*SUN[0],76+DECK*SUN[1]]]);
 shade(outer,[[51.5,113.5],[51.5+DECK*SUN[0],113.5+DECK*SUN[1]],[51.5,193.5]]);

 // ---------- Roundabout ----------
 const RX=AX,RZ=216;
 ribbon(outer,ring(RX,RZ,14,.045,96),8,road.edge,tau*14/7,true);
 ribbon(outer,ring(RX,RZ,19.75,.05,96),2.5,paving,tau*19.75/50,true);
 cyl(outer,RX,.17,RZ,10,10,.34,kerb,64);cyl(outer,RX,.35,RZ,9.7,9.7,.04,lawn,64);
 const sign=(parent,x,z,w,h,deep,letter)=>{
   walls(parent,x-w/2,z-deep/2,x+w/2,z+deep/2,0,h);
   for(const s of [-1,1]){
     label(parent,'CHAMPION UNIVERSITY',x,h*.56,z+s*(deep/2+.03),w*.82,w*.82/11.6,s>0?0:pi);
     box(parent,x,h*.56-w*.058,z+s*(deep/2+.03),w*.86,.07,.03,red)
   }
   for(const dx of [-w*.3,0,w*.3])box(parent,x+dx,.12,z+deep/2+.9,.5,.1,.22,warm)
 };
 // A lettered tower closes the view up the boulevard and marks the campus from every side.
 const TOP=46,TW=6.2;
 walls(outer,RX-TW/2-1.3,RZ-TW/2-1.3,RX+TW/2+1.3,RZ+TW/2+1.3,0,1.2);
 walls(outer,RX-TW/2,RZ-TW/2,RX+TW/2,RZ+TW/2,0,TOP,null);
 box(outer,RX,TOP-7.1,RZ,TW+.16,.24,TW+.16,red);
 box(outer,RX,TOP+.12,RZ,TW+.5,.24,TW+.5,band);
 for(const dx of [-1,1])for(const dz of [-1,1])box(outer,RX+dx*(TW/2-.4),TOP+2.5,RZ+dz*(TW/2-.4),.8,4.6,.8,band);
 box(outer,RX,TOP+2.4,RZ,TW-1.9,4.3,TW-1.9,warm);
 box(outer,RX,TOP+4.95,RZ,TW+.7,.34,TW+.7,band);box(outer,RX,TOP+5.2,RZ,TW+.2,.16,TW+.2,red);
 for(const [dx,dz,r] of [[0,1,0],[0,-1,pi],[1,0,pi/2],[-1,0,-pi/2]]){
   const t=label(outer,'CHAMPION UNIVERSITY',RX+dx*(TW/2+.03),TOP*.5-1.5,RZ+dz*(TW/2+.03),24,2.07,r);t.rotation.z=pi/2
 }
 block(outer,RX,RZ,16,16);cast(outer,RX-TW/2,RZ-TW/2,RX+TW/2,RZ+TW/2,TOP+5);
 for(const [a,b,c,d] of [[RX-5.9,RZ+4.6,RX+5.9,RZ+5.9],[RX-5.9,RZ-5.9,RX+5.9,RZ-4.6],[RX-5.9,RZ-4.6,RX-4.6,RZ+4.6],[RX+4.6,RZ-4.6,RX+5.9,RZ+4.6]])bed(outer,a,b,c,d,2,.36);
 // East and west arms lead to the parking fields.
 for(const s of [-1,1]){
   const lx=AX+s*98;
   ribbon(outer,[[AX+s*17.6,.03,RZ],[lx,.03,RZ]],7,road.two);
   ribbon(outer,[[lx,.032,RZ-3.5],[lx,.032,252]],7,road.two);
 }
 // ---------- Boulevard to the main entrance ----------
 const B0=234,B1=424,END=452;
 for(const x of [39.5,52.5])ribbon(outer,[[x,.03,B0-2.4],[x,.03,B1]],7,road.lanes);
 for(const x of [34.25,57.75])ribbon(outer,[[x,.05,B0],[x,.05,B1-12]],3.5,paving,3.5/1);
 box(outer,AX,.11,(B0+412)/2,6,.22,412-B0,kerb);box(outer,AX,.225,(B0+412)/2,5.6,.03,411.6-B0,lawn);
 cyl(outer,AX,.11,B0,3,3,.22,kerb,24);cyl(outer,AX,.11,412,3,3,.22,kerb,24);
 // A planted island greets each way in. The two show cars that stood here were not accurate to real ones.
 for(const [z,flower] of [[410.5,'pink'],[236.5,'white']]){
   cyl(outer,AX,.2,z,2.6,2.7,.4,kerb,48);cyl(outer,AX,.415,z,2.42,2.42,.03,lawn,48);
   tree(AX,.42,z,1.3,flower);block(outer,AX,z,5.4,5.4)
 }
 // Twin banners read CHAMPION | UNIVERSITY to the road in both directions.
 const banner=(x,z,side,word)=>{
   const bx=x+side*.68;
   box(outer,bx,6.9,z,.9,2.6,.05,band);
   for(const y of [8.24,5.56])box(outer,bx,y,z,.98,.06,.07,steel);
   box(outer,bx,8.06,z,.9,.1,.06,red);
   for(const f of [-1,1]){const t=label(outer,word,bx,6.8,z+f*.035,2.24,.4,f>0?0:pi);t.rotation.z=pi/2}
 };
 for(let k=0;k<11;k++){
   const z=242+k*15.2;
   for(const x of [29.6,62.4])tree(x,.0,z,1.0+.25*rnd(),k%2?'pink':'white');
   if(k<10){
     tree(AX,.22,z+3.2,.95+.2*rnd(),k%2?'white':'pink');bed(outer,AX-1.1,z+5.5,AX+1.1,z+9.3,k%2,.23);
     pole(outer,AX,z+10.8,9,[[-1,0],[1,0]]);banner(AX,z+10.8,-1,'CHAMPION');banner(AX,z+10.8,1,'UNIVERSITY')
   }
 }
 // Main entrance: two pylons and two lettered wing walls.
 const GZ=402;
 for(const s of [-1,1]){
   const px=AX+s*15;
   walls(outer,px-1.3,GZ-1.3,px+1.3,GZ+1.3,0,8.6);
   box(outer,px,8.2,GZ,2.72,.16,2.72,red);box(outer,px,8.95,GZ,1.5,.42,1.5,warm);box(outer,px,9.2,GZ,2.0,.1,2.0,steel);
   block(outer,px,GZ,2.7,2.7);plate(outer,px,5.55,GZ+1.34,2.42);plate(outer,px,5.55,GZ-1.34,2.42,pi);
   const wing=new T.Group();wing.position.set(AX+s*26.5,0,GZ+2.2);wing.rotation.y=-s*.2;outer.add(wing);
   sign(wing,0,0,19.5,3.0,.9);block(wing,0,0,19.5,1.2);bed(wing,-9.2,.8,9.2,2.3,3);
   cast(outer,px-1.3,GZ-1.3,px+1.3,GZ+1.3,8.6)
 }
 // The road carries on through the hills to the city.
 // The four lanes narrow to two. The outer edges run out exactly where the edge of the two-lane road lies.
 for(const [x,xe,y] of [[39.5,45.2,.028],[52.5,46.8,.022]])ribbon(outer,[[x,y,B1],[xe,y,B1+26]],7,road.plain);
 ribbon(outer,[[AX,.016,413],[AX,.016,B1+22]],7,road.plain);
 ribbon(horizon,[[AX,.034,B1+12],[AX,.034,1480]],8.6,road.two);
 const city=texture(2048,256,(c,w,h)=>{
   const tall=x=>{const t=(x-w*.5)/(w*.13);return Math.exp(-t*t)};
   for(const [n,shade,low,high,lit] of [[90,'#a9b4bd',14,48,0],[70,'#8e9aa6',18,74,.5],[46,'#73808d',20,96,1]]){
     for(let i=0;i<n;i++){
       const x=rnd()*w,bw=10+rnd()*30,k=tall(x),bh=low+rnd()*(high-low)*(.35+.65*k)+(rnd()<.12*k?40+rnd()*70:0),y=h-22-bh;
       c.fillStyle=shade;c.fillRect(x,y,bw,bh+24);
       if(rnd()<.3)c.fillRect(x+bw*.3,y-5-rnd()*9,bw*.4,14);
       if(lit)for(let j=0;j<bw*bh/26*lit;j++){
         c.fillStyle=rnd()<.7?'rgba(255,214,160,.75)':'rgba(214,232,255,.6)';
         c.fillRect(x+2+rnd()*(bw-4),y+3+rnd()*(bh-4),1.3,1.6)
       }
     }
   }
   // Ground haze matches the fog so the horizon closes without a seam.
   const fog=scene.fog?scene.fog.color.getHex():0xcfe1f1,tone=[16,8,0].map(n=>(fog>>n)&255).join(','),g=c.createLinearGradient(0,h*.34,0,h);
   g.addColorStop(0,'rgba('+tone+',0)');g.addColorStop(.62,'rgba('+tone+',.55)');g.addColorStop(.9,'rgba('+tone+',1)');
   c.fillStyle=g;c.fillRect(0,0,w,h)
 });
 const skyline=mesh(horizon,new T.PlaneGeometry(),new T.MeshBasicMaterial({map:city,transparent:true,fog:false,toneMapped:false,depthWrite:false}),AX,74,1620,pi);
 skyline.scale.set(1500,187.5,1);skyline.renderOrder=-5;

 // ---------- Six buildings on the boulevard ----------
 // Office glass by day: the sky in it, and rooms behind it with ceilings, lights, desks and blinds. The rooms are
 // worked out in the shader for where the visitor stands, so they shift past the window posts as real ones do
 // and cost no geometry. The picture below is what the lean renderer and the offline pictures use.
 function facade(floors){
   const bays=20,first=4.8,each=4.2,H=first+each*(floors-1);
   const map=texture(1024,512,(c,w,h)=>{
     c.fillStyle='#0b1420';c.fillRect(0,0,w,h);
     let y1=h;
     for(let f=0;f<floors;f++){
       const fh=(f?each:first)/H*h,y0=y1-fh,sp=(f?1.0:1.15)/H*h,pw=w/bays;
       for(let b=0;b<bays;b+=2){
         const lit=rnd()<.6,drop=rnd()<.3?(fh-sp)*(.2+.45*rnd()):0;
         for(const x of [b*pw,(b+1)*pw]){
           const g=c.createLinearGradient(0,y0+sp,0,y1);g.addColorStop(0,'#2b3f54');g.addColorStop(.45,'#18283a');g.addColorStop(1,'#0e1823');
           c.fillStyle=g;c.fillRect(x+2,y0+sp,pw-4,fh-sp-2);
           if(lit){c.fillStyle='rgba(226,232,236,.75)';for(let k=0;k<3;k++)c.fillRect(x+6+k*3,y0+sp+4+k*5,pw-14-k*6,1.4)}
           if(drop){c.fillStyle='rgba(150,150,146,.8)';c.fillRect(x+2,y0+sp,pw-4,drop)}
           c.fillStyle='#0a1118';c.fillRect(x+pw/2-1,y0+sp,2,fh-sp)
         }
       }
       c.fillStyle='#0b1622';c.fillRect(0,y0,w,sp);c.fillStyle='rgba(150,170,190,.12)';c.fillRect(0,y0+sp-2,w,2);
       y1=y0
     }
     grain(c,w,h,6)
   });
   map.wrapS=T.RepeatWrapping;
   const m=new T.MeshStandardMaterial({map,roughness:.2,metalness:.55,side:T.DoubleSide});
   m.name='Curtain wall '+floors;m.customProgramCacheKey=()=>'office glass';
   m.onBeforeCompile=s=>{
     s.uniforms.uTall={value:H};
     s.vertexShader='varying vec3 vAt;\n'+s.vertexShader.replace('#include <project_vertex>','#include <project_vertex>\nvAt=(modelMatrix*vec4(transformed,1.)).xyz;');
     s.fragmentShader=`varying vec3 vAt;uniform float uTall;
float pick(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
// How much of a pixel a strip of half width w covers, d away from its middle.
float strip(float d,float w,float px){return clamp((w-d)/px+.5,0.,1.);}
`+s.fragmentShader.replace('#include <map_fragment>',`
 float along=vMapUv.x*44.,up=vMapUv.y*uTall,pxA=max(fwidth(along),1e-4),pxU=max(fwidth(up),1e-4);
 vec3 toward=normalize(vAt-cameraPosition),out_=normalize(cross(dFdx(vAt),dFdy(vAt)));
 out_=abs(out_.x)>abs(out_.z)?vec3(sign(out_.x),0.,0.):vec3(0.,0.,sign(out_.z));if(dot(out_,toward)>0.)out_=-out_;
 float storey=up<4.8?0.:1.+floor((up-4.8)/4.2),tall=storey<.5?3.65:3.2,y=up-(storey<.5?0.:4.8+(storey-1.)*4.2),cell=floor(along/4.4),x=along-cell*4.4;
 vec2 seed=vec2(cell+storey*31.+floor(dot(vAt,out_)+.5)*.37,storey*7.+dot(out_,vec3(3.,0.,5.))+floor(dot(vAt,vec3(abs(out_.z),0.,abs(out_.x)))/60.));
 float r1=pick(seed+.13),r2=pick(seed+2.71),r3=pick(seed+5.9),r4=pick(seed+9.3);
 vec3 ray=vec3(dot(toward,cross(out_,vec3(0.,1.,0.))),toward.y,max(-dot(toward,out_),.03));ray.xy+=vec2(1e-5);
 // The room: 4.4 m wide, as tall as its window, 5 to 8 m deep.
 float deep=5.+3.*r1;vec3 from=vec3(x,y,0.),t3=vec3(((ray.x>0.?4.4:0.)-x)/ray.x,((ray.y>0.?tall:0.)-y)/ray.y,deep/ray.z);
 float k=max(min(t3.x,min(t3.y,t3.z)),0.);vec3 hit=from+ray*k;float back=clamp(hit.z/deep,0.,1.),day=mix(1.,.24,sqrt(back)),on=step(.32,r2);
 vec3 room;
 if(k==t3.y&&ray.y>0.){float lines=abs(fract(hit.z/2.1+.5)-.5)*2.1,ends=step(.5,hit.x)*step(hit.x,3.9);room=vec3(.40,.41,.42)*day+on*ends*strip(lines,.07,.03+k*.004)*vec3(2.4,2.35,2.2);}
 else if(k==t3.y)room=mix(vec3(.17,.18,.20),vec3(.21,.16,.11),step(.7,r3))*day;
 else if(k==t3.z){room=mix(vec3(.38,.39,.40),vec3(.07,.11,.19),step(.72,r4))*day;room*=1.-.55*step(abs(hit.x-1.-2.4*r3),.46)*step(hit.y,2.1);}
 else room=vec3(.36,.37,.38)*day;
 room*=1.+.45*on*(1.-day);
 // Desks and screens stand a little way in.
 float near_=1.3+1.9*r4,kd=near_/ray.z;if(kd<k&&r1>.22){vec3 q=from+ray*kd;float m1=abs(fract((q.x+r3)/1.45)-.5)*1.45;
  if(q.y<.74&&q.x>.35&&q.x<4.05)room=q.y>.70?vec3(.42,.38,.33)*.8:mix(vec3(.05),room,.35);
  else if(q.y>.86&&q.y<1.2&&m1<.30&&q.x>.5&&q.x<3.9)room=vec3(.022,.025,.03);}
 // A blind is half down in one room out of four.
 float drop=r3<.26?tall*(.22+.42*r4):0.;room=mix(room,vec3(.40,.39,.36)*(.85+.15*fract(y*7.)),.93*step(tall-drop,y));
 // From far off a room is only its average.
 room=mix(room,vec3(.13,.14,.155),clamp((pxA-.25)/1.1,0.,.85));
 float post=max(strip(abs(fract(along/1.1+.5)-.5)*1.1,.022,pxA),strip(abs(fract(along/2.2+.5)-.5)*2.2,.045,pxA));post=mix(post,.075,clamp((pxA-.4)/.9,0.,1.));
 float rail=max(strip(abs(y-2.35),.022,pxU),max(strip(y,.07,pxU),strip(abs(y-tall),.05,pxU)));
 float panel=clamp((y-tall)/pxU+.5,0.,1.),pane=(1.-post)*(1.-rail)*(1.-panel);
 diffuseColor.rgb=mix(mix(vec3(.030,.036,.044),vec3(.020,.032,.055),panel),vec3(0.),pane);
`).replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(.42,.05,pane);')
 .replace('#include <metalnessmap_fragment>','float metalnessFactor=mix(.35,0.,pane);')
 .replace('#include <lights_physical_fragment>','#include <lights_physical_fragment>\nmaterial.specularColor=mix(material.specularColor,vec3(.135,.150,.160),pane);')
 .replace('#include <emissivemap_fragment>','{float graze=pow(1.-clamp(-dot(toward,out_),0.,1.),4.);totalEmissiveRadiance+=room*pane*.15*(1.-.85*graze);}')
   };
   return {m,H}
 }
 const skins=new Map([[3,facade(3)],[4,facade(4)],[5,facade(5)]]);
 function building(x0,z0,x1,z1,floors,side,path){
   const {m,H}=skins.get(floors),w=x1-x0,d=z1-z0,cx=(x0+x1)/2,cz=(z0+z1)/2,first=4.8,each=4.2;
   const skin=(pts)=>face(outer,pts,m,44,H);
   skin([[x0+.3,0,z0+.3],[x1-.3,0,z0+.3],[x1-.3,H,z0+.3],[x0+.3,H,z0+.3]]);
   skin([[x1-.3,0,z0+.3],[x1-.3,0,z1-.3],[x1-.3,H,z1-.3],[x1-.3,H,z0+.3]]);
   skin([[x1-.3,0,z1-.3],[x0+.3,0,z1-.3],[x0+.3,H,z1-.3],[x1-.3,H,z1-.3]]);
   skin([[x0+.3,0,z1-.3],[x0+.3,0,z0+.3],[x0+.3,H,z0+.3],[x0+.3,H,z1-.3]]);
   // Block piers at the corners, steel fins and floor bands give the glass depth.
   for(const [px,pz] of [[x0,z0],[x1-1.7,z0],[x0,z1-1.7],[x1-1.7,z1-1.7]])walls(outer,px,pz,px+1.7,pz+1.7,0,H+1.3,band);
   for(let f=0;f<floors;f++){
     const y=first+each*f-.5;
     box(outer,cx,y,z0+.2,w-3.4,.42,.22,band);box(outer,cx,y,z1-.2,w-3.4,.42,.22,band);
     box(outer,x0+.2,y,cz,.22,.42,d-3.4,band);box(outer,x1-.2,y,cz,.22,.42,d-3.4,band)
   }
   for(let z=z0+4.4;z<z1-2;z+=4.4)for(const x of [x0+.16,x1-.16])box(outer,x,H/2,z,.24,H,.2,steel);
   for(let x=x0+4.4;x<x1-2;x+=4.4)for(const z of [z0+.16,z1-.16])box(outer,x,H/2,z,.2,H,.24,steel);
   box(outer,cx,H+.06,cz,w-.3,.12,d-.3,roofing);box(outer,cx,H-.05,cz,w+.12,.08,d+.12,red);
   for(const [bx,bz,bw,bd] of [[cx,z0+.45,w-3.4,.3],[cx,z1-.45,w-3.4,.3],[x0+.45,cz,.3,d-3.4],[x1-.45,cz,.3,d-3.4]])box(outer,bx,H+.7,bz,bw,1.16,bd,band);
   box(outer,cx+2,H+1.5,cz-5,7,2.8,9,band);box(outer,cx+2,H+2.96,cz-5,7.3,.12,9.3,steel);
   for(const [ux,uz] of [[-6,8],[-6,13],[4,12]])box(outer,cx+ux,H+.75,cz+uz,2.6,1.2,1.9,concrete);
   for(let k=0;k<4;k++)box(outer,cx-6.5,H+.3,cz-14+k*3.4,2.2,.3,2.4,glassy);
   // Entrance canopy on the boulevard side.
   const ex=side>0?x1:x0;
   box(outer,ex+side*2.2,3.72,cz,4.6,.26,9.4,band);for(let k=0;k<22;k++)box(outer,ex+side*(.1+k*.2),3.572,cz,.186,.03,9.2,cedar);
   for(const dx of [1.1,3.1])for(const dz of [-3,0,3]){cyl(outer,ex+side*dx,3.555,cz+dz,.105,.105,.02,steel,12);cyl(outer,ex+side*dx,3.548,cz+dz,.082,.082,.02,warm,12)}
   box(outer,ex+side*4.38,3.72,cz,.06,.3,9.4,red);
   for(const dz of [-4.3,4.3])box(outer,ex+side*4.2,1.8,cz+dz,.16,3.6,.16,steel);
   box(outer,ex+side*.9,H*.5+1.4,cz-6.1,.5,H+2.8,.28,red);
   ribbon(outer,[[ex+side*.3,.05,cz],[path,.05,cz]],4,paving,2);
   for(const dz of [-3.7,3.7])bed(outer,Math.min(ex+side*.45,ex+side*1.85),cz+dz-1.5,Math.max(ex+side*.45,ex+side*1.85),cz+dz+1.5,side>0?0:1);
   block(outer,cx,cz,w,d);cast(outer,x0,z0,x1,z1,H+1.1)
 }
 for(const [z0,z1,f] of [[244,288,4],[298,342,5],[352,396,4]]){building(-6,z0,20,z1,f,1,32.6);building(72,z0,98,z1,f,-1,59.4)}
 // Four more stand along the ramp, so the campus runs unbroken from the circuit to the entrance.
 for(const [z0,z1,f,g] of [[118,160,4,3],[166,208,3,5]]){building(0,z0,26,z1,f,1,33.2);building(66,z0,92,z1,g,-1,58.8)}
 // Walks tie the buildings, the parking fields and the grandstand together.
 for(const [a,b] of [[[32.5,293],[-12,293]],[[32.5,347],[-12,347]],[[59.5,293],[104,293]],[[59.5,347],[104,347]],
   [[34.5,113],[34.5,200.4]],[[57.5,113],[57.5,200.4]],[[-1,114.4],[36,114.4]]])
   ribbon(outer,[[a[0],.045,a[1]],[b[0],.045,b[1]]],3,paving,3);

 // ---------- Parking fields behind the buildings ----------
 const paint=mat(0xdedcd3,.8,.02);
 for(const s of [-1,1]){
   const cx=AX+s*98,x0=cx-40,x1=cx+40,z0=252,deep=17.8,n=6,z1=z0+deep*n;
   box(lots,cx,.02,(z0+z1)/2,80,.04,z1-z0,tarmac(10,13.5));
   for(const [bx,bz,bw,bd] of [[cx-22.2,z0-.2,36.4,.4],[cx+22.2,z0-.2,36.4,.4],[cx,z1+.2,80.8,.4],[x0-.2,(z0+z1)/2,.4,z1-z0],[x1+.2,(z0+z1)/2,.4,z1-z0]])
     box(lots,bx,.09,bz,bw,.18,bd,kerb);
   for(let m=0;m<n;m++)for(const row of [z0+m*deep+2.7,z0+(m+1)*deep-2.7]){
     for(const half of [-1,1])for(let i=0;i<=13;i++){
       const x=cx+half*(3.9+i*2.7);
       box(lots,x,.045,row,.1,.012,5.4,paint)
     }
   }
   for(const half of [-1,1])for(let m=1;m<n;m+=2)pole(lots,cx+half*20.1,z0+m*deep,10,[[0,-1],[0,1]]);
   for(let k=0;k<10;k++)tree(AX+s*55,0,250+k*13,1.05+.3*rnd(),k%3===1?'white':undefined);
 }
 // The visitor drives off the boulevard into an actual car park, then takes a
 // separate signed service road to the training workshop and circuit. These are
 // connected surfaces, not independent strips that stop at a grass verge.
 const eastAccess=[[144,.071,266],[178,.071,266],[182,.071,262],[182,.071,156]];
 const westAccess=[[-52,.071,266],[-98,.071,266],[-100,.071,263]];
 const workshopDrive=[[182,.072,156],[195,.072,156],[207,.072,156]];
 const circuitRoad=[[182,.073,156],[184,.073,113],[164,.073,75],[143,.073,39],[126,.073,0],[112,.073,-37],[104,.073,-42],[96,.073,-42]];
 const stripRoad=[[-100,.064,263],[-103.5,.064,263]];
 const trailRoad=[[180,.064,305],[211,.064,305]];
 for(const [pts,width,material] of [
   [eastAccess,7,road.two],[westAccess,7,road.two],
   [workshopDrive,8.3,road.plain],[circuitRoad,7.2,road.edge],
   [stripRoad,7.2,road.edge],[trailRoad,6.2,road.edge]
 ])ribbon(lots,pts,width,material,11);
 // Short designated parking connectors and pedestrian access beside the shops.
 for(const [start,end] of [
   [[178,.083,266],[178,.083,299]],
   [[144,.083,305],[184,.083,305]],
   [[-52,.083,305],[-95,.083,305]]
 ])ribbon(lots,[start,end],5.4,road.plain,12);
 ribbon(lots,[[188,.092,181],[188,.092,226],[175,.092,252]],2.4,paving,2.4);
 ribbon(lots,[[-95,.092,255],[-95,.092,300]],2.4,paving,2.4);
 // Signs describe actual destinations and keep public parking separate from the circuit.
 const marker=(x,z,word,width=8,angle=0)=>{
   for(const dx of [-width*.48,width*.48])box(lots,x+dx,1.6,z,.14,3.2,.14,steel);
   box(lots,x,2.76,z,width,.7,.18,band);
   label(lots,word,x,2.76,z+.11,width-.4,.42,angle);
 };
 marker(181,243,'PARKING / WORKSHOP',11);
 marker(179,181,'WORKSHOP',7.4,-pi/2);
 marker(165,57,'TRACK ACCESS',8.2,-pi/2);
 marker(-99,256,'DRAG STRIP ACCESS',11);
 marker(196,305,'4x4 ACCESS',8);
 // The loading lane has no unexplained dead end: it terminates inside the
 // workshop, while a bypass continues toward a controlled circuit access.
 box(lots,110,1.45,-42,.26,2.9,.32,steel);
 box(lots,110,3.06,-42,.24,.28,10,band);
 label(lots,'CIRCUIT ENTRY',110.16,3.1,-42,7.8,.58,pi/2);

 // Lawn trees soften the ramps.
 for(const [x,z,f] of [[30.4,112,'white'],[61.6,112,'white'],[30.4,163,'pink'],[61.6,163,'pink'],[-30,60.5,'pink'],[-10,61,'white'],[12,60.5,'pink'],[30,61,'white']])tree(x,0,z,1+.3*rnd(),f);
 // Mown lawns in front of the buildings and beside the ramp.
 for(const [x,w,z0,z1] of [[26.25,12.5,236,400],[65.75,12.5,236,400],[33.25,14.5,113.5,206],[58.75,14.5,113.5,206]])ribbon(outer,[[x,-.03,z0],[x,-.03,z1]],w,green,7);
 // Two lakes: one beside the circuit, seen from the bridge and the lap, and a larger one west of the ramp.
 const lakes=[[134,96,14.6],[-60,164,23.5]];
 const water=new T.MeshStandardMaterial({color:0x1b2f30,roughness:.07,metalness:0,envMapIntensity:.8});water.name='Lake water';
 const bank=mat(0x66733f,.97,0);
 // Reeds stand in the shallows.
 const reed=(()=>{
   const map=texture(128,128,(c,w,h)=>{
     for(let i=0;i<26;i++){
       const x=8+rnd()*(w-16),top=6+rnd()*52,lean=(rnd()-.5)*22;
       c.strokeStyle=rnd()<.5?'#5f8a3a':'#476f33';c.lineWidth=1.6+rnd()*1.6;c.beginPath();c.moveTo(x,h);c.quadraticCurveTo(x+lean*.2,(h+top)/2,x+lean,top);c.stroke();
       if(rnd()<.3){c.fillStyle='#6b4a2c';c.beginPath();c.ellipse(x+lean,top+7,2.2,7,lean*.01,0,tau);c.fill()}
     }
   });
   const m=new T.MeshStandardMaterial({map,alphaTest:.5,side:T.DoubleSide,roughness:.9,metalness:0});m.name='Reeds';return m
 })();
 for(const [cx,cz,r0] of lakes){
   const shore=k=>{
     const sh=new T.Shape();
     for(let i=0;i<72;i++){
       const a=tau*i/72,r=k*r0*(1+.19*Math.sin(2*a+.6)+.12*Math.sin(3*a+2)+.07*Math.sin(5*a+1)),x=cx+1.2*r*Math.cos(a),z=cz+.95*r*Math.sin(a);
       i?sh.lineTo(x,-z):sh.moveTo(x,-z)
     }
     sh.closePath();return new T.ShapeGeometry(sh)
   };
   for(const [k,y,m] of [[1.05,-.034,bank],[1,-.02,water]]){const o=new T.Mesh(shore(k),m);o.rotation.x=-pi/2;o.position.y=y;outer.add(o)}
   for(let i=0;i<Math.round(r0*3.4);i++){
     const a=rnd()*tau,r=r0*(1+.19*Math.sin(2*a+.6)+.12*Math.sin(3*a+2)+.07*Math.sin(5*a+1))*(.93+.1*rnd());
     if(Math.sin(a*3+cx)>.35)continue;
     const x=cx+1.2*r*Math.cos(a),z=cz+.95*r*Math.sin(a),t=rnd()*pi,hgt=.8+.7*rnd();
     for(const q of [0,pi/2])mesh(outer,tuft,reed,x,-.03,z,t+q).scale.set(1.1,hgt,1)
   }
 }
 const dry=(x,z)=>lakes.every(([cx,cz,r0])=>Math.hypot((x-cx)/(1.2*r0*1.5),(z-cz)/(.95*r0*1.5))>1);
 // Groves fill the lawns between the circuit, the buildings and the hills.
 if(plant.grove){
   const spots=[];
   const scatter=(x0,z0,x1,z1,n)=>{
     for(let tries=0,made=0;made<n&&tries<n*30;tries++){
       const x=x0+rnd()*(x1-x0),z=z0+rnd()*(z1-z0);
       if(!dry(x,z)||spots.some(([a,b])=>Math.hypot(a-x,b-z)<9.5))continue;
       const f=rnd();
       spots.push([x,z]);plant.grove(x,0,z,1.05+.6*rnd(),f<.15?'white':f<.27?'pink':undefined);made++
     }
   };
   scatter(-104,122,-14,206,24);scatter(104,118,170,206,20);scatter(-100,372,-16,418,9);scatter(106,372,186,418,9);
   scatter(-118,226,-98,360,7);scatter(192,226,212,360,7);scatter(104,60,166,132,9)
 }

 // ---------- Where a visitor can walk ----------
 const serviceRoutes=[
   {pts:eastAccess,width:7,name:'Parking access'},
   {pts:westAccess,width:7,name:'Parking access'},
   {pts:workshopDrive,width:8.3,name:'Workshop driveway'},
   {pts:circuitRoad,width:7.2,name:'Circuit service road'},
   {pts:stripRoad,width:7.2,name:'Drag strip access'},
   {pts:trailRoad,width:6.2,name:'4x4 access'}
 ];
 const roadNear=(x,z)=>{
   for(const route of serviceRoutes){
     const pts=route.pts;
     for(let i=1;i<pts.length;i++){
       const a=pts[i-1],b=pts[i],dx=b[0]-a[0],dz=b[2]-a[2],len=dx*dx+dz*dz;
       const t=Math.max(0,Math.min(1,((x-a[0])*dx+(z-a[2])*dz)/(len||1)));
       if(Math.hypot(x-a[0]-dx*t,z-a[2]-dz*t)<=route.width/2)return route.name;
     }
   }
   return null
 };
 const zones=[
   [-42,66.45,38,75.55,(x)=>DECK*(x+42)/RUN,'Bridge ramp'],
   [38,65.95,51.05,79.6,()=>DECK,'Bridge over the race track'],
   [40.95,79.6,51.05,113.5,()=>DECK,'Bridge over the race track'],
   [40.95,113.5,51.05,193.5,(x,z)=>DECK*(193.5-z)/RUN,'Road to the outside world'],
   [22,193.5,70,END,()=>0,'Road to the outside world']
 ];
 function zone(x,z){for(const s of zones)if(x>=s[0]&&x<=s[2]&&z>=s[1]&&z<=s[3])return s;return null}
 function surface(x,z){const s=zone(x,z);return s?s[4](x,z):roadNear(x,z)?0:null}
 function name(x,z){const s=zone(x,z);return s?(s[4](x,z)===0&&z>386?'Main entrance':s[5]):roadNear(x,z)}
 return {surface,name,softShadows,bridgeView:[24,81.5,2.2,.13],bridge:[44.1,96.6,-.74,.02],entrance:[AX,447,0,.06],roots:[span,outer,lots,horizon]}
}
