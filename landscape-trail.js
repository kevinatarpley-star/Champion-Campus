// The 4x4 ground: about three acres of shaped earth south-east of the boulevard, with one loop trail through it.
// What is published is followed. Sources are listed in log/grounds.md, 2026-12-25.
//   Trail tread 8 to 9 ft for full-size four-wheel drives, 30 ft bends (USFS, Table 4-2).
//   Rock to 12 in, grades to 20 degrees, side slope to 20 degrees, water to 12 in: levels 5 and 6 of the
//   Colorado Association of 4 Wheel Drive Clubs scale. Water stays below the wheel hub (BLM).
//   Rock climb 40 to 50 ft long and 6 to 8 ft tall, moguls, a pole crossing, sand and mud (T1G training course).
//   Green circle, blue square and black diamond trail signs (American Trails).
export const TRAIL={x:250,z:293,w:37,l:86};
export function buildTrail(api){
 const {T,scene,box,cyl,mat,mesh,label,block,texture,shadow,plate,prop}=api,pi=Math.PI;
 const {x:CX,z:CZ,w:HW,l:HL}=TRAIL;
 const root=new T.Group();root.name='4x4 ground';root.userData.dynamic=true;scene.add(root);
 let seed=40414;const rnd=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
 const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),ease=(a,b,v)=>{const t=clamp((v-a)/(b-a));return t*t*(3-2*t)};
 // The loop, in metres from the middle of the ground. It starts and ends at the way in on the west side.
 const route=[[-29,12],[-22,2],[-20.5,-14],[-20,-32],[-13,-52],[1,-69],[16,-70],[17,-48],[16,-24],[18,-4],[20,16],[14,34],[5,48],[1,62],[-10,72],[-23,66],[-27,48],[-26,30]];
 const loop=new T.CatmullRomCurve3(route.map(([x,z])=>new T.Vector3(x,0,z)),true,'centripetal'),way=loop.getSpacedPoints(420);
 const near=(u,v)=>{let best=1e9,at=0;for(let i=0;i<way.length;i++){const d=(way[i].x-u)**2+(way[i].z-v)**2;if(d<best){best=d;at=i}}return [Math.sqrt(best),at]};
 // ---------- The shape of the ground ----------
 const HILL=[17,-47,8.1],brook=u=>47+3.4*Math.sin(u*.13+.4);
 // Alternating mounds make one wheel climb while the opposite one drops.
 const moguls=[];for(let i=0;i<9;i++)moguls.push([i%2?-19:-21,-29+i*3]);
 // The rock climb: 13.7 m long, 2.1 m up, then a short way down.
 const rockRise=(u,v)=>v<4||v>21.5?0:2.1*(v<17.7?(v-4)/13.7:1-ease(17.7,21.5,v))*(1-ease(1.9,4.6,Math.abs(u-30.5)));
 function height(x,z){
   const u=x-CX,v=z-CZ;if(Math.abs(u)>HW||Math.abs(v)>HL)return -.14;
   const rim=1-ease(.52,1,(u/HW)**4+(v/HL)**4);if(rim<=0)return -.14;
   let h=1.15+.34*Math.sin(u*.17+1)*Math.cos(v*.11)+.2*Math.sin(u*.31+v*.23)+.07*Math.sin(u*.9+2)*Math.sin(v*.8);
   // The hill: 20 degrees on the way up and down, steeper where nobody drives.
   const du=u-HILL[0],dv=v-HILL[1],d=Math.hypot(du*1.12,dv),slope=.364+.05*Math.sin(Math.atan2(du,dv)*3);
   const cone=HILL[2]+1.4-d*slope;h+=Math.max(0,cone>HILL[2]-.9?HILL[2]-.9+.9*(1-Math.exp(-(cone-HILL[2]+.9)/.9)):cone>1?cone:Math.exp(cone-1)*(cone>-3?1:0));
   // A long bank on the west side carries the side slope.
   h+=1.9*Math.exp(-((u+31)**2)/34)*ease(-62,-40,v)*(1-ease(-22,-6,v));
   for(const [a,b] of moguls){const q=((u-a)/.95)**2+((v-b)/1.1)**2;if(q<6)h+=.62*Math.exp(-q)}
   h+=rockRise(u,v);
   // The brook cuts a shallow bed from one side to the other.
   const across=Math.abs(v-brook(u)),bed=.28+.05*Math.sin(u*.8);if(across<7.5)h=bed+(h-bed)*ease(1.7,7.5,across);
   return -.14+(h+.14)*rim
 }
 // ---------- Pictures: red Piedmont clay, washed sand, mud ----------
 const speck=(c,w,h,n,tones,a,b)=>{for(let i=0;i<n;i++){const s=a+rnd()*(b-a);c.fillStyle=tones[Math.floor(rnd()*tones.length)];c.beginPath();c.ellipse(rnd()*w,rnd()*h,s,s*(.6+.4*rnd()),rnd()*3,0,7);c.fill()}};
 const cloud=(c,w,h,n,tones,r0,r1)=>{for(let i=0;i<n;i++){const x=rnd()*w,y=rnd()*h,r=r0+rnd()*(r1-r0),k=tones[Math.floor(rnd()*tones.length)];for(const ox of [-w,0,w])for(const oy of [-h,0,h]){if(x+ox+r<0||x+ox-r>w||y+oy+r<0||y+oy-r>h)continue;const g=c.createRadialGradient(x+ox,y+oy,0,x+ox,y+oy,r);g.addColorStop(0,k);g.addColorStop(1,k.replace(/[\d.]+\)$/,'0)'));c.fillStyle=g;c.fillRect(x+ox-r,y+oy-r,2*r,2*r)}}};
 const wrap=t=>{t.wrapS=t.wrapT=T.RepeatWrapping;return t};
 // The clay is a scan of a stony track, dyed (mats/scans/clay.webp, render/bake-clay.py). The drawing stands in till it is here.
 const clay=wrap(api.picture('scans/clay.webp',1024,1024,(c,w,h)=>{
   c.fillStyle='#8d563b';c.fillRect(0,0,w,h);
   cloud(c,w,h,90,['rgba(70,36,22,.20)','rgba(196,132,92,.18)','rgba(120,66,42,.2)'],30,150);
   speck(c,w,h,16000,['rgba(66,36,24,.5)','rgba(186,124,88,.5)','rgba(120,70,46,.6)','rgba(214,166,130,.35)'],.6,2.1);
   speck(c,w,h,420,['#7b7067','#a3968a','#8c7a6c','#5f534b'],1.8,6.2);
   for(let i=0;i<70;i++){let x=rnd()*w,y=rnd()*h;c.strokeStyle='rgba(52,28,18,.32)';c.lineWidth=.8+rnd();c.beginPath();c.moveTo(x,y);for(let j=0;j<6;j++)c.lineTo(x+=(rnd()-.5)*26,y+=(rnd()-.5)*26);c.stroke()}
 }));
 const beach=wrap(texture(512,512,(c,w,h)=>{c.fillStyle='#cbb084';c.fillRect(0,0,w,h);cloud(c,w,h,40,['rgba(150,116,70,.16)','rgba(246,228,190,.2)'],20,110);speck(c,w,h,9000,['rgba(120,90,50,.34)','rgba(255,244,214,.4)'],.5,1.3)}));
 // Where each kind of ground lies: red channel clay, green sand, blue wet. One pixel is 17 cm.
 const MW=512,MH=1024,px=(u,v)=>[(u+HW)/(2*HW)*MW,(v+HL)/(2*HL)*MH],per=MW/(2*HW);
 const where=texture(MW,MH,(c,w,h)=>{
   c.fillStyle='#000';c.fillRect(0,0,w,h);c.globalCompositeOperation='lighter';
   const dab=(u,v,r,col)=>{const [x,y]=px(u,v),q=r*per,g=c.createRadialGradient(x,y,0,x,y,q);g.addColorStop(0,'rgba('+col+',1)');g.addColorStop(.55,'rgba('+col+',.8)');g.addColorStop(1,'rgba('+col+',0)');c.fillStyle=g;c.fillRect(x-q,y-q,2*q,2*q)};
   c.globalCompositeOperation='lighten';
   // Tread 2.6 m wide, worn wider on bends and at the obstacles.
   way.forEach((p,i)=>dab(p.x+.3*Math.sin(i*.21),p.z,2.05+.45*Math.sin(i*.13)+.3*rnd(),'255,0,0'));
   for(let k=0;k<=10;k++)dab(-HW+.8*k,12,2.3,'255,0,0');
   for(let i=0;i<9;i++)dab(-20,-29+i*3,3.1,'255,0,0');
   for(let k=0;k<14;k++)dab(HILL[0]+rnd()*5-2.5,HILL[1]+rnd()*6-3,2.4,'235,0,0');
   for(let k=0;k<26;k++)dab(18.5+rnd()*5-2.5,-4+rnd()*22,2.5,'235,0,0');
   for(let k=0;k<20;k++)dab(30.5+rnd()*3-1.5,3+rnd()*18,2.4,'225,0,0');
   for(let u=-HW;u<=HW;u+=1)dab(u,brook(u),3.1,'205,0,120');
   for(let k=0;k<34;k++)dab(-19+rnd()*11,67+rnd()*7-3,2.6,'0,255,0');
   for(let k=0;k<13;k++)dab(-14.5+rnd()*4-2,-49+rnd()*5-2.5,1.6,'255,0,235');
   // Two wheel tracks, 1.65 m apart, packed darker along the middle of the trail.
   c.globalCompositeOperation='lighter';
   for(const s of [-1,1])for(let pass=0;pass<4;pass++){c.beginPath();way.forEach((p,i)=>{const q=way[(i+1)%way.length],dx=q.x-p.x,dz=q.z-p.z,l=Math.hypot(dx,dz)||1,o=s*.82+(pass-1.5)*.13+.1*Math.sin(i*.09+pass),[x,y]=px(p.x-dz/l*o,p.z+dx/l*o);i?c.lineTo(x,y):c.moveTo(x,y)});c.closePath();c.strokeStyle='rgba(0,0,'+(30+pass*8)+',1)';c.lineWidth=1.5;c.stroke()}
 });
 where.colorSpace=T.NoColorSpace;where.anisotropy=4;
 // Shade on the ground, from the same sun as the sky: drawn as each tree, rock and sign is set down.
 const shade=texture(MW,MH,(c,w,h)=>{c.fillStyle='#fff';c.fillRect(0,0,w,h)});shade.colorSpace=T.NoColorSpace;
 const pen=shade.image.getContext('2d'),sun=api.sun||[-40,46,-24],SX=-sun[0]/sun[1],SZ=-sun[2]/sun[1];
 // A soft patch `r` wide whose middle stands `up` metres above the ground.
 const dark=(u,v,r,up,k)=>{const [x,y]=px(u+SX*up,v+SZ*up),q=r*per,g=pen.createRadialGradient(x,y,0,x,y,q);g.addColorStop(0,'rgba(0,0,0,'+k+')');g.addColorStop(.6,'rgba(0,0,0,'+k*.8+')');g.addColorStop(1,'rgba(0,0,0,0)');pen.fillStyle=g;pen.fillRect(x-q,y-q,2*q,2*q)};
 // The grass is the same turf as the rest of the valley, in the same place, so no seam shows.
 let turf=null;scene.traverse(o=>{if(!turf&&o.material?.name==='Spring turf')turf=o.material.map});
 const earth=new T.MeshStandardMaterial({map:turf||clay,roughness:.96,metalness:0});earth.name='4x4 earth';earth.userData.whole=true;
 const scale=turf?turf.repeat.x:1;
 if(turf)earth.onBeforeCompile=s=>{
   Object.assign(s.uniforms,{uClay:{value:clay},uSand:{value:beach},uWhere:{value:where},uShade:{value:shade}});
   if(api.lawn)Object.assign(s.uniforms,api.lawn.uniforms);
   s.fragmentShader='uniform sampler2D uClay,uSand,uWhere,uShade;float wetness=0.;vec2 tread=vec2(0.);\n'+(api.lawn?.glsl||'')+s.fragmentShader
     .replace('#include <map_fragment>',(api.lawn?'':'#include <map_fragment>')+`
     {vec2 g=vMapUv/${scale.toFixed(5)};vec2 q=vec2((g.x-${(CX-HW).toFixed(3)})/${(2*HW).toFixed(3)},1.-(-g.y-${(CZ-HL).toFixed(3)})/${(2*HL).toFixed(3)});
     vec3 k=texture2D(uWhere,q).rgb,a=texture2D(uClay,g*.62).rgb,b=texture2D(uClay,g.yx*.43+.37).rgb,c=texture2D(uSand,g*.33).rgb,w=vec3(.4,.5,.1);
     float far_=texture2D(uClay,g*.021).r/.262,way=smoothstep(.42,.58,texture2D(uClay,g.yx*.037+.2).r/.262*.5);vec3 soil=mix(a,b,way)*(.72+.28*far_);
     // Stones stand out of the clay by as much as they are lighter or darker than it.
     vec2 A=g*.62,B=g.yx*.43+.37;float t0=dot(mix(a,b,way),w);tread=vec2(t0-dot(mix(texture2D(uClay,A+vec2(.0014,0.)).rgb,texture2D(uClay,B+vec2(0.,.0014)).rgb,way),w),t0-dot(mix(texture2D(uClay,A+vec2(0.,.0014)).rgb,texture2D(uClay,B+vec2(.0014,0.)).rgb,way),w))*4.;
     float n=((texture2D(uClay,g*1.13).r+texture2D(uClay,g.yx*.31).r)/.524-1.)*.8,edge=smoothstep(.40,.56,k.r+n*.62),dune=smoothstep(.42,.58,k.g+n*.5);
     wetness=smoothstep(.30,.8,k.b)*max(edge,dune);tread*=edge*(1.-dune)*(1.-wetness);
     soil*=1.-.34*smoothstep(.06,.34,k.b);
     ${api.lawn?'diffuseColor.rgb=lawnAt(vec2(g.x,-g.y));':''}
     vec3 lean=diffuseColor.rgb*mix(vec3(1.),vec3(1.16,.98,.74),smoothstep(.02,.4,k.r)*.8);
     diffuseColor.rgb=mix(mix(lean,soil,edge),c,dune);diffuseColor.rgb*=(1.-.42*wetness)*mix(.42,1.,texture2D(uShade,q).r);}`)
     .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.22,wetness);')
     .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\nnormal=normalize(normal+(viewMatrix*vec4(clamp(tread.x,-.8,.8),0.,-clamp(tread.y,-.8,.8),0.)).xyz);')
     .replace('#include <lights_fragment_end>','#include <lights_fragment_end>\nreflectedLight.directSpecular*=mix(.12,1.,wetness);reflectedLight.indirectSpecular*=mix(.12,1.,wetness);')
 };
 earth.customProgramCacheKey=()=>'trail-earth-4';
 {
   const nx=HW*2,nz=HL*2,pos=[],uv=[],idx=[];
   for(let j=0;j<=nz;j++)for(let i=0;i<=nx;i++){const x=CX-HW+i,z=CZ-HL+j;pos.push(x,height(x,z),z);uv.push(x,-z)}
   for(let j=0;j<nz;j++)for(let i=0;i<nx;i++){const k=j*(nx+1)+i;if([k,k+1,k+nx+1,k+nx+2].every(n=>pos[n*3+1]<-.1))continue;(i+j)%2?idx.push(k,k+nx+1,k+1,k+1,k+nx+1,k+nx+2):idx.push(k,k+nx+1,k+nx+2,k,k+nx+2,k+1)}
   const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();
   const o=new T.Mesh(g,earth);o.receiveShadow=true;root.add(o)
 }
 // ---------- Water, 30 cm deep at the crossing ----------
 const ripple=wrap(texture(256,256,(c,w,h)=>{const im=c.createImageData(w,h),k=6.2832/w;for(let y=0;y<h;y++)for(let x=0;x<w;x++){const v=128+26*Math.sin(k*(3*x+2*y))+22*Math.sin(k*(5*y-2*x)+1)+16*Math.sin(k*(9*x+7*y)+2+1.4*Math.sin(k*3*y))+12*Math.sin(k*(13*y-11*x)+4),i=(y*w+x)*4;im.data[i]=im.data[i+1]=im.data[i+2]=v;im.data[i+3]=255}c.putImageData(im,0,0)}));ripple.colorSpace=T.NoColorSpace;
 const stream=new T.MeshStandardMaterial({color:0x3f3a28,roughness:.17,metalness:0,transparent:true,opacity:.66,bumpMap:ripple,bumpScale:.55,envMapIntensity:1.1});stream.name='Brook water';
 {
   const pos=[],uv=[],idx=[];let n=0;for(let u=-HW+4;u<=HW-3;u+=1.5){const v=brook(u);pos.push(CX+u,.56,CZ+v-4.7,CX+u,.56,CZ+v+4.7);uv.push(u/6.3,-.75,u/6.3,.75);if(n){const k=2*n-2;idx.push(k,k+1,k+2,k+2,k+1,k+3)}n++}
   const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();const o=new T.Mesh(g,stream);o.renderOrder=1;root.add(o)
 }
 // ---------- Rock ----------
 const grit=wrap(texture(512,512,(c,w,h)=>{c.fillStyle='#8b867d';c.fillRect(0,0,w,h);cloud(c,w,h,60,['rgba(58,56,52,.24)','rgba(208,202,190,.2)','rgba(126,88,62,.18)'],14,90);speck(c,w,h,7000,['rgba(40,38,36,.5)','rgba(222,218,208,.5)','rgba(120,112,100,.5)'],.5,1.7);for(let i=0;i<26;i++){let x=rnd()*w,y=rnd()*h;c.strokeStyle='rgba(38,36,33,.4)';c.lineWidth=.7+rnd()*1.3;c.beginPath();c.moveTo(x,y);for(let j=0;j<8;j++)c.lineTo(x+=(rnd()-.3)*30,y+=(rnd()-.5)*24);c.stroke()}}));
 const stone=new T.MeshStandardMaterial({map:grit,bumpMap:grit,bumpScale:2.2,roughness:.95,metalness:0});stone.name='Field stone';if(api.boulder&&typeof document!=='undefined'&&document.createElementNS){stone.bumpMap=null;api.boulder(stone)}
 const split=fine=>{
   // A ball cut by random planes: flat faces, blunt edges, as split rock lies in the Piedmont.
   const g=new T.IcosahedronGeometry(1,fine),p=g.getAttribute('position'),cuts=Array.from({length:11},()=>{const n=new T.Vector3(rnd()-.5,rnd()-.5,rnd()-.5).normalize();return [n,.56+rnd()*.3]}),q=new T.Vector3(),uv=g.getAttribute('uv');
   for(let i=0;i<p.count;i++){q.fromBufferAttribute(p,i);for(const [n,d] of cuts){const over=q.dot(n)-d;if(over>0)q.addScaledVector(n,-over*.93)}p.setXYZ(i,q.x,q.y*.72,q.z);const a=Math.abs(q.x),b=Math.abs(q.y),c=Math.abs(q.z);b>a&&b>c?uv.setXY(i,q.x*.5,q.z*.5):a>c?uv.setXY(i,q.z*.5,q.y*.5):uv.setXY(i,q.x*.5,q.y*.5)}
   // Corners share one normal where faces meet, so an edge catches the light like a worn one.
   g.computeVertexNormals();const n=g.getAttribute('normal'),sum=new Map(),key=i=>[p.getX(i),p.getY(i),p.getZ(i)].map(a=>Math.round(a*2e3)).join();
   for(let i=0;i<p.count;i++){const k=key(i),v=sum.get(k)||[0,0,0];v[0]+=n.getX(i);v[1]+=n.getY(i);v[2]+=n.getZ(i);sum.set(k,v)}
   for(let i=0;i<p.count;i++){const v=sum.get(key(i)),l=Math.hypot(...v)||1;n.setXYZ(i,v[0]/l,v[1]/l,v[2]/l)}
   return g
 };
 const shapes=[2,2,2,2].map(split),boulders=[7,7].map(split);
 // Set so that no more than `proud` metres stand above the ground.
 const rock=(u,v,r,proud)=>{dark(u,v,r*1.25,proud*.4,.5);const x=CX+u,z=CZ+v,g=r>.85?boulders[Math.floor(rnd()*2)]:shapes[Math.floor(rnd()*4)],o=mesh(root,g,stone,x,height(x,z)+proud-r*.5,z,rnd()*6.283);o.scale.set(r*(.85+.4*rnd()),r,r*(.85+.4*rnd()));o.rotation.set((rnd()-.5)*.35,rnd()*6.283,(rnd()-.5)*.35);return o};
 for(let i=0;i<135;i++)rock(18.8+(rnd()-.5)*7.4,-3+rnd()*20,.22+rnd()*.34,.08+rnd()*.2);
 for(let i=0;i<120;i++){const v=4.4+rnd()*13.6;rock(30.5+(rnd()-.5)*4.6,v,.3+rnd()*.46,.1+rnd()*.2)}
 for(let i=0;i<70;i++){const u=-HW+5+rnd()*(2*HW-9),s=rnd()<.5?-1:1;if(Math.abs(u-5.4)<3)continue;rock(u,brook(u)+s*(2.7+rnd()*1.7),.16+rnd()*.42,.08+rnd()*.24)}
 for(let i=0;i<46;i++){const a=rnd()*6.283,d=7+rnd()*12;const u=HILL[0]+Math.cos(a)*d,v=HILL[1]+Math.sin(a)*d;if(near(u,v)[0]<2.6||Math.abs(u)>HW-3)continue;rock(u,v,.2+rnd()*.6,.1+rnd()*.3)}
 for(const [u,v,r] of [[10.5,-4,1.05],[26.2,1,1.2],[-27,-1,.95],[9,40,.9],[24,33,1.15],[-6,-38,1.1]]){rock(u,v,r,r*.72);block(root,CX+u,CZ+v,r*1.7,r*1.7)}
 // ---------- Pole crossing: seven treated poles laid across the trail and pinned ----------
 const grain=texture(256,1024,(c,w,h)=>{c.fillStyle='#75634f';c.fillRect(0,0,w,h);for(let i=0;i<2600;i++){c.fillStyle=rnd()<.5?'rgba(40,30,22,.2)':'rgba(182,162,134,.18)';c.fillRect(rnd()*w,rnd()*h,.7+rnd()*1.6,30+rnd()*240)}for(let i=0;i<14;i++){const x=rnd()*w;c.fillStyle='rgba(24,17,12,.6)';c.fillRect(x,rnd()*h,1+rnd()*1.4,160+rnd()*520)}});
 const pole=new T.MeshStandardMaterial({map:grain,roughness:.95}),pin=mat(0x3a3f45,.5,.7);pole.name='Weathered pole';
 for(let i=0;i<7;i++){
   const v=22.4+i*1.15,at=near(20-(v-16)*.33,v)[1],p=way[at],q=way[(at+2)%way.length],turn=Math.atan2(q.x-p.x,q.z-p.z),x=CX+p.x,z=CZ+p.z,y=height(x,z);
   const o=cyl(root,x,y+.07,z,.14,.15,3.7,pole,14);o.rotation.set(0,turn,pi/2,'YXZ');
   for(const s of [-1,1])cyl(root,x+Math.cos(turn)*s*1.62,y+.13,z-Math.sin(turn)*s*1.62,.012,.012,.32,pin,6)
 }
 // ---------- Signs ----------
 const timber=new T.MeshStandardMaterial({map:grain,color:0xd8c4a6,roughness:.93});timber.name='Sign timber';
 const brown=mat(0x4a2f1d,.8,.02),green=new T.MeshBasicMaterial({color:0x2f8f46}),blue=new T.MeshBasicMaterial({color:0x2463b8}),black=new T.MeshBasicMaterial({color:0x101114}),pale=mat(0xeeeae0,.7);
 const round=new T.CircleGeometry(.105,28),flat=new T.PlaneGeometry(.18,.18);
 function marker(u,v,level,text,face){
   const x=CX+u,z=CZ+v,y=height(x,z),g=new T.Group();g.position.set(x,y,z);g.rotation.y=face;root.add(g);
   for(const s of [-1,1])box(g,s*.52,.72,0,.09,1.5,.09,timber);
   box(g,0,1.14,.02,1.42,.42,.045,brown);label(g,text,.13,1.14,.046,1.0,.13);
   box(g,-.55,1.14,.045,.25,.25,.008,pale);
   const m=level===0?mesh(g,round,green,-.55,1.14,.051):mesh(g,flat,level===1?blue:black,-.55,1.14,.051);if(level===2){m.rotation.z=pi/4;m.scale.setScalar(.9)}
   block(root,x,z,.9,.5);for(const s of [-.4,0,.4])dark(u+s*Math.cos(face),v-s*Math.sin(face),.42,1.1,.4)
 }
 marker(-24.6,2.5,0,'MOGULS',-.5);marker(-24,-31,1,'SIDE SLOPE',-.1);marker(-17.5,-55.5,1,'MUD',.2);marker(8.5,-73.5,2,'HILL CLIMB',-1.2);
 marker(13.2,-7.5,1,'ROCK GARDEN',pi-.5);marker(26.6,2.2,2,'ROCK CLIMB',pi-.2);marker(13.6,20.5,0,'POLE CROSSING',pi-.6);marker(10.9,40.4,1,'WATER CROSSING',pi-.6);marker(-5.5,66.4,0,'SAND',pi+1.2);
 // The board at the way in.
 {
   const x=CX-HW-3.6,z=CZ+6.2;
   for(const s of [-1,1])box(root,x,1.75,z+s*2.25,.26,3.6,.26,timber);
   box(root,x,2.35,z,.12,1.9,4.7,mat(0x0c1a33,.6,.1));box(root,x,3.36,z,.3,.14,5.1,timber);box(root,x,1.36,z,.13,.06,4.7,mat(0x800000,.5,.2));
   for(const s of [-1,1]){plate(root,x+s*.068,2.36,z-s*1.27,1.6,s*pi/2);label(root,'4x4 AREA',x+s*.068,2.36,z+s*.8,2.3,.48,s*pi/2)}
   block(root,x,z,.5,5)
 }
 // Split rail along the west side, open at the way in.
 for(const [a,b] of [[-52,2.2],[17.5,58]]){const n=Math.round((b-a)/2.9);for(let i=0;i<=n;i++){const z=CZ+a+(b-a)*i/n,x=CX-HW-1.6;box(root,x,.52,z,.13,1.12,.13,timber).rotation.y=rnd()*.2;if(i<n)for(const y of [.42,.86])box(root,x+(i%2?.05:-.05),y+(rnd()-.5)*.05,z+(b-a)/n/2,.08,.11,(b-a)/n+.28,timber)}block(root,CX-HW-1.6,CZ+(a+b)/2,.3,b-a)}
 // The road in from the east parking field.
 {
   const map=wrap(texture(512,512,(c,w,h)=>{c.fillStyle='#8f897e';c.fillRect(0,0,w,h);speck(c,w,h,9000,['#6d675e','#a9a295','#7f786c','#bdb6a8','#5d574f'],1,3.4);cloud(c,w,h,20,['rgba(120,72,46,.22)','rgba(60,56,50,.18)'],30,120)}));
   map.repeat.set(9.6,2);const gravel=new T.MeshStandardMaterial({map,roughness:1});gravel.name='Gravel road';box(root,CX-HW-13.6,-.01,CZ+12,30.6,.05,6.2,gravel)
 }
 // ---------- Trees and tufts ----------
 if(prop){
   const spots=[[-31,-58,'pine'],[-26,-72,'pine-2'],[-8,-80,'ash'],[29,-62,'pine'],[33,-38,'pine-2'],[31,-18,'ash'],[4,-14,'oak'],[-6,6,'ash'],[2,24,'pine'],[-9,38,'pine-2'],[31,34,'ash'],[29,58,'pine'],[16,72,'pine-2'],[-32,72,'pine']];
   for(const [u,v,k] of spots){const x=CX+u,z=CZ+v,s=.8+.45*rnd();prop(root,k,x,height(x,z)-.06,z,rnd()*6.283,s,'trail');block(root,x,z,.8,.8);const tall=/pine/.test(k);for(let i=0;i<9;i++)dark(u+(rnd()-.5)*2.6*s,v+(rnd()-.5)*2.6*s,(tall?1.5:2.1)*s,(tall?2+i*.9:3.4+rnd()*3)*s,.3);for(let i=0;i<5;i++)dark(u,v,.42,i*.7,.36)}
   // Real trees stand in front of the painted wood behind the ground.
   for(let i=0;i<17;i++){const a=-1.15+i*.145,x=CX+(HW+7+rnd()*5)*Math.cos(a)**.5,z=CZ+(HL+4)*Math.sin(a)*1.02;prop(root,i%4===1?'ash':i%2?'pine':'pine-2',x,-.05,z,rnd()*6.283,1+.6*rnd(),'trail')}
   for(let i=0;i<26;i++){const u=(rnd()-.5)*2*(HW-5),v=(rnd()-.5)*2*(HL-8);if(near(u,v)[0]<3.4||Math.abs(v-brook(u))<3)continue;const x=CX+u,z=CZ+v;dark(u,v,.9,.25,.45);prop(root,rnd()<.5?'bush':'bush-rich',x,height(x,z)-.03,z,rnd()*6.283,.7+.7*rnd(),'trail')}
 }
 // Long grass leans over the edge of the trail, where no wheel runs.
 {
   const blades=texture(256,128,(c,w,h)=>{for(let i=0;i<150;i++){const x=8+rnd()*(w-16),top=h*(.12+.5*rnd()+.3*Math.abs(x/w-.5)),lean=(rnd()-.5)*34,l=.6+.4*rnd();c.strokeStyle='rgb('+[104*l,150*l,58*l].map(Math.round).join(',')+')';c.lineWidth=1+rnd()*1.7;c.beginPath();c.moveTo(x,h);c.quadraticCurveTo(x+lean*.2,(h+top)/2,x+lean,top);c.stroke()}});
   // Both faces look up at the sky, so neither side of a tuft goes dark.
   const tuft=new T.BufferGeometry();tuft.setAttribute('position',new T.Float32BufferAttribute([-.5,0,0,.5,0,0,.5,.5,0,-.5,.5,0],3));tuft.setAttribute('uv',new T.Float32BufferAttribute([0,0,1,0,1,1,0,1],2));tuft.setAttribute('normal',new T.Float32BufferAttribute([0,1,0,0,1,0,0,1,0,0,1,0],3));tuft.setIndex([0,1,2,0,2,3,0,2,1,0,3,2]);
   // A real tuft is a clump of bent blades. The flat card is what the offline pictures count and replace with their own.
   const here=typeof document!=='undefined'&&document.createElementNS,clump=()=>{
     const v=[],col=[],ix=[];for(let j=0;j<46;j++){const a=rnd()*6.283,q=Math.sqrt(rnd())*.13,h=.34+.5*rnd()*(1.25-q*4),lean=(.15+.75*rnd())*h*.6,t=.0021+.0018*rnd(),dry=rnd()<.2,x=Math.cos(a)*q,z=Math.sin(a)*q,b=a+(rnd()-.5)*1.6,dx=Math.cos(b),dz=Math.sin(b),k=v.length/3;
       for(const [y,o,w,l] of [[0,0,1,.62],[.62,.34,.8,.98],[1,1,0,1.2]])for(const s of w?[-1,1]:[0]){v.push(x+dx*lean*o-dz*t*w*s,h*.5*y,z+dz*lean*o+dx*t*w*s);col.push(...(dry?[.34,.28,.13]:[.105,.165,.036]).map(c=>c*l*(.8+.4*((j*37%10)/10))))}
       ix.push(k,k+1,k+3,k,k+3,k+2,k+2,k+3,k+4)}
     const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.setAttribute('color',new T.Float32BufferAttribute(col,3));g.setAttribute('normal',new T.Float32BufferAttribute(v.map((_,i)=>i%3===1?1:0),3));g.setIndex(ix);return g},clumps=here?[clump(),clump(),clump()]:[tuft];
   const grass=here?new T.MeshStandardMaterial({vertexColors:true,roughness:.8,metalness:0,side:T.DoubleSide}):new T.MeshStandardMaterial({map:blades,alphaTest:.4,roughness:1});grass.name='Trail grass';
   for(let i=0;i<900;i++){
     const p=way[Math.floor(rnd()*way.length)],a=rnd()*6.283,d=1.75+rnd()*1.9,u=p.x+Math.cos(a)*d,v=p.z+Math.sin(a)*d;
     if(near(u,v)[0]<1.72||Math.abs(v-brook(u))<3.6||u>15&&u<33&&v>-5&&v<22||u<-12&&v>62)continue;
     const x=CX+u,z=CZ+v,y=height(x,z);if(y<.1)continue;const o=mesh(root,clumps[i%clumps.length],grass,x,y-.03,z,rnd()*3.14),k=here?.9+.8*rnd():1;o.scale.set(here?k:.6+.6*rnd(),here?k*(.7+.5*rnd()):.4+.55*rnd(),k)
   }
 }
 shade.needsUpdate=true;
 // ---------- Where a visitor can walk ----------
 const zones=[[57,291.4,104.3,294.6],[104,252,184.2,359],[184,CZ+8.6,CX-HW+.2,CZ+15.4]];
 const inside=(x,z)=>x>=CX-HW&&x<=CX+HW-1.5&&Math.abs(z-CZ)<=HL-2&&((x-CX)/HW)**4+((z-CZ)/HL)**4<.97&&(x>CX-HW+3||z>CZ+8&&z<CZ+16);
 const surface=(x,z)=>inside(x,z)?Math.max(0,height(x,z)):zones.some(s=>x>=s[0]&&x<=s[2]&&z>=s[1]&&z<=s[3])?0:null;
 return {surface,name:(x,z)=>surface(x,z)===null?null:'4x4 area',height,
   // For the offline renders, which cannot run the shader above.
   pictures:{where,shade,clay,sand:beach},view:[CX+HILL[0]-.6,CZ+HILL[1]+1.4,3.02,-.15],rocks:[CX+16.4,CZ-13.5,2.98,-.12],root,
   // Nothing here can be seen on foot from the Commons, so it is not drawn from there.
   shown:eye=>eye.y>14||Math.hypot(eye.x-CX,eye.z-CZ)<330}
}
