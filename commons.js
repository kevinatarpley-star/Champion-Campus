// A circular automotive salon. The four walking axes continue into the training halls.
export function buildCommons(api){
 const {T,scene,box,mesh,cyl,mat,block,glow,shadow,texture,car,label}=api;
 const pi=Math.PI,tau=2*pi,navy=mat(0x0c1923,.38,.26),steel=mat(0x262f33,.34,.67),
 silver=mat(0xb0b7bc,.26,.86),brass=mat(0xc48a4a,.32,.64),cognac=mat(0x96522f,.6,.05),
 leather=mat(0x593023,.61,.09),stone=mat(0x3a4146,.43,.16),dark=mat(0x191d1e,.47,.22),
 red=mat(0xc41e2d,.31,.35),glass=new T.MeshStandardMaterial({color:0x7399ae,metalness:.31,roughness:.1,transparent:true,opacity:.26,side:T.DoubleSide,depthWrite:false}),
 led=new T.MeshBasicMaterial({color:0xffdfac,toneMapped:false}),white=new T.MeshBasicMaterial({color:0xfffbeb,toneMapped:false});
 // Grain, pores and seams in material space, shared by the café and gallery.
 let seed=215611;
 const random=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);
 function finish(w,h,draw,roughness,metalness=.03){
   const map=texture(w,h,draw);
   map.wrapS=map.wrapT=T.RepeatWrapping;
   return new T.MeshStandardMaterial({map,roughness,metalness});
 }
 function stipple(c,w,h,range){
   const im=c.getImageData(0,0,w,h),d=im.data;
   for(let i=0;i<d.length;i+=4){
     let t=(random()-.5)*range;
     d[i]+=t;d[i+1]+=t;d[i+2]+=t;
   }
   c.putImageData(im,0,0);
 }
 const walnut=finish(128,512,(c,w,h)=>{
   c.fillStyle='#995536';c.fillRect(0,0,w,h);
   for(let i=0;i<360;i++){
     const x=random()*w,y=random()*h,l=12+random()*350;
     c.strokeStyle=random()<.5?'#ffd0963d':'#2e130851';
     c.lineWidth=.4+1.8*random();c.beginPath();c.moveTo(x,y);
     c.quadraticCurveTo(x+8*Math.sin(x/13),y+l*.43,x+2*Math.cos(x/8),y+l);c.stroke();
   }
   stipple(c,w,h,17)
 },.43);
 const granite=finish(512,512,(c,w,h)=>{
   c.fillStyle='#39383a';c.fillRect(0,0,w,h);
   for(let j=0;j<17;j++){
     let x=random()*640-64,y=-50;
     c.strokeStyle=j%3===0?'#ddd8b72c':'#dce1dd14';
     c.lineWidth=.4+1.6*random();c.beginPath();c.moveTo(x,y);
     while(y<h){x+=6+random()*28-14;y+=4+random()*17;c.lineTo(x,y)}
     c.stroke();
   }
   for(let i=0;i<4500;i++){c.fillStyle=i%3?'#dedad128':'#1417146c';c.fillRect(w*random(),h*random(),random()*3,random()*2)}
   stipple(c,w,h,18);
 },.24,.15);
 const paving=finish(512,512,(c,w,h)=>{
   c.fillStyle='#9e998e';c.fillRect(0,0,w,h);
   for(let i=0;i<2500;i++){
     let x=w*random(),y=h*random(),r=1+random()*2;
     c.fillStyle=i%2?'#ede3cb42':'#48464636';c.beginPath();c.arc(x,y,r,0,tau);c.fill()
   }
   stipple(c,w,h,24)
 },.45,.05);
 paving.map.repeat.set(12,12);
 const benchLeather=finish(512,256,(c,w,h)=>{
   c.fillStyle='#a65832';c.fillRect(0,0,w,h);
   for(let j=0;j<6;j++){
     const x=w*j/6, g=c.createLinearGradient(x,0,x+w/6,0);
     g.addColorStop(0,'#452314');g.addColorStop(.035,'#78371d');g.addColorStop(.16,'#a85532');
     g.addColorStop(.52,'#ae5e3a');g.addColorStop(.86,'#a55734');g.addColorStop(1,'#73391f');
     c.fillStyle=g;c.fillRect(x,0,w/6+1,h);
   }
   c.strokeStyle='#572311';c.lineWidth=5;c.strokeRect(7,7,w-14,h-14);
   c.lineWidth=1.7;c.strokeStyle='#f1be8d';c.setLineDash([4,4]);c.strokeRect(13,13,w-26,h-26);
   stipple(c,w,h,22);
 },.54,.04);
 const smoothHide=finish(256,256,(c,w,h)=>{
   c.fillStyle='#6c3623';c.fillRect(0,0,w,h);stipple(c,w,h,24);
 },.54);
 api.salonFinishes={walnut,granite,smoothHide};
 const exhibits=[];
 function pivot(angle,x=0,z=0){let p=new T.Group();p.position.set(x,0,z);p.rotation.y=angle;scene.add(p);return p}
 const annuli=new Map();
 function ring(r1,r2,y,m,theta=0,angle=tau,parent=scene,x=0,z=0){
   let k=[r1,r2,angle].join(',');if(!annuli.has(k))annuli.set(k,new T.RingGeometry(r1,r2,Math.max(12,Math.ceil(144*angle/tau)),1,0,angle));
   let o=mesh(parent,annuli.get(k),m,x,y,z);o.rotation.order='YXZ';o.rotation.x=-pi/2;o.rotation.y=theta;return o
 }
 function belt(r,y,h,m,parent=scene,x=0,z=0,s=128){
   const k='b'+s;if(!annuli.has(k))annuli.set(k,new T.CylinderGeometry(1,1,1,s,1,true));
   const o=mesh(parent,annuli.get(k),m,x,y,z);o.scale.set(r,h,r);return o
 }
 function strut(p,a,b,w,d,m){
   let v=new T.Vector3(...a),u=new T.Vector3(...b),mid=v.clone().lerp(u,.5),dir=u.sub(v);
   let o=box(p,mid.x,mid.y,mid.z,w,dir.length(),d,m);
   o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),dir.normalize());return o
 }
 function segment(p,r,w,h,y,m,start,span){
   let key=['s',r,w,h,span].join(',');
   if(!annuli.has(key)){
    let path=new T.Shape();path.absarc(0,0,r+w/2,0,span);path.absarc(0,0,r-w/2,span,0,true);path.closePath();
    const geo=new T.ExtrudeGeometry(path,{depth:h,steps:1,curveSegments:8,bevelEnabled:true,bevelThickness:.019,bevelSize:.018,bevelSegments:2});
    geo.rotateX(-pi/2);annuli.set(key,geo)
   }
   return mesh(p,annuli.get(key),m,0,y,0,start)
 }
 // Bend a radius-edged, padded seat blank to the same arc as the bench.
 // The broad faces keep their own UVs so the stitched channels follow the curve.
 function cushion(r,w,h,angle,isBack){
   const len=r*angle, g=new T.BoxGeometry(len,h,w,12,4,4),v=g.attributes.position;
   const corner=.054,lim=new T.Vector3(len/2-corner,h/2-corner,w/2-corner),neg=lim.clone().negate();
   for(let k=0;k<v.count;k++){
     const pt=new T.Vector3().fromBufferAttribute(v,k),q=pt.clone().clamp(neg,lim);
     pt.sub(q).normalize().multiplyScalar(corner).add(q);
     const a=pt.x/r,f=1-(2*pt.x/len)**4;
     if(isBack&&pt.z<0)pt.z-=.024*f*(1-(2*pt.y/h)**2);
     if(!isBack&&pt.y>0)pt.y+=.028*f*(1-(2*pt.z/w)**2);
     const rr=r+pt.z+(isBack?.09*pt.y:0);
     v.setXYZ(k,rr*Math.cos(a),pt.y,-rr*Math.sin(a));
   }
   g.computeVertexNormals();return g;
 }
 const seat=cushion(5.689,.799,.165,(pi/2-.41)/7-.003,false);
 const back=cushion(6.044,.21,.461,(pi/2-.41)/7-.003,true);
 // Recessed lounge, stepped edges, softly illuminated risers.
 const depths=[[-.59,6.5],[-.45,6.86],[-.30,7.18],[-.15,7.49],[0,7.82]];
 cyl(scene,0,-.67,0,6.55,6.55,.16,stone,128);
 for(let i=1;i<depths.length;i++){
   const [y,r]=depths[i],ri=depths[i-1][1];
   ring(ri,r,y,stone);ring(ri,ri+.029,y+.004,brass);
   const inner=belt(ri,y-.078,.158,mat(0x222626));inner.material.side=T.DoubleSide;
   let under=belt(ri-.004,y-.029,.018,led);under.material.side=T.DoubleSide;
 }
 ring(7.82,8.10,.004,steel);ring(8.08,8.13,.006,brass);
 ring(8.13,16.90,.003,paving);
 for(let i=0;i<56;i++){
   let p=pivot(tau*i/56);box(p,0,.006,12.52,.017,.003,8.75,0x4b4845)
 }
 for(const r of [9.55,11,12.5,14,15.5,16.88])ring(r-.01,r+.01,.009,steel);
 ring(16.9,17.2,.009,navy);ring(16.96,17.015,.011,brass);
 for(let i=0;i<4;i++){
   let a=i*pi/2+.205,span=pi/2-.41;
   segment(scene,5.82,1.14,.215,-.55,leather,a,span);
   segment(scene,6.24,.245,.57,-.31,leather,a,span);
   segment(scene,5.76,.99,.05,-.58,led,a,span);
   segment(scene,6.373,.018,.014,.209,brass,a,span);
   segment(scene,6.378,.015,.018,-.243,brass,a,span);
   for(let j=0;j<2;j++){
     const side=a+j*span,ca=Math.cos(side),sa=Math.sin(side);
     box(scene,5.74*ca,-.152,-5.74*sa,.93,.26,.115,smoothHide,side);
     box(scene,5.74*ca,-.019,-5.74*sa,.9,.012,.112,brass,side);
     box(scene,5.74*ca,.016,-5.74*sa,.91,.055,.123,walnut,side);
   }
   for(let j=0;j<7;j++){
     let t=a+span*(j+.5)/7;
     mesh(scene,seat,benchLeather,0,-.249,0,t);
     mesh(scene,back,benchLeather,0,.067,0,t);
     let d=a+span*j/7;
     if(j>0)box(scene,6.369*Math.cos(d),-.018,-6.369*Math.sin(d),.012,.48,.009,dark,d);
   }
   for(let j=0;j<2;j++){
     let angle=a+span*(.276+.448*j),x=Math.cos(angle)*4.45,z=-Math.sin(angle)*4.45;
     cyl(scene,x,-.342,z,.055,.08,.49,brass);cyl(scene,x,-.114,z,.438,.438,.054,granite,36);
     cyl(scene,x,-.552,z,.296,.31,.06,steel);cyl(scene,x,-.139,z,.444,.431,.018,brass,36);
     shadow(scene,x,z,1.9,1.9,.47,-.585);block(scene,x,z,.55,.55)
     // Low brass reading lamps and a pair of leather coasters.
     const lx=x+Math.cos(angle)*.216,lz=z-Math.sin(angle)*.216;
     cyl(scene,lx,-.071,lz,.086,.1,.025,brass);
     cyl(scene,lx,.059,lz,.011,.016,.24,brass,10);
     cyl(scene,lx,.202,lz,.102,.137,.071,brass);
     cyl(scene,lx,.17,lz,.122,.123,.021,led);
     glow(scene,lx,.154,lz,.61,.31,0xffbb62,.26);
     for(const side of [-1,1]){
       const cx=x+side*Math.sin(angle)*.239,cz=z+side*Math.cos(angle)*.239;
       cyl(scene,cx,-.081,cz,.075,.075,.009,smoothHide,16);
       if(j===i%2&&side<0){
         cyl(scene,cx,-.035,cz,.045,.035,.087,white,20);
         cyl(scene,cx,.009,cz,.039,.039,.002,leather,20);
       }
     }
   }
 }
 // Central display platter and exact shadow on the turntable.
 cyl(scene,0,-.35,0,3.23,3.23,.48,navy,96);cyl(scene,0,-.105,0,3.15,3.15,.042,mat(0x65686b,.27,.39),96);
 for(const y of [-.17,-.506])belt(3.238,y,.026,led);
 ring(3.12,3.23,-.082,brass);ring(2.9,2.935,-.081,white);
 function tireContact(group,height,style){
   for(const side of [-1,1]) for(const axle of [-1,1]){
      const x=side*[.824,.845,.762,.835][style],z=axle*[1.356,1.404,1.279,1.432][style];
      shadow(group,x,z,.615,.903,.94,height)
   }
 }
 let hero=pivot(1.05);hero.userData.dynamic=true;
 car(hero,0,-.071,0,0,0,0xa70d1d);shadow(hero,0,0,3.84,6.65,.98,-.067);tireContact(hero,-.073,0);
 exhibits.push({x:0,z:0,variant:0,title:'Fastback',hero:true});
 // Radial skylight. Sloped glass petals sit between dark steel ribs.
 const roof=new T.CylinderGeometry(4.46,17.9,4.1,48,1,true);
 mesh(scene,roof,glass,0,10.15,0);
 for(let i=0;i<48;i++){
   const a=(i+.5)*tau/48,p=pivot(a);
   strut(p,[0,8.04,17.9],[0,12.19,4.43],i%4===1?.27:.094,i%4===1?.31:.13,navy);
   if(i%4===1){
     strut(p,[0,7.89,17.8],[0,12.04,4.41],.034,.034,led);
     for(const side of [-1,1])strut(p,[side*.128,7.925,17.8],[side*.128,12.075,4.41],.041,.085,steel);
     for(const r of [7.4,10.6,13.8]){
       const y=12.22-(r-4.45)*4.1/13.45;
       box(p,0,y-.15,r,.45,.077,.28,steel).rotation.x=.296;
       for(const side of [-1,1])cyl(p,side*.169,y-.20,r,.035,.035,.063,silver,6);
     }
   }
 }
 for(const radius of [4.45,7.4,10.6,13.8,17.91]){
   let y=12.24-(radius-4.45)*4.1/13.45;
   belt(radius,y,.15,steel);let o=ring(radius-.075,radius+.075,y-.05,steel);o.material.side=T.DoubleSide
 }
 cyl(scene,0,12.247,0,4.52,4.52,.17,glass,64);
 // Forked columns carry a deep, timber-lined canopy.
 const oak=[0x804823,0x8d572f,0x714329,0x966038].map(c=>mat(c,.54,.14));
 for(let i=0;i<12;i++){
   let p=pivot((i+.5)*tau/12);
   shadow(p,0,16.55,4,4,.68,.015);block(p,0,16.55,.61,.73);
   box(p,0,2.865,16.55,.51,5.73,.665,navy);
   box(p,0,.152,16.55,.72,.304,.85,steel);
   box(p,0,2.951,16.211,.047,5.18,.02,led);
   box(p,0,.312,16.55,.752,.04,.877,brass);
   box(p,0,4.23,16.19,.57,.64,.061,steel);
   box(p,0,4.23,16.15,.05,.54,.025,brass);
   for(const side of [-1,1]){
      for(const y of [4.016,4.43])cyl(p,side*.193,y,16.154,.045,.045,.04,silver,6).rotation.x=pi/2;
      box(p,side*.221,2.174,16.209,.043,3.67,.051,steel);
      strut(p,[0,4.08,16.55],[side*3.46,7.89,16.89],.33,.43,navy);
      strut(p,[side*.069,4.16,16.32],[side*3.47,7.87,16.648],.044,.025,brass)
   }
   strut(p,[0,4.75,16.55],[0,8.99,13.15],.285,.405,steel);
   for(let j=-2;j<=2;j++)box(p,j*.1,2.4,16.89,.073,4.35,.032,oak[(j+2)%4]);
 }
 belt(18,7.95,.61,navy);belt(18.014,7.653,.047,red);belt(17.93,8.29,.064,silver);
 for(let i=0;i<9;i++){
   let r=15.01+i*.338;const o=ring(r,r+.302,7.645,oak[i%4]);o.material.side=T.DoubleSide;
 }
 for(let r of [14.97,17.8])ring(r,r+.069,7.622,led);
 for(let i=0;i<4;i++){
   let p=pivot(i*pi/2);box(p,0,7.92,17.975,11.7,1.21,.34,navy);
   for(const side of [-1,1]){
     box(p,side*5.77,7.926,18.155,.033,1.13,.039,brass);
     box(p,side*4.45,8.143,17.63,.15,.124,1.6,steel);
   }
   box(p,0,8.56,17.93,11.95,.1,.63,steel);
   label(p,'CHAMPION UNIVERSITY',0,7.93,18.156,10.97,.82);
   box(p,0,7.273,17.98,11.7,.071,.356,red)
 }
 // Floating halo with outward-facing lettering and internal radial louvers.
 const lettering=texture(2048,128,(c,w,h)=>{
   c.fillStyle='#0c1923';c.fillRect(0,0,w,h);
   c.fillStyle='white';c.font='bold 78px Arial, sans-serif';c.textBaseline='middle';c.textAlign='center';
   c.fillText('C H A M P I O N   U N I V E R S I T Y',w*.5,h*.525,w*.87);
   c.fillStyle='#d52337';for(let i=0;i<3;i++){c.beginPath();let x=12+i*20;c.moveTo(x,88);c.lineTo(x+19,40);c.lineTo(x+32,40);c.lineTo(x+13,88);c.fill()}
 });
 lettering.wrapS=T.RepeatWrapping;lettering.repeat.x=4;lettering.offset.x=.5;
 const beltMaterial=new T.MeshBasicMaterial({map:lettering,toneMapped:false});
 belt(5.84,5.59,.79,beltMaterial);belt(5.81,5.59,.8,navy);navy.side=T.DoubleSide;
 for(const y of [5.16,6.02]){
   belt(5.846,y,.063,brass);ring(5.42,5.87,y-.01,navy);
   belt(5.878,y-.045,.035,led)
 }
 ring(5.45,5.78,5.111,led);belt(5.45,5.569,.86,steel);
 const innerType=lettering.clone();innerType.repeat.x=-4;innerType.offset.x=.5;innerType.needsUpdate=true;
 belt(5.31,5.57,.803,new T.MeshBasicMaterial({map:innerType,side:T.BackSide,toneMapped:false}));
 for(let i=0;i<24;i++){let p=pivot(tau*i/24);box(p,0,5.6,5.39,.08,.87,.11,brass);
   if(i%3===0)strut(p,[0,5.99,5.61],[0,11.46,6.60],.036,.036,steel)
 }
 // Four gallery islands. The outer ring now belongs to the food truck, simulators, electronics and tools in plaza.js.
 let shades=[0x3e959a,0xc34d31,0xabc4d5,0xebdcc4,0x24546f,0xe3af3f,0x753242,0x245442];
 for(let i=0;i<4;i++){
   const a=(i%4+.5)*pi/2,p=pivot(a),r=12.7,variant=(i+1)%4;
   cyl(p,0,.093,r,3.21,3.28,.165,navy,64);
   cyl(p,0,.191,r,3.16,3.2,.047,stone,64);belt(3.241,.121,.027,led,p,0,r,64);
   ring(3.04,3.085,.217,brass,0,tau,p,0,r);shadow(p,0,r,9,9,.66,.015);
   let q=new T.Group();q.position.set(0,.219,r);q.rotation.y=1.012+i*.43;p.add(q);
   car(q,0,0,0,0,variant,shades[i]);shadow(q,0,0,3.47,6.46,.9,.012);tireContact(q,.003,variant);
   let x=Math.sin(a)*r,z=Math.cos(a)*r;
   exhibits.push({x,z,variant,angle:a+q.rotation.y,title:['Fastback','Finned coupe','Roadster','Stepside pickup'][variant]});
   cyl(p,0,.559,r-2.924,.053,.073,.85,brass);
   let placard=box(p,0,.961,r-2.944,1.036,.396,.064,navy);placard.rotation.x=.39;
   const sign=label(p,exhibits.at(-1).title.toUpperCase(),0,.982,r-2.991,.884,.102,pi);sign.rotation.x=.39;
 }
 return {hero,exhibits}
}
