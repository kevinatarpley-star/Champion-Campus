// Piedmont planting in spring: fresh leaf, cherry and dogwood in bloom. Geometry and foliage maps are seeded and generated once.
export function buildLandscape({T,scene,box,cyl,mat,mesh,block,texture,shadow,prop,picture,share={},wood:woods_=[],stonework,earth,woods:lumber}) {
  let seed = 403;
  const rnd=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
  const tau=Math.PI*2, V=(...v)=>new T.Vector3(...v);
  const bed=earth(), stone=stonework(0x9a978d), nosing=stonework(0xb8b4a8), rim=mat(0x17232a,.45,.3);
  const bronze=mat(0xa8703f,.45,.45), wood=lumber(0x8d6042,'Cedar',{worn:.6});
  const planter=new T.Group();planter.name='Gardens';scene.add(planter);
  // A cloud of small individual leaves with a ragged silhouette, for the belt of crowns on the ridge.
  const canopy=texture(256,256,(c,w,h)=>{
    for(let i=0;i<90;i++) {
      const a=rnd()*tau, r=Math.sqrt(rnd())*.4,
        x=w*(.5+Math.cos(a)*r),y=h*(.5+Math.sin(a)*r);
      for(let j=0;j<32;j++){
        const t=rnd()*tau,d=Math.sqrt(rnd())*27;
        const l=.55+.45*rnd();
        c.fillStyle='rgb('+Math.floor(161*l)+','+Math.floor(187*l)+','+Math.floor(96*l)+')';
        c.beginPath();c.ellipse(x+Math.sin(t)*d,y+Math.cos(t)*d,1+rnd()*3,2+rnd()*6,rnd()*tau,0,tau);c.fill();
      }
    }
  });
  canopy.anisotropy=1;
  // Fallen petals lie in a loose ring under each flowering tree, each as large as a petal: one dot is 9 mm.
  const litter=texture(1024,1024,(c,w,h)=>{
    for(let i=0;i<3720;i++)rnd();   // What is planted after this keeps its place.
    let s=90210;const own=()=>((s=(Math.imul(s,1664525)+1013904223)>>>0)/4294967296);
    for(let i=0;i<13000;i++){
      const a=own()*tau,r=Math.pow(own(),.72)*.49,v=226+Math.round(29*own());
      c.fillStyle='rgba('+v+','+(v-6)+','+(v-4)+','+(.6+.4*own()).toFixed(2)+')';
      c.beginPath();c.ellipse(w*(.5+Math.cos(a)*r)+9*own(),h*(.5+Math.sin(a)*r)+9*own(),.75+own()*.7,.5+own()*.45,own()*tau,0,tau);c.fill();
    }
  });
  const carpet={};
  for(const [name,color] of [['pink',0xf4bfd0],['white',0xf2f2e8]])carpet[name]=new T.MeshStandardMaterial({map:litter,color,transparent:true,depthWrite:false,roughness:1,metalness:0});
  const flat=new T.PlaneGeometry();flat.rotateX(-Math.PI/2);
  const makeGeo=(pos,uv,rgb,ind)=>{
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute(pos,3));
    if(uv)g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
    if(rgb)g.setAttribute('color',new T.Float32BufferAttribute(rgb,3));
    g.setIndex(ind); g.computeVertexNormals(); return g;
  };
  const fallen=(x,y,z,s,flower)=>{mesh(planter,flat,carpet[flower],x,y+.035,z,rnd()*tau).scale.set(6.6*s,1,6.6*s)};
  // Every tree is a modelled one (exhibits/props): cherry for 'pink', flowering dogwood for 'white', oak or
  // ash in new leaf when flower is left out. s is about an eighth of the height in metres.
  const inLeaf=[['oak',.93],['oak-2',.8],['ash',.88]];
  function tree(x,y,z,s,flower) {
    const pick=rnd(),turn=rnd()*tau,[name,k]=flower?[flower==='white'?'dogwood':'cherry',1.28]:inLeaf[Math.floor(pick*3)];
    prop(planter,name,x,y-.04,z,turn,s*k*(.92+.16*((pick*7)%1)),Math.abs(x-10)<82&&Math.abs(z)<66?'grounds':'outer');
    if(flower)fallen(x,y,z,s,flower)
  }
  const grove=tree;
  function sedgeGeometry(){
    const v=[],rgb=[],i=[];
    for(let j=0;j<22;j++){
      const a=rnd()*tau, b=rnd()*.15,d=.12+.22*rnd(),h=.18+.38*rnd(),t=.011+rnd()*.018,k=v.length/3;
      for(const [off,r,y,c] of [[-1,b,0,.32],[1,b,0,.32],[-.66,b+d*.39,h*.75,.78],[.66,b+d*.39,h*.75,.78],[0,b+d,h,1]]){
        v.push(r*Math.sin(a)+t*off*Math.cos(a),y,r*Math.cos(a)-t*off*Math.sin(a));
        rgb.push(.22*c,.31*c,.066*c);
      }
      i.push(k,k+1,k+2,k+1,k+3,k+2,k+2,k+3,k+4);
    }
    return makeGeo(v,null,rgb,i);
  }
  const sedge=sedgeGeometry(),blades=new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:1});blades.name='Sedge';
  const underlight=new T.MeshBasicMaterial({color:0xffddb1});
  function garden(x,z,r,s,flower) {
    // Poured stone rim, recessed warm line and a cantilevered wood seat.
    shadow(planter,x,z,4.1*r,4.1*r,.43,.015);
    block(planter,x,z,r*1.94,r*1.94);
    cyl(planter,x,.19,z,r,r,.38,stone,40);
    cyl(planter,x,.395,z,r+.008,r+.008,.036,rim,40);
    cyl(planter,x,.421,z,r+.013,r+.013,.018,underlight,40);
    cyl(planter,x,.46,z,r+.07,r+.07,.062,nosing,40);
    cyl(planter,x,.496,z,r-.16,r-.16,.028,bed,40);
    tree(x,.49,z,s,flower);
    for(let n=0;n<Math.round(r*7.5);n++) {
      const a=n*tau/Math.round(r*7.5),rr=r-.44;
      mesh(planter,sedge,blades,x+rr*Math.cos(a),.5,z+rr*Math.sin(a),rnd()*tau).scale.setScalar(.67+.45*rnd());
    }
    if(r>2)for(let n=-6;n<=6;n++){
      const a=Math.atan2(-x,-z)+n*.157;
      box(planter,x+Math.sin(a)*(r-.12),.536,z+Math.cos(a)*(r-.12),.296,.08,.37,wood,a);
      if(n%3===0)box(planter,x+Math.sin(a)*r,.33,z+Math.cos(a)*r,.05,.35,.101,bronze,a);
    }
  }
  for(const sx of [-1,1])for(const sz of [-1,1]){
    garden(sx*27,sz*27,2.18,1.18,'pink');
    // Three of the eight small gardens make room for the stair towers of halls B, C and D.
    // The lecture hall stands between halls A and D.
    if(sx>0&&sz<0)continue;
    if(!(sx<0&&sz>0))garden(sx*29,sz*43,1.69,.95,'white');
    if(sx*sz<0)garden(sx*43,sz*29,1.69,1.04,'white');
    // Grove between halls with a diagonal pedestrian route left through the center.
    for(const swap of [true,false]){
      const x=sx*(swap?48:37),z=sz*(swap?37:48);
      const w=swap?12:6,d=swap?6:12;
      block(planter,x,z,w,d);
      box(planter,x,.105,z,w,.21,d,nosing);box(planter,x,.215,z,w-.28,.08,d-.28,bed);
      for(let k=-1;k<=1;k++) {
        tree(x+(swap?k*3.7:0),.25,z+(swap?0:k*3.7),.86+.38*rnd());
        for(const sign of [-1,1]) for(let m=-2;m<=2;m++){
          const a=k*3.55+m*.72,b=sign*2.28;
          mesh(planter,sedge,blades,x+(swap?a:b),.24,z+(swap?b:a),rnd()*tau).scale.setScalar(1.23+rnd()*.45);
        }
      }
    }
  }
  // Hills and two overlapping tree lines wrap around the whole valley. The valley
  // runs long to the south, where the road leaves through a cut in the ridge.
  function elevation(a){return 6+3.4*Math.sin(5*a)+2.7*Math.sin(9*a)+2.8*Math.cos(3*a)}
  const MID=130,EAST=182,SOUTH=304,RIM=320;
  const outline=(()=>{
    const raw=[];let run=0;
    for(let j=0;j<=4000;j++){
      const a=tau*j/4000,c=Math.cos(a),s=Math.sin(a);
      const p=[EAST*Math.sign(c)*Math.sqrt(Math.abs(c)),SOUTH*Math.sign(s)*Math.sqrt(Math.abs(s))];
      // Narrow around the circuit to the north, wide around the boulevard to the south.
      if(p[1]<0)p[1]*=.86;
      let t=Math.min(1,Math.max(0,(p[1]+160)/280));t=t*t*(3-2*t);
      p[0]*=.74+.26*t;
      // Room for the drag strip on the west side and the 4x4 ground on the south-east side. These two
      // numbers are metres of extra valley floor. track-strip.js needs the first, landscape-trail.js the second.
      p[0]+=(c<0?-66:80*t)*Math.pow(Math.abs(c),.25);
      if(j)run+=Math.hypot(p[0]-raw[j-1][0],p[1]-raw[j-1][1]);
      p.push(run,40*t);raw.push(p)
    }
    // Even spacing along the rim keeps the cut and the corners smooth.
    return n=>{
      const out=[];let k=0;
      for(let j=0;j<=n;j++){
        const d=run*j/n;while(k<3999&&raw[k+1][2]<d)k++;
        const a=raw[k],b=raw[k+1],t=(d-a[2])/Math.max(1e-6,b[2]-a[2]);
        out.push([a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[3]+(b[3]-a[3])*t])
      }
      out.perimeter=run;return out
    }
  })();
  const pass=(x,z)=>{if(z<MID)return 1;const t=Math.min(1,Math.max(0,(Math.abs(x-46)-18)/34));return t*t*(3-2*t)};
  const ridge=outline(RIM),pv=[],pi=[],pc=[],pu=[];
  for(let j=0;j<=RIM;j++){
    const a=tau*j/RIM;
    for(const [k,h,c] of [[1,-.36,.8],[1.129,1.5,.75],[1.348,1.6*(14+elevation(a)),.95],[1.606,1.6*(18+elevation(2*a+1.3)),1.2],[1.78,1,.82]]){
      const x=ridge[j][2]+k*ridge[j][0],z=MID+k*ridge[j][1],open=pass(x,z);
      // Dark under the crowns, light on the open banks where the road cuts through.
      const f=(.86+.14*Math.sin(j*.43+k*5.1)+.08*Math.sin(j*.11)+(c>1?.06:0))*(k>1.05&&k<1.7?1-.45*open:1);
      pv.push(x,-.36+(h+.36)*open,z);pc.push(f,f,f*.96);pu.push(j*ridge.perimeter/RIM/70,(k-1)*2.9);
    }
    if(j>0)for(let k=0;k<4;k++){
      const n=j*5+k;pi.push(n-5,n,n-4,n-4,n,n+1);
    }
  }
  // The ground under the trees, a scan of a real one: moss, leaves and twigs (mats/scans/README.md).
  const woods=picture('scans/forest_floor.jpg',1024,1024,(c,w,h)=>{c.fillStyle='#7d7a52';c.fillRect(0,0,w,h)});
  woods.wrapS=woods.wrapT=T.RepeatWrapping;woods.repeat.set(13,13);share.woods=woods;
  const hills=new T.MeshStandardMaterial({map:woods,color:0xb3b795,vertexColors:true,roughness:1,side:T.DoubleSide});hills.name='Wooded hills';mesh(planter,makeGeo(pv,pu,pc,pi),hills,0,0,0);
  // The woods: a tree for every 60 square metres of hill, never two within 5 m, and none in the cut where the
  // road leaves. Past the ridge the same wood runs on over the flat land, a tree for every 95 square metres.
  // studio.js stands pictures of the modelled trees there (loadProps). The drawn belt below is the stand-in
  // until they have loaded. render/pano.py plants modelled trees on the same hills.
  {
    let grain=77123;const own=()=>((grain=(Math.imul(grain,1664525)+1013904223)>>>0)/4294967296);
    const kinds=[['oak',1.35,2.1],['oak',1.35,2.1],['oak-2',1.15,1.75],['oak-2',1.15,1.75],['ash',1.25,1.8],['ash',1.25,1.8],['pine',.95,1.35],['pine-2',.85,1.15]],taken=new Set();
    const sow=(A,B,C,each,low)=>{
      for(let n=Math.floor(B.clone().sub(A).cross(C.clone().sub(A)).length()/2/each+own());n>0;n--){
        const a=Math.sqrt(own()),b=own(),[x,y,z]=['x','y','z'].map(k=>A[k]*(1-a)+B[k]*a*(1-b)+C[k]*a*b),cell=Math.round(x/5)+','+Math.round(z/5);
        if(taken.has(cell)||z>MID&&pass(x,z)<low)continue;taken.add(cell);
        const [kind,lo,hi]=own()<.012?['cherry',1.2,1.7]:kinds[Math.floor(own()*kinds.length)];woods_.push([kind,x,y-.3,z,lo+(hi-lo)*own(),own()*tau,.62+.5*own(),own()*2-1])
      }
    };
    const at=i=>V(pv[3*i],pv[3*i+1],pv[3*i+2]),flat=(j,k)=>V(ridge[j][2]+k*ridge[j][0],-.2,MID+k*ridge[j][1]);
    for(let i=0;i<pi.length;i+=3)sow(at(pi[i]),at(pi[i+1]),at(pi[i+2]),60,.35);
    for(let j=1;j<=RIM;j++)for(const [k,l] of [[1.76,2.2],[2.2,2.7]]){sow(flat(j-1,k),flat(j,k),flat(j-1,l),95,.6);sow(flat(j,k),flat(j,l),flat(j-1,l),95,.6)}
  }
  // A single distant cutout contains an uneven forest silhouette, preserving
  // distant detail without hundreds of high-polygon tree instances.
  const forest=texture(1024,256,(c,w,h)=>{
    for(let j=0;j<72;j++){
      const x=rnd()*w,base=165+rnd()*32,top=25+rnd()*90,r=22+rnd()*37;
      c.fillStyle='#353e31';c.fillRect(x-3,base-45,6,160);
      const shade=.5+rnd()*.48,hue=rnd()<.09?(rnd()<.5?[128,170,84]:[86,132,66]):[108,158,78];
      for(let k=0;k<620;k++){
        const a=tau*rnd(),rr=Math.sqrt(rnd()),y=top+(base-top)*(.5+Math.sin(a)*rr*.5);
        let v=(hue[0]>200?.62+.38*shade:shade)*(.4+.6*(1-y/h))*(.76+rnd()*.35);
        c.fillStyle='rgb('+Math.round(v*hue[0])+','+Math.round(v*hue[1])+','+Math.round(v*hue[2])+')';
        c.beginPath();c.ellipse(x+r*Math.cos(a)*rr,y,.8+5*rnd()*rnd(),.7+3.4*rnd()*rnd(),rnd()*3,0,tau);c.fill();
      }
    }
    // Broken understory conceals the roots where a hill falls away.
    const under=c.createLinearGradient(0,199,0,h);
    under.addColorStop(0,'#1f301b');under.addColorStop(1,'#2a3927');
    c.fillStyle=under;c.fillRect(0,220,w,36);
    for(let j=0;j<130;j++){
      const x=rnd()*w,y=201+28*rnd(),r=12+24*rnd(),light=.37+.35*rnd();
      for(let k=0;k<75;k++){
        const a=tau*rnd(),rr=Math.sqrt(rnd()),t=light*(.72+.4*rnd())*(1-.32*Math.sin(a)*rr);
        c.fillStyle='rgb('+Math.floor(85*t)+','+Math.floor(125*t)+','+Math.floor(58*t)+')';
        c.beginPath();c.arc(x+Math.cos(a)*rr*r,y+Math.sin(a)*rr*r*.78,1+6*rnd(),0,tau);c.fill();
      }
    }
  });
  forest.anisotropy=1;
  const treeLine=new T.MeshBasicMaterial({map:forest,alphaTest:.32,side:T.DoubleSide,name:'Tree line'}),panel=new T.PlaneGeometry();
  for(const [k,lift] of [[1.068,0],[1.174,4]]){
    const n=Math.round(k*ridge.perimeter/53),edge=outline(n);
    for(let j=0;j<n;j++){
      const [x0,z0,s0]=edge[j],[x1,z1,s1]=edge[j+1],x=(s0+s1)/2+k*(x0+x1)/2,z=MID+k*(z0+z1)/2;
      if(pass(x,z)<.72)continue;
      const a=tau*(j+.75)/n,h=15+elevation(a)*.47+rnd()*6,dx=s1-s0+k*(x1-x0),dz=k*(z1-z0);
      mesh(planter,panel,treeLine,x,h*.5-1+lift,z,Math.atan2(-dz,dx)).scale.set(Math.hypot(dx,dz)*1.17,h,1);
    }
  }
  // From above, the same belt reads as a band of tree crowns.
  canopy.wrapS=canopy.wrapT=T.RepeatWrapping;
  const crown=new T.MeshStandardMaterial({map:canopy,color:0xaad676,alphaTest:.38,side:T.DoubleSide,roughness:1,metalness:0});crown.name='Tree crowns';
  for(const [k,y,tile,wide] of [[1.125,12.5,8.2,19],[1.25,17,9.4,26]]){
    const edge=outline(360);let pos=[],uv=[],ind=[],open=false;
    for(let j=0;j<=360;j++){
      const [x0,z0,s0]=edge[j],[x1,z1,s1]=edge[(j+1)%360],x=s0+k*x0,z=MID+k*z0;
      let nx=k*(z1-z0),nz=-(s1-s0+k*(x1-x0));const l=Math.hypot(nx,nz)||1;nx/=l;nz/=l;
      if(pass(x,z)<.72){open=false;continue}
      const n=pos.length/3,v=j*ridge.perimeter*k/360/tile;
      pos.push(x-nx*wide/2,y+1.4*Math.sin(j*.9),z-nz*wide/2,x+nx*wide/2,y+1.4*Math.cos(j*.7),z+nz*wide/2);
      uv.push(0,v,wide/tile,v);
      if(open)ind.push(n-2,n-1,n,n-1,n+1,n);
      open=true
    }
    mesh(planter,makeGeo(pos,uv,null,ind),crown,0,0,0)
  }
  return {tree,grove};
}
