// Original light turbine helicopter. Rotor parked, nose along local +Z.
export function helicopter(api,deck){
 const {T,box,cyl,mat,label,mesh,shadow}=api,pi=Math.PI;
 const p=new T.Group();p.name='Champion One';deck.add(p);p.position.set(-5,17.904,-40.5);p.rotation.y=-.87;
 const navy=mat(0x0c1923,.19,.34),silver=mat(0xb6c3cc,.24,.81),iron=mat(0x222729,.4,.62),red=mat(0xd80c27,.22,.42),white=mat(0xf0f2ee,.23,.27);
 const glass=new T.MeshStandardMaterial({color:0x294451,roughness:.085,metalness:.62,side:T.DoubleSide});
 const light=new T.MeshBasicMaterial({color:0xfff3dd});
 const v=a=>new T.Vector3(...a);
 function tube(a,b,r,m,t=r){
   const d=v(b).sub(v(a)),c=v(a).lerp(v(b),.5);
   const o=cyl(p,c.x,c.y,c.z,t,r,d.length(),m,10);
   o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),d.normalize());
 }
 function shell(rows,finish){
   const n=32,arrays=new Map();
   for(let j=1;j<rows.length;j++)for(let i=0;i<n;i++){
     const m=typeof finish==='function'?finish(i,j):finish;
     if(!arrays.has(m))arrays.set(m,[]);
     const pt=([z,y,w,h],a)=>[w*Math.sin(a*pi/16),y+h*Math.cos(a*pi/16),z];
     const a=pt(rows[j-1],i),b=pt(rows[j-1],i+1),c=pt(rows[j],i+1),d=pt(rows[j],i);
     arrays.get(m).push(...a,...b,...c,...c,...d,...a)
   }
   for(const [m,data] of arrays){
     const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(data,3));
     const keys=new Map(),smooth=[],indices=[];
     for(let i=0;i<data.length;i+=3){
       const key=data.slice(i,i+3).map(n=>n.toFixed(5)).join();
       if(!keys.has(key)){keys.set(key,smooth.length/3);smooth.push(...data.slice(i,i+3))}
       indices.push(keys.get(key))
     }
     g.setAttribute('position',new T.Float32BufferAttribute(smooth,3));g.setIndex(indices);g.computeVertexNormals();
     const coat=m.clone();coat.side=T.DoubleSide;mesh(p,g,coat,0,0,0)
   }
 }
 const hull=[[-2.98,1.71,.04,.04],[-2.35,1.59,.47,.47],[-1.69,1.42,.734,.83],[-1.24,1.36,.904,1.015],[-.84,1.32,1,1.06],[-.14,1.32,1.06,1.074],[.08,1.32,1.066,1.074],[1.02,1.31,1.027,1.043],[1.18,1.3,1,1.018],[1.74,1.217,.875,.88],[2.18,1.075,.644,.65],[2.47,.993,.37,.365],[2.55,.961,.01,.01]];
 shell(hull,(i,j)=>{
   const k=Math.min(i,31-i);
   if((j===5||j===7)&&k>=4&&k<=8)return glass;
   if(j>=9&&j<12&&k<10)return glass;
   if(k===10||k===9&&j<9)return red;
   return k>10?white:navy
 });
 const edge=(r,k,f=1.01)=>[r[2]*Math.sin(k*pi/16)*f,r[1]+r[3]*Math.cos(k*pi/16)*f,r[0]];
 for(const d of [-1,1]){
   for(const j of [4,5,6,7,8])for(let k=3;k<12;k++)tube(edge(hull[j],d*k),edge(hull[j],d*(k+1)),.019,iron);
   for(const k of [4,9])for(let j=4;j<8;j++)tube(edge(hull[j],d*k),edge(hull[j+1],d*k),.018,navy);
   for(let j=8;j<11;j++)tube(edge(hull[j],d*5),edge(hull[j+1],d*5),.032,iron);
   for(const z of [.25,-.65])box(p,d*1.023,1.172,z,.047,.03,.202,silver);
   tube([d*1.147,.068,-1.9],[d*1.147,.068,1.81],.067,iron);
   tube([d*1.147,.068,1.81],[d*1.147,.245,2.235],.067,iron,.054);
   for(const z of [-1.084,1.02]){
     tube([d*.48,.5,z],[d*1.147,.081,z],.081,navy);
     box(p,d*1.14,.129,z,.149,.047,.345,iron);
   }
   tube([d*1.118,.42,-.806],[d*1.118,.42,.946],.039,silver);
   for(const z of [.92,-.78])tube([d*.78,.697,z],[d*1.118,.42,z],.034,silver);
   tube([d*.46,2.21,-1.13],[d*.47,2.53,-1.9],.172,silver,.192);
   tube([d*.47,2.526,-1.902],[d*.47,2.554,-1.95],.149,iron);
   label(p,'CHAMPION',d*.837,.788,-.409,1.243,.168,d*pi/2);
   for(let j=0;j<8;j++)box(p,d*.51,2.389,-.945+j*.079,.062,.239,.038,iron);
   box(p,d*.843,1.78,-5.458,1.412,.083,.475,navy,d*.125);
   box(p,d*1.551,1.823,-5.52,.038,.318,.492,red);
   shadow(p,d*1.15,0,.47,5.91,.78,.022);
 }
 for(let j=8;j<12;j++)tube(edge(hull[j],0),edge(hull[j+1],0),.028,navy);
 shell([[-1.943,2.11,.1,.06],[-1.382,2.298,.51,.274],[-.605,2.34,.612,.349],[.031,2.41,.511,.27],[.719,2.25,.04,.02]],navy);
 tube([0,1.412,-1.435],[0,2.142,-7.2],.501,navy,.134);
 tube([0,1.82,-4.88],[0,2.132,-7.15],.31,red,.146);
 tube([0,1.955,-6.11],[0,2.16,-7.34],.231,navy,.133);
 for(let i=0;i<3;i++)tube([0,2.008+i*.031,-6.353-i*.157],[0,2.02+i*.031,-6.43-i*.157],.223-i*.01,white);
 const fin=new T.Shape();fin.moveTo(-.31,-.65);fin.lineTo(.441,-.48);fin.lineTo(.67,.14);fin.lineTo(.298,.29);fin.lineTo(-.445,1.62);fin.lineTo(-.977,1.62);fin.closePath();
 const rudder=mesh(p,new T.ExtrudeGeometry(fin,{depth:.106,bevelEnabled:false}),navy,-.053,2.08,-7.04,-pi/2);
 tube([0,2.32,-7.05],[.37,2.32,-7.05],.115,silver);
 for(let i=0;i<4;i++){
   const a=.348+i*pi/2;
   box(p,.393,2.32+.507*Math.cos(a),-7.05+.507*Math.sin(a),.038,.923,.113,iron).rotation.x=a;
   box(p,.393,2.32+.967*Math.cos(a),-7.05+.967*Math.sin(a),.041,.146,.114,red).rotation.x=a;
 }
 box(p,0,3.705,-7.74,.127,.067,.477,red);
 for(const [y,r,h,m] of [[2.827,.119,.502,silver],[2.804,.31,.091,iron],[3.044,.368,.114,silver],[3.147,.24,.067,navy]])cyl(p,0,y,0,r,r,h,m,20);
 for(let i=0;i<4;i++){
   const a=.46+i*pi/2,s=Math.sin(a),c=Math.cos(a);
   tube([0,3.044,0],[.726*s,3.1,.726*c],.067,iron);
   tube([.174*c,2.76,-.174*s],[.521*s,3.07,.521*c],.024,silver);
   box(p,3.12*s,3.083,3.12*c,.255,.045,5.064,iron,a);
   box(p,5.66*s,3.083,5.66*c,.26,.046,.212,white,a);
   box(p,5.834*s,3.083,5.834*c,.261,.046,.141,red,a);
 }
 cyl(p,0,.685,2.356,.094,.093,.095,light,14).rotation.x=pi/2;
 shadow(p,0,0,5.1,8.24,.95,.018);
}
