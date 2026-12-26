// Ground level stays a clear-span eight-bay teaching garage. Vertical
// circulation uses a separate collision plan for each upper floor.
export function buildHQ(api){
 const {T,scene,box,cyl,mesh,mat,label,shadow,texture,prop,stamp}=api;
 const floors=[0,8.25,12.94,17.63],obstacles=floors.map(()=>[]),pi=Math.PI;
 const root=new T.Group();root.name='Champion House';root.userData.dynamic=true;scene.add(root);
 const navy=api.clad(mat(0x0c1923,.38,.4)),graphite=mat(0x192733,.33,.54),inox=mat(0xb6c3ce,.24,.81),copper=mat(0xb47c4c,.31,.62);
 const cream=mat(0xd6d1c4,.47,.14),stone=mat(0x767e80,.64),leather=mat(0x9a4827,.65),black=mat(0x171c22,.72),red=mat(0xba1726,.33,.35);
 const lamp=new T.MeshBasicMaterial({color:0xffdfa9}),led=new T.MeshBasicMaterial({color:0xfff5e6});
 const wood=api.salonFinishes.walnut;
 const clear=new T.MeshStandardMaterial({color:0x83bbce,opacity:.22,transparent:true,roughness:.12,metalness:.28,side:T.DoubleSide,depthWrite:false});
 const tint=clear.clone();tint.color.setHex(0x5d96b7);tint.opacity=.38;
 // Carpet tiles half a metre wide, laid quarter-turned: four of them in a picture one metre across.
 const fabric=new T.MeshStandardMaterial({roughness:.96,map:texture(1024,1024,(c,w,h)=>{
   let s=4127;const r=()=>((s=(Math.imul(s,1664525)+1013904223)>>>0)/4294967296),u=w/2;
   for(let j=0;j<2;j++)for(let i=0;i<2;i++){
     const turn=(i+j)%2,v=r()*10-5;c.save();c.beginPath();c.rect(i*u,j*u,u,u);c.clip();c.fillStyle='rgb('+[74+v,78+v,86+v].join(',')+')';c.fillRect(i*u,j*u,u,u);
     for(let k=0;k<5200;k++){const a=r(),x=i*u+r()*u,y=j*u+r()*u,l=8+r()*46,t=.8+r()*1.5;c.fillStyle=a<.46?'rgba(42,46,54,.42)':a<.9?'rgba(116,121,131,.34)':'rgba(172,175,180,.36)';turn?c.fillRect(x-l/2,y,l,t):c.fillRect(x,y-l/2,t,l)}
     c.strokeStyle='rgba(16,20,30,.55)';c.lineWidth=2;c.strokeRect(i*u,j*u,u,u);c.restore()
   }
 })});fabric.map.wrapS=fabric.map.wrapT=T.RepeatWrapping;fabric.map.repeat.set(47.8,19.77);
 // Acoustic panels under the slab, a third of the way from one light line to the next.
 const soffit=new T.MeshStandardMaterial({roughness:.92,map:texture(512,1024,(c,w,h)=>{
   c.fillStyle='#dedcd8';c.fillRect(0,0,w,h);let s=977;const r=()=>((s=(Math.imul(s,1664525)+1013904223)>>>0)/4294967296);
   for(let k=0;k<9000;k++){c.fillStyle=r()<.5?'rgba(255,255,255,.10)':'rgba(90,86,78,.09)';c.fillRect(r()*w,r()*h,1+r()*2,1+r()*2)}
   c.fillStyle='rgba(20,20,20,.13)';c.fillRect(0,0,9,h);c.fillRect(0,0,w,9);c.fillStyle='#17181a';c.fillRect(0,0,4,h);c.fillRect(0,0,w,4)
 })});soffit.map.wrapS=soffit.map.wrapT=T.RepeatWrapping;soffit.map.repeat.set(47.68/(4.15/3),8);soffit.map.offset.x=.5-(47.68/(4.15/3)/2)%1+.5;
 const plane=new T.PlaneGeometry();
 const pane=(p,x,y,z,w,h,a=0,m=clear)=>{const o=mesh(p,plane,m,x,y,z,a);o.scale.set(w,h,1);return o};
 const panel=mat(0x172c41,.3,.2);
 const block=(f,x,z,w,d)=>obstacles[f].push([x-w/2-.23,z-d/2-.23,x+w/2+.23,z+d/2+.23]);
 function beam(p,a,b,w,d,m){
  const v=new T.Vector3(...b).sub(new T.Vector3(...a));
  const o=box(p,(a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2,w,v.length(),d,m);
  o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),v.normalize());return o
 }
 // Radius corners on the cantilevered floor ribbons. Each profile is extruded once.
 function ribbon(y,w,d,r,h,m,z=-42.44){
   const s=new T.Shape(),a=w/2,b=d/2;
   s.moveTo(-a+r,-b);s.lineTo(a-r,-b);s.quadraticCurveTo(a,-b,a,-b+r);
   s.lineTo(a,b-r);s.quadraticCurveTo(a,b,a-r,b);
   s.lineTo(-a+r,b);s.quadraticCurveTo(-a,b,-a,b-r);
   s.lineTo(-a,-b+r);s.quadraticCurveTo(-a,-b,-a+r,-b);
   const o=mesh(root,new T.ExtrudeGeometry(s,{depth:h,bevelEnabled:false,curveSegments:8}),m,0,y,z);o.rotation.x=-pi/2;
 }
 // Seats, tables and plants are finished pieces with photographed surfaces (exhibits/props).
 const chair=(p,f,x,z,a)=>prop(p,'chair',x,0,z,a,1.02,'hq'+f);
 function plant(p,f,x,z,big=false){block(f,x,z,.71,.71);shadow(p,x,z,1.1,1.1,.5,.012);prop(p,big?'plant-low':'plant-tall',x,.009,z,x*1.7+z,big?1.35:1.42,'hq'+f)}
 function lounge(p,f,x,z){
   block(f,x,z,4.4,3.3);const zone='hq'+f;
   box(p,x,.022,z,4.89,.034,3.98,fabric);
   for(const d of [-1,1]){
    prop(p,'sofa',x,.039,z+d*1.32,d>0?0:pi,1.12,zone);
    prop(p,'lounge-chair',x+d*1.95,.039,z,d*pi/2-d*.18,1,zone);
    prop(p,'side-table',x+d*1.5,.039,z-d*1.42,.1,.62,zone)
   }
   prop(p,'coffee-table',x,.039,z,.4,.86,zone);prop(p,'plant-small',x+.16,.462,z-.12,1,1,zone);prop(p,'books',x-.22,.462,z+.1,.5,.62,zone);
   shadow(p,x,z,5.6,4.54,.58,.042);
 }
 // The wall screens carry Kev's own logo and his own line, nothing else.
 const display=new T.MeshBasicMaterial({map:stamp(texture(1024,440,(c,w,h)=>{
   const g=c.createRadialGradient(262,h/2,20,262,h/2,760);g.addColorStop(0,'#0a2a63');g.addColorStop(.55,'#021338');g.addColorStop(1,'#010a22');c.fillStyle=g;c.fillRect(0,0,w,h);
   c.fillStyle='#f1f2f4';c.font='bold 78px Georgia,"Times New Roman",serif';c.fillText('Raise',508,205,460);c.fillText('the Standard',508,292,470);
   c.fillStyle='#a40e22';c.fillRect(511,325,200,5)
 }),262,220,392)});
 function desk(p,f,x,z,board){
   const w=board?6.06:3.55,d=board?1.67:1.22;
   block(f,x,z,w+.32,board?3.3:2.87);
   for(const sign of [-1,1]){
    box(p,x+w*.354*sign,.36,z,.144,.719,d*.69,graphite);
    box(p,x+w*.354*sign,.124,z,.151,.042,d*.72,copper)
   }
   box(p,x,.751,z,w,.091,d,wood);
   box(p,x,.7,z,w-.073,.019,d-.051,copper);
   for(const sign of [-1,1])for(let j=0;j<(board?4:1);j++){
     const offset=board?(j-1.5)*1.31:0;
     chair(p,f,x+offset+.04*Math.sin(j*5+sign),z+sign*(d*.5+.20),(sign===1?0:pi)+.10*Math.sin(j*7+sign*3+x));
     box(p,x+offset,.809,z+sign*d*.335,.408,.018,.27,graphite);
     if(board)cyl(p,x+offset+.314,.86,z+sign*.482,.038,.034,.134,cream,12)
   }
   if(!board){
    box(p,x+.393,1.051,z,.079,.472,.083,inox);
    box(p,x+.393,1.245,z,1.05,.502,.056,black);
    pane(p,x+.393,1.245,z-.032,.994,.452,pi,display);
    prop(p,'books',x-.95,.797,z+.05,.3,.8,'hq'+f);prop(p,'plant-small',x+1.35,.797,z-.1,2,1,'hq'+f)
   }
   shadow(p,x,z,w*1.42,4.12,.54,.012);
   box(p,x,3.057,z,w*.891,.074,.114,graphite);
   box(p,x,3.011,z,w*.87,.027,.081,lamp);
   for(const b of [-1,1])box(p,x+w*.33*b,3.57,z,.009,1.004,.009,black)
 }
 for(const f of [1,2,3]){
   const y=floors[f];
   ribbon(y-.66,51.8,23.6,3.25,.154,graphite);
   ribbon(y-.512,51.73,23.54,3.22,.063,lamp);
   ribbon(y-.452,51.9,23.7,3.32,.389,navy);
   ribbon(y-.067,51.69,23.51,3.26,.067,inox);
   if(f===3)break;
   const p=new T.Group();root.add(p);p.position.y=y;
   box(p,0,-.022,-42.72,47.8,.062,19.77,fabric);
   box(p,0,4.029,-42.79,47.68,.073,19.908,soffit);
   // Curtain wall: separately glazed panels between deep thermal fins.
   for(const d of [-1,1]){
    const front=d===1,z=front?-32.81:-52.64;
    for(let i=-12;i<=12;i++){
     const x=1.96*i;
     box(p,x,2.02,z,.069,4.04,.163,graphite);
     if(i<12)pane(p,x+.98,2.033,z,1.923,4.024,0,tint);
     if(i<12&&front){
       const a=.37*Math.sin(i*.37+f);
       box(p,x,2.02,z+.147,.063,4.05,.42,i%3===0?copper:graphite,a);
     }
    }
    for(let j=0;j<=10;j++){
     box(p,d*23.52,2.02,-32.8-1.984*j,.182,4.04,.078,graphite);
     if(j<10)pane(p,d*23.52,2.03,-33.792-1.984*j,1.972,4.04,pi/2,tint)
    }
    for(const h of [.11,3.82])box(p,0,h,z,47.11,.128,.122,navy);
    for(let i=0;i<9;i++){
     box(p,d*(20.62+i*.331),2.02,-32.194,.109,4.041,.619,copper,d*.36)
    }
    // Expressed Y columns at the two-storey glass corners.
    for(const x of [16.45,5.92])for(const sign of [-1,1]){
     beam(p,[x*d,0,-32.29],[x*d+sign*2.02,4.06,-32.29],.261,.389,cream);
     beam(p,[x*d,0,-32.08],[x*d+sign*2.02,4.06,-32.08],.031,.023,graphite)
    }
    if(d===1)for(let j=0;j<5;j++)box(p,0,3.984,-31.069-.33*j,46.1,.092,.194,wood)
   }
   for(let i=-5;i<=5;i++){
    const x=i*4.15;
    box(p,x,3.94,-42.553,.108,.058,17.86,lamp);
    box(p,x+.145,3.93,-42.553,.028,.085,17.86,graphite);
   }
   // Private glass suites bookend a reception space and central boardroom.
   for(const d of [-1,1]){
     const x=d*8.36;
     for(const [z,len] of [[-36.826,8.013],[-49.086,7.12]]){
       pane(p,x,2,z,len,4,pi/2);block(f,x,z,.08,len);
       for(const h of [.079,1.048,3.91])box(p,x,h,z,.068,h===1.048?.025:.125,len,graphite);
       for(let j=-2;j<=2;j++)box(p,x,2,z+j*len/4,.112,4.037,.061,navy)
     }
     box(p,d*15.98,1.977,-52.29,15.127,3.964,.397,wood);
     block(f,d*15.98,-52.29,15.127,.397);
     for(let j=-12;j<=12;j++)box(p,d*16+j*.57,2,-52.053,.066,3.983,.073,navy);
     box(p,d*16,1.94,-51.917,5.02,2.187,.177,black);
     pane(p,d*16,1.94,-51.812,4.91,2.102,0,display);
     desk(p,f,d*16,-47.32,f===1);lounge(p,f,d*15.71,-37.754);
     plant(p,f,d*21.84,-34.62);plant(p,f,d*9.637,-39.4);plant(p,f,d*21.445,-50.859,true);prop(p,'cabinet',d*11.9,.009,-51.72,0,1,'hq'+f);prop(p,'plant-low',d*11.2,.689,-51.72,2,.7,'hq'+f);prop(p,'books',d*12.5,.689,-51.72,0,.9,'hq'+f);
     box(p,d*22.938,.429,-42.133,.82,.85,6.2,navy);
     box(p,d*22.938,.875,-42.133,.861,.043,6.253,cream);
     block(f,d*22.938,-42.133,.87,6.253);
   }
   desk(p,f,0,-38.868,true);
   box(p,0,1.989,-49.74,11.82,3.999,4.75,navy);block(f,0,-49.74,11.82,4.75);
   for(let d of [-1,1]){
     box(p,d*1.689,1.397,-47.322,2.588,2.87,.234,black);
     for(let j of [-1,1])box(p,d*1.689+j*.579,1.362,-47.161,1.15,2.724,.12,inox);
     box(p,d*1.689,2.858,-47.191,2.477,.049,.217,lamp);
     plant(p,f,d*6.56,-45.376)
   }
   label(p,f===1?'02    /    SHOP OWNER TRAINING':'03    /    EXECUTIVE',0,3.412,-47.289,f===1?9.6:6.381,.408);
   box(p,0,.788,-44.576,6.54,1.509,.784,wood);block(f,0,-44.576,6.54,.784);
   box(p,0,1.561,-44.576,6.68,.047,.862,cream);
   box(p,0,.183,-44.159,6.429,.036,.043,lamp);
   label(p,'CHAMPION',0,.936,-44.161,3.91,.405)
 }
 // The subject taught on the first office floor reads from the Commons.
 box(root,0,11.3,-30.95,19.4,1.5,.12,navy);box(root,0,10.62,-30.88,17.2,.07,.03,red);
 label(root,'SHOP OWNER TRAINING',0,11.38,-30.88,16.2,1.15);
 // Roof parapets, safety glass and a raised circular roof pad.
 for(const d of [-1,1]){
   const z=-42.39+10.732*d;
   pane(root,0,18.17,z,46.444,1.084,0);
   pane(root,24.35*d,18.17,-42.39,19.21,1.084,pi/2);
   box(root,0,18.752,z,46.51,.057,.055,graphite);
   box(root,24.35*d,18.752,-42.39,.055,.057,19.255,graphite);
   for(let i=-8;i<=8;i++)box(root,2.9*i,18.177,z,.045,1.128,.045,inox);
   for(let i=-3;i<=3;i++)box(root,24.35*d,18.177,-42.39+i*3.19,.045,1.128,.045,inox)
 }
 // A poured concrete deck, cut into bays that line up with the posts of the rail.
 {
  const pour=new T.MeshStandardMaterial({map:api.picture('scans/concrete.jpg',1024,512,(c,w,h)=>{c.fillStyle='#8e8d89';c.fillRect(0,0,w,h)}),color:0xd9d6cf,roughness:.82}),cut=mat(0x34373a,.9,0);
  pour.name='Roof deck';pour.userData.flat=true;pour.map.wrapS=pour.map.wrapT=T.RepeatWrapping;pour.map.repeat.set(47.02/7,21.203/3.5);
  box(root,0,17.63,-42.39,47.02,.031,21.203,pour);
  for(let i=-8;i<=8;i++)box(root,2.9*i,17.6455,-42.39,.012,.002,21.2,cut);
  for(let i=-3;i<=3;i++)box(root,0,17.6455,-42.39+3.19*i,47.02,.002,.012,cut);
 }
 box(root,16.87,19.132,-49.297,8.4,3.032,5.603,navy);
 box(root,16.87,20.679,-49.297,8.789,.164,5.897,graphite);block(3,16.87,-49.297,8.4,5.603);
 for(let i=-1;i<=1;i++)box(root,16.87+i*1.201,18.981,-46.46,1.132,2.586,.075,inox);
 label(root,'ROOFTOP',16.87,20.381,-46.42,2.156,.304);
 // The landing pad, marked as the FAA asks (AC 150/5390-2D): a solid white line 12 in wide round the edge, a yellow
 // touchdown circle with an 18 in line, a white H 10 ft high and 6 ft 8 in wide, and green lights that stand no
 // more than 2 in high. No helicopter: an aircraft is there exactly as built or not at all (Kev).
 {
  const px=-5,pz=-40.5,r=8.63,sheet=(c,rough)=>{const m=mat(c,rough,0);m.userData.flat=true;return m},pitch=sheet(0x2b3036,.86),white=sheet(0xe9e8e2,.62),yellow=sheet(0xe2a90f,.6),orange=mat(0xe8520c,.9,0);orange.side=T.DoubleSide;
  const green=new T.MeshStandardMaterial({color:0x0f9a4a,roughness:.2,emissive:0x0a7a38,emissiveIntensity:.5}),y=17.895;
  const circle=(a,b,m,k)=>{mesh(root,new T.RingGeometry(a,b,112),m,px,y+.002*k,pz).rotation.x=-pi/2};
  cyl(root,px,17.762,pz,r-.03,r,.234,graphite,112);cyl(root,px,17.885,pz,r-.05,r-.03,.02,pitch,112);
  circle(8.06,8.365,white,1);circle(5.2,5.657,yellow,1);
  for(const d of [-1,1])box(root,px+d*.816,y,pz,.4,.006,3.05,white);box(root,px,y,pz,1.24,.006,.4,white);
  for(let i=0;i<16;i++){const a=(i+.5)*pi/8,x=px+8.47*Math.sin(a),z=pz+8.47*Math.cos(a);cyl(root,x,y+.006,z,.075,.085,.012,inox,20);cyl(root,x,y+.024,z,.045,.062,.026,green,20)}
  // The wind cone a landing pad has to have: 8 ft of orange cloth, 18 in across at the mouth, in a light breeze.
  // Its frame holds the first three eighths stiff (AC 150/5345-27F).
  const mx=20.2,mz=-51.2,top=23.25;cyl(root,mx,20.79,mz,.13,.15,.06,inox,20);cyl(root,mx,(20.8+top)/2,mz,.028,.038,top-20.8,inox,14);cyl(root,mx,top+.03,mz,.05,.05,.1,graphite,16);
  const way=2.38,P=[],U=[],I=[],n=22,m=20,ring=[];let cx=.1,cy=0,ang=-.09;
  for(let j=0;j<=n;j++){
   const u=j/n,rad=.229-.115*u;ring.push([cx,cy,ang,rad]);
   for(let i=0;i<=m;i++){const a=i/m*2*pi,fold=1+(.02+.09*u)*Math.sin(a*3+u*5)*u+.03*u*Math.sin(a*7-u*9),s=rad*fold,h=s*Math.cos(a)*(1-.12*u);P.push(cx-Math.sin(ang)*h,cy+Math.cos(ang)*h,s*Math.sin(a));U.push(i/m,u)}
   if(j<n){for(let i=0;i<m;i++){const q=j*(m+1)+i;I.push(q,q+1,q+m+1,q+1,q+m+2,q+m+1)}cx+=2.44/n*Math.cos(ang);cy+=2.44/n*Math.sin(ang);ang-=j<8?0:.062*(1-.45*u)}
  }
  const cloth=new T.BufferGeometry();cloth.setAttribute('position',new T.Float32BufferAttribute(P,3));cloth.setAttribute('uv',new T.Float32BufferAttribute(U,2));cloth.setIndex(I);cloth.computeVertexNormals();
  const vane=new T.Group();root.add(vane);vane.position.set(mx,top,mz);vane.rotation.y=way;mesh(vane,cloth,orange,0,0,0);
  const hoop=new T.TorusGeometry(1,.035,8,36);for(const j of [0,4,8]){const [x,h,a,rad]=ring[j],o=mesh(vane,hoop,inox,x,h,0);o.rotation.set(0,pi/2,0);o.rotation.order='ZYX';o.rotation.z=a;o.scale.setScalar(rad*1.01)}
  for(const d of [-1,1])beam(vane,[0,0,0],[ring[0][0],ring[0][1]+d*.2,d*.11],.012,.012,inox);
 }
 return {floors,obstacles};
}
