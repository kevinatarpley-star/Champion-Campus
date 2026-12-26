// A circular automotive salon. The four walking axes continue into the training halls.
export function buildCommons(api){
 const {T,scene,box,mesh,cyl,mat,block,glow,shadow,texture,label,prop}=api;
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
 walnut.color.setHex(0x95afc4); // Takes the red out of the drawn grain: real walnut is brown.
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
 paving.map.repeat.set(12,12);api.terrazzo?.(paving);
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
 // Recessed lounge, stepped edges, softly illuminated risers.
 const depths=[[-.59,6.5],[-.45,6.86],[-.30,7.18],[-.15,7.49],[0,7.82]];
 // The floor of the sunken lounge: honed slate, sealed, so lamps and sky lie on it.
 const slate=new T.MeshStandardMaterial({color:0x59636a,roughness:.24,metalness:0});slate.name='Lounge floor';
 cyl(scene,0,-.67,0,6.55,6.55,.16,slate,128);
 for(let i=1;i<depths.length;i++){
   const [y,r]=depths[i],ri=depths[i-1][1];
   ring(ri,r,y,slate);ring(ri,ri+.029,y+.004,brass);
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
 // Four seating groups round the tree: a leather sofa with two armchairs and two lounge chairs, and
 // a marble table. They are finished pieces (exhibits/props), so the seams, the folds and the worn
 // edges are real. Every seat faces the middle.
 const seat=(name,degrees,r,scale=1,twist=0)=>{const a=degrees*pi/180,x=r*Math.sin(a),z=r*Math.cos(a);prop(scene,name,x,-.59,z,Math.atan2(x,z)+twist,scale);return [x,z]};
 for(let i=0;i<4;i++){
   const q=45+90*i;
   shadow(scene,5.55*Math.sin(q*pi/180),5.55*Math.cos(q*pi/180),2.9,2.9,.5,-.585);
   seat('sofa',q,5.62,1.08);
   for(const side of [-1,1]){
     seat('armchair',q+side*19.2,5.55,1,-side*.10);
     seat('lounge-chair',q+side*31,5.35,.94,-side*.24);
   }
   const [x,z]=seat('coffee-table',q+17,4.32,.84);block(scene,x,z,1.12,1.12);shadow(scene,x,z,1.9,1.9,.5,-.585);
   seat('side-table',q-11.4,5.15,.62);
 }
 // The tree in the middle stands under the open eye of the dome, in a round stone bed with a
 // timber seat all the way round.
 cyl(scene,0,-.33,0,2.62,2.66,.52,granite,96);cyl(scene,0,-.075,0,2.34,2.34,.05,mat(0x2c231b,.98),72);
 ring(2.36,2.66,-.058,stone);
 for(let i=0;i<72;i++){const p=pivot(tau*i/72);box(p,0,-.085,2.86,.232,.045,.56,walnut)}
 for(let i=0;i<18;i++){const p=pivot(tau*(i+.5)/18);box(p,0,-.35,2.86,.05,.48,.42,steel)}
 belt(3.02,-.125,.012,led);shadow(scene,0,0,7.6,7.6,.6,-.584);
 prop(scene,'oak',0,-.12,0,.6,1);
 for(let i=0;i<7;i++){const a=i*tau/7+.3,r=1.25+.5*((i*37)%3)/2;prop(scene,'bush',r*Math.sin(a),-.08,r*Math.cos(a),i*1.9,.30+.05*(i%3))}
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
 const lettering=api.stamp(texture(2048,128,(c,w,h)=>{
   c.fillStyle='#0c1923';c.fillRect(0,0,w,h);
   c.fillStyle='white';c.font='bold 78px Arial, sans-serif';c.textBaseline='middle';c.textAlign='center';
   c.fillText('C H A M P I O N   U N I V E R S I T Y',w*.5,h*.525,w*.87);
 }),60,64,112);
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
 // Four planted islands where the display cars stood: a stone bed with a timber seat, a tree in new
 // leaf or in bloom, and a table with chairs on the shady side. No car is shown on the campus until
 // it is accurate to the real one (Kev, 2026-12-25).
 for(let i=0;i<4;i++){
   const p=pivot((i+.5)*pi/2),r=12.7;
   cyl(p,0,.22,r,1.62,1.66,.44,granite,64);cyl(p,0,.452,r,1.40,1.40,.03,mat(0x2c231b,.98),48);
   ring(1.40,1.66,.446,stone,0,tau,p,0,r);
   for(let k=0;k<44;k++){const a=tau*k/44,b=new T.Group();b.position.set(0,0,r);b.rotation.y=a;p.add(b);box(b,0,.445,1.84,.232,.045,.46,walnut);if(k%4===0)box(b,0,.21,1.84,.05,.42,.34,steel)}
   block(p,0,r,3.7,3.7);shadow(p,0,r,5.6,5.6,.6,.015);
   prop(p,i%2?'ash':'cherry',0,.44,r,i*1.3,i%2?.66:1.06);
   for(let k=0;k<4;k++){const a=k*pi/2+.7+i;prop(p,'bush',.86*Math.sin(a),.44,r+.86*Math.cos(a),k*2.1+i,.26+.04*(k%2))}
   for(const d of [-1,1]){prop(p,'terrace-set',d*3.05,.006,r+.35,d*.5+i*.4,1);block(p,d*3.05,r+.35,1.2,1.5);shadow(p,d*3.05,r+.35,2.0,2.3,.42,.015)}
 }
 const hero=new T.Group();
 return {hero,exhibits}
}
