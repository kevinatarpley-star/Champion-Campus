// Social spaces on opposite sides of the circular gallery.
export function hangout(api){
 const {T,scene,box,mat,cyl,mesh,texture,label,shadow,block,glow}=api;
 const {walnut:wood,granite,smoothHide:leather}=api.salonFinishes||{
   walnut:mat(0x874828,.58,.08),granite:mat(0x343536,.31,.28),smoothHide:mat(0x733622,.68,.04)
 };
 const pi=Math.PI,navy=mat(0x0b1c29,.43,.22),brass=mat(0xb28148,.35,.68),
       chrome=mat(0xb3b5b9,.23,.86),dark=mat(0x131c24,.49,.35),
       white=mat(0xede6cf,.35,.05),red=mat(0xb51825,.32,.38),
       strip=new T.MeshBasicMaterial({color:0xffdaa0}),bean=mat(0x402011,.62,.03);
 const bar=new T.Group();scene.add(bar);bar.rotation.y=pi/2;bar.position.set(-13.29,0,3.47);
 block(bar,0,0,4.74,2.16);shadow(bar,0,0,7.2,4.9,.66,.017);
 box(bar,0,1.32,-.91,4.83,2.64,.25,navy);
 for(let j=-22;j<=22;j++)box(bar,j*.106,1.33,-.761,.061,2.64,.081,wood);
 box(bar,0,1.838,-.71,3.38,.474,.13,navy);
 for(const y of [1.607,2.071])box(bar,0,y,-.638,3.38,.014,.023,brass);
 label(bar,'P I T   L A N E    /    C O F F E E',0,1.846,-.632,2.975,.211);
 box(bar,0,2.68,.19,5.03,.136,2.54,navy);
 box(bar,0,2.604,1.362,5.01,.032,.073,strip);
 box(bar,0,2.699,1.47,5.03,.068,.04,brass);
 for(let n=0;n<12;n++)box(bar,0,2.59,-.967+n*.19,4.89,.043,.125,wood);
 for(const sign of [-1,1]){
   box(bar,sign*2.326,1.4,.95,.083,2.47,.096,brass);
   for(let j=0;j<2;j++){
     let y=1.42+j*.577;
     box(bar,sign*2.03,y,-.615,.582,.044,.334,navy);
     box(bar,sign*2.03,y-.019,-.442,.58,.022,.031,brass);
     box(bar,sign*2.03,y-.031,-.524,.481,.013,.04,strip);
     for(let k=0;k<3;k++){
       let x=sign*(1.842+k*.159),can=(k+j)%2?white:navy;
       cyl(bar,x,y+.125,-.554,.058,.058,.2,can);
       cyl(bar,x,y+.221,-.554,.061,.061,.02,brass);
       box(bar,x,y+.147,-.494,.065,.047,.004,can===white?navy:white);
       box(bar,x,y+.106,-.494,.058,.011,.003,red);
     }
   }
 }
 // Dark honed stone, solid timber ribs and a brass toe rail.
 box(bar,0,.526,.83,4.84,1.05,.75,navy);
 box(bar,0,1.091,.83,4.93,.084,.904,granite);
 box(bar,0,1.046,1.263,4.9,.012,.031,brass);
 for(let j=-23;j<=23;j++)box(bar,j*.099,.55,1.22,.047,.913,.054,wood);
 box(bar,0,.096,1.264,4.784,.018,.013,strip);
 cyl(bar,0,.255,1.406,.024,.024,4.593,brass,14).rotation.z=pi/2;
 for(const x of [-2.22,-1.11,0,1.11,2.22])cyl(bar,x,.255,1.325,.019,.019,.164,brass,10).rotation.x=pi/2;
 box(bar,0,.85,-.554,4.58,.18,.487,granite);
 // Three-group espresso machine. The cutaway below the fascia exposes the
 // dosing heads, portafilters, separate drip tray, steam wands and pressure dial.
 box(bar,-.86,1.19,-.606,.997,.481,.235,chrome);
 box(bar,-.86,1.19,-.48,.933,.443,.052,dark);
 box(bar,-.86,1.313,-.343,1.081,.23,.419,red);
 box(bar,-.86,1.432,-.347,1.104,.028,.458,chrome);
 box(bar,-.86,1.201,-.335,1.08,.025,.437,chrome);
 box(bar,-.86,.965,-.295,1.033,.047,.365,chrome);
 box(bar,-.86,.993,-.259,.987,.012,.274,dark);
 for(const s of [-1,1]){
   box(bar,-.86+s*.503,1.101,-.4,.05,.231,.287,chrome);
   cyl(bar,-.86+s*.464,1.091,-.171,.009,.009,.224,chrome,8).rotation.z=s*.26;
 }
 const cupLoop=new T.TorusGeometry(.024,.006,5,12);
 function cup(parent,x,y,z,m=white){
   cyl(parent,x,y+.046,z,.052,.038,.091,m);
   cyl(parent,x,y+.091,z,.046,.046,.002,bean);
   mesh(parent,cupLoop,m,x+.054,y+.052,z);
 }
 for(let j=0;j<3;j++){
   const x=-1.144+j*.235;
   cyl(bar,x,1.168,-.204,.049,.042,.077,chrome);
   cyl(bar,x,1.157,-.099,.014,.017,.156,dark,9).rotation.x=pi/2;
   cup(bar,x,.999,-.209);
   box(bar,x,1.31,-.132,.173,.075,.019,navy);
   for(let k=-1;k<=1;k++)cyl(bar,x+k*.046,1.312,-.117,.013,.013,.009,strip,9).rotation.x=pi/2;
 }
 cyl(bar,-.484,1.309,-.136,.08,.08,.032,chrome).rotation.x=pi/2;
 cyl(bar,-.484,1.309,-.116,.065,.065,.015,white).rotation.x=pi/2;
 box(bar,-.478,1.33,-.105,.007,.06,.009,dark).rotation.z=-.49;
 for(let k=0;k<6;k++)cup(bar,-1.272+.154*k,1.446,-.361,k%2?white:navy);
 // Almond-toned grinder with a full bean hopper and a dosing chute.
 cyl(bar,-.078,1.135,-.472,.098,.111,.382,chrome);
 cyl(bar,-.078,1.326,-.472,.121,.121,.042,dark);
 cyl(bar,-.078,1.426,-.472,.118,.061,.162,bean);
 cyl(bar,-.078,1.507,-.472,.122,.122,.023,brass);
 box(bar,-.078,1.223,-.344,.121,.14,.102,navy);
 cyl(bar,-.078,1.142,-.312,.036,.021,.081,brass);
 // Café menu in the available wall space. Real offering names, no fictitious prices.
 box(bar,.974,1.298,-.669,1.292,.46,.12,navy);
 for(const [i,drink] of ['ESPRESSO','FLAT WHITE','COLD BREW'].entries()){
   label(bar,drink,.97,1.43-.13*i,-.602,.49,.081);
 }
 for(let j=0;j<4;j++){
   const x=1.58+j*.18;
   cyl(bar,x,1.062,-.41,.068,.068,.245,j%2?white:navy);
   cyl(bar,x,1.183,-.41,.069,.069,.026,brass);
 }
 // Café cups carry the three diagonal stripes used on the campus signs.
 const sleeveMap=texture(256,64,(c,w,h)=>{
   c.fillStyle='#0c1923';c.fillRect(0,0,w,h);c.fillStyle='#e72939';
   for(let j=0;j<3;j++){
     const x=100+17*j;c.beginPath();c.moveTo(x,53);c.lineTo(x+16,11);c.lineTo(x+30,11);c.lineTo(x+14,53);c.fill();
   }
 });
 const sleeve=new T.MeshStandardMaterial({map:sleeveMap,roughness:.73});
 function takeaway(x,z){
   cyl(bar,x,1.199,z,.053,.039,.13,white);
   cyl(bar,x,1.2,z,.051,.045,.063,sleeve,28).rotation.y=pi;
   cyl(bar,x,1.266,z,.056,.056,.011,navy);
   cyl(bar,x,1.275,z,.049,.052,.014,dark);
   shadow(bar,x,z,.237,.204,.51,1.135);
 }
 const shade=new T.CylinderGeometry(.044,.203,.173,32,1,true);
 const cushion=new T.LatheGeometry([[0,0],[.205,0],[.237,.008],[.249,.024],[.251,.066],[.242,.102],[.213,.111],[.03,.123],[0,.123]].map(([x,y])=>new T.Vector2(x,y)),24);
 const footRing=new T.TorusGeometry(.181,.012,6,22);
 for(const x of [-1.61,-.54,.54,1.61]){
   cyl(bar,x,2.347,.782,.009,.009,.511,dark,8);
   cyl(bar,x,2.548,.782,.073,.073,.052,brass);
   cyl(bar,x,2.114,.782,.026,.046,.091,dark);
   mesh(bar,shade,brass,x,2.014,.782);
   cyl(bar,x,1.928,.782,.195,.195,.017,strip);
   cyl(bar,x,1.932,.782,.206,.208,.014,navy);
   glow(bar,x,1.899,.782,.634,.314,0xffc57a,.29);
   glow(bar,x,1.135,.881,.506,.105,0xffcd92,.12);
   cyl(bar,x,.368,1.808,.047,.071,.69,brass);cyl(bar,x,.062,1.808,.213,.26,.074,dark);
   mesh(bar,cushion,leather,x,.67,1.808);
   cyl(bar,x,.665,1.808,.246,.242,.027,brass);
   mesh(bar,footRing,brass,x,.311,1.808).rotation.x=pi/2;
   cyl(bar,x,.311,1.808,.013,.013,.354,brass,8).rotation.x=pi/2;
   shadow(bar,x,1.808,1.06,1.06,.49,.017);block(bar,x,1.808,.42,.42);
   takeaway(x,1);
 }
 // Small countertop register angled toward the operator.
 box(bar,1.993,1.149,.837,.273,.03,.192,navy);
 box(bar,1.993,1.225,.837,.084,.157,.067,chrome);
 box(bar,1.993,1.321,.855,.352,.247,.031,dark).rotation.x=-.254;
 box(bar,1.993,1.329,.873,.326,.218,.006,navy).rotation.x=-.254;
 label(bar,'CHAMPION',1.993,1.328,.884,.232,.038).rotation.x=-.254;
 // Inlaid billiards table and a dedicated bank of hanging shades.
 const pool=new T.Group();pool.rotation.y=-pi/2;pool.position.set(12.84,0,-3.5);scene.add(pool);
 block(pool,0,0,2.94,1.644);shadow(pool,0,0,5.48,3.684,.68,.017);
 const clothMap=texture(512,256,(c,w,h)=>{
   let s=382,d=c.createImageData(w,h);
   for(let i=0;i<w*h;i++){
     s=(Math.imul(s,1664525)+1013904223)>>>0;
     const v=(s/4294967296-.5)*19;d.data.set([10+v,93+v,76+v,255],i*4);
   }
   c.putImageData(d,0,0);
   c.strokeStyle='#001e1a70';c.lineWidth=3;c.strokeRect(19,19,w-38,h-38);
 });
 const felt=new T.MeshStandardMaterial({map:clothMap,roughness:1});
 box(pool,0,.551,0,2.83,.33,1.528,wood);
 box(pool,0,.402,0,2.86,.037,1.55,brass);
 box(pool,0,.729,0,2.952,.065,1.668,brass);
 box(pool,0,.771,0,2.927,.032,1.66,felt);
 const pocketLip=new T.TorusGeometry(.066,.008,6,20);
 const feltEdge=mat(0x135e4a,.91,.02);
 for(let s of [-1,1]){
   box(pool,0,.806,.776*s,2.942,.066,.121,leather);
   box(pool,1.403*s,.806,0,.126,.066,1.666,leather);
   box(pool,0,.564,s*.769,2.64,.24,.03,dark);
   box(pool,0,.564,s*.791,.694,.138,.016,brass);
   box(pool,0,.564,s*.803,.667,.114,.014,navy);
   label(pool,'CHAMPION',0,.564,s*.815,.445,.071,s>0?0:pi);
   box(pool,1.33*s,.806,0,.05,.038,1.337,feltEdge);
   for(let k=-3;k<=3;k++)if(k!==0)box(pool,k*.342,.842,.777*s,.018,.005,.018,white,pi/4);
   for(let k=-1;k<=1;k++)box(pool,1.404*s,.842,.364*k,.018,.005,.018,white,pi/4);
   for(let j of [-1,0,1]){
     cyl(pool,1.384*j,.84,.742*s,.066,.069,.009,dark);
     mesh(pool,pocketLip,brass,1.384*j,.844,.742*s).rotation.x=pi/2;
   }
   for(let m of [-1,1]){
     box(pool,.69*m,.803,.698*s,1.237,.044,.046,feltEdge);
     cyl(pool,1.16*m,.23,s*.594,.123,.075,.452,wood);
     cyl(pool,1.16*m,.067,s*.594,.108,.11,.109,brass);
     cyl(pool,1.16*m,.35,s*.594,.138,.138,.052,dark);
     cyl(pool,1.16*m,.334,s*.594,.143,.144,.016,brass);
   }
   cyl(pool,.77*s,5.017,0,.009,.009,5.274,dark,8);
 }
 // Numbered billiard balls share one UV atlas and one draw call.
 const colors=['#edb41e','#284fbe','#c92330','#56287d','#df6422','#177059','#83272b','#0c151c'];
 const billiardMap=texture(1024,512,(ctx,w,h)=>{
   ctx.fillStyle='#f3efdb';ctx.fillRect(0,0,w,h);
   for(let number=1;number<=15;number++){
     const x=number%4*256,y=Math.floor(number/4)*128;
     ctx.fillStyle=colors[(number-1)%8];
     if(number>8)ctx.fillRect(x,y+38,256,52);
     else ctx.fillRect(x,y,256,128);
     for(const u of [64,192]){
       ctx.fillStyle='#fff9e6';ctx.beginPath();ctx.arc(x+u,y+64,15,0,2*pi);ctx.fill();
       ctx.fillStyle='#152024';ctx.font='bold 19px Arial';ctx.textBaseline='middle';ctx.textAlign='center';
       ctx.fillText(String(number),x+u,y+65);
     }
   }
 });
 const positions=[],uvs=[],indices=[],normals=[];
 const ball=new T.SphereGeometry(.031,16,10);
 function addBall(num,x,z){
   const geo=ball.clone().rotateY(.56*Math.sin(num*1.7)).rotateX(-.57),base=positions.length/3;
   const {position,normal,uv}=geo.attributes;
   for(let i=0;i<position.count;i++){
     positions.push(position.getX(i)+x,position.getY(i)+.818,position.getZ(i)+z);
     normals.push(normal.getX(i),normal.getY(i),normal.getZ(i));
     uvs.push((num%4+.035+.93*uv.getX(i))/4,(3-Math.floor(num/4)+.023+.954*uv.getY(i))/4);
   }
   for(const i of geo.index.array)indices.push(base+i);
   shadow(pool,x,z,.113,.081,.71,.788);
 }
 const rack=[1,9,2,3,8,10,11,4,12,5,6,13,14,7,15];
 for(let n=0,j=0;n<5;n++)for(let k=0;k<=n;k++)addBall(rack[j++],.369+.055*n,(k-n/2)*.063);
 addBall(0,-.74,.12);
 const rackGeo=new T.BufferGeometry();
 rackGeo.setAttribute('position',new T.Float32BufferAttribute(positions,3));
 rackGeo.setAttribute('normal',new T.Float32BufferAttribute(normals,3));
 rackGeo.setAttribute('uv',new T.Float32BufferAttribute(uvs,2));rackGeo.setIndex(indices);
 mesh(pool,rackGeo,new T.MeshStandardMaterial({map:billiardMap,roughness:.18}),0,0,0);
 const cue=new T.Group();cue.position.set(-.338,.803,-.423);cue.rotation.y=.17;pool.add(cue);
 cyl(cue,.176,0,0,.012,.006,1.082,mat(0xdfc499,.42),10).rotation.z=pi/2;
 cyl(cue,-.548,0,0,.017,.012,.378,navy,10).rotation.z=pi/2;
 cyl(cue,-.365,0,0,.017,.017,.024,brass,10).rotation.z=pi/2;
 box(pool,.967,.855,.773,.035,.032,.035,mat(0x2d6599,.82),.2);
 box(pool,0,2.39,0,2.265,.082,.092,brass);
 for(let i=-1;i<=1;i++){
   const x=.772*i;
   cyl(pool,x,2.286,0,.036,.036,.186,brass,12);
   cyl(pool,x,2.197,0,.104,.261,.204,navy,24);
   cyl(pool,x,2.099,0,.261,.265,.021,brass,24);
   cyl(pool,x,2.083,0,.242,.242,.016,strip,24);
   glow(pool,x,2.042,0,.77,.41,0xffd294,.17);
 }
}
