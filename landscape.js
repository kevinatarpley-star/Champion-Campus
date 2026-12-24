// Piedmont-inspired planting. Geometry and foliage maps are seeded and generated once.
export function buildLandscape({T,scene,box,cyl,mat,mesh,block,texture,shadow}) {
  let seed = 403;
  const rnd=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
  const tau=Math.PI*2, V=(...v)=>new T.Vector3(...v);
  const bed=mat(0x372b23,.98), stone=mat(0x86877f,.85), nosing=mat(0xb3afa3,.78), rim=mat(0x17232a,.45,.3);
  const bronze=mat(0xa8703f,.45,.45), wood=mat(0x976345,.8);
  const planter=new T.Group();planter.name='Gardens';scene.add(planter);
  const bark=texture(128,256,(ctx,w,h)=>{
    ctx.fillStyle='#635444';ctx.fillRect(0,0,w,h);
    for(let j=0;j<1500;j++){
      let x=rnd()*w,y=rnd()*h;ctx.fillStyle=rnd()<.5?'#30271f55':'#d0b7903d';
      ctx.fillRect(x,y,.4+2*rnd(),1+33*rnd());
    }
  });
  const timber=new T.MeshStandardMaterial({map:bark,roughness:.99});
  // A cloud of small individual leaves with a ragged silhouette. Three-dimensional
  // sprays arrange these at differing inclinations, including overhead views.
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
  const leaf=new T.MeshStandardMaterial({map:canopy,vertexColors:true,alphaTest:.38,side:T.DoubleSide,roughness:1,metalness:0});
  const makeGeo=(pos,uv,rgb,ind)=>{
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute(pos,3));
    if(uv)g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
    if(rgb)g.setAttribute('color',new T.Float32BufferAttribute(rgb,3));
    g.setIndex(ind); g.computeVertexNormals(); return g;
  };
  // One mesh for the branch network and one for the canopy for each growth habit.
  function treeShape(kind) {
    let v=[],u=[],i=[], clusters=[];
    function stem(p,q,base,tip) {
      const d=q.clone().sub(p).normalize(), unit=V(.13,.11,1).cross(d).normalize(), second=d.clone().cross(unit),k=v.length/3;
      const sides=base>.12?8:base>.04?5:3;for(let j=0;j<=sides;j++){
        const a=tau*j/sides, n=unit.clone().multiplyScalar(Math.cos(a)).addScaledVector(second,Math.sin(a));
        v.push(...p.clone().addScaledVector(n,base).toArray(), ...q.clone().addScaledVector(n,tip).toArray());
        u.push(j/sides,0,j/sides,1);
        if(j){const p=k+2*j;i.push(p-2,p,p-1,p,p+1,p-1);}
      }
    }
    let top=V(.12,2.4,-.09), wide=kind===0?1.1:.87;
    stem(V(0,0,0),V(0,.55,0),.215,.151);stem(V(0,.5,0),top,.155,.117);stem(top,V(.05,5.45,.08),.12,.028);
    for(let j=0;j<14;j++){
      let a=j*2.39+kind,l=wide*(.87+rnd()*.92)*(1-j/25),h=j*.155;
      let a0=top.clone().add(V(0,h,0)),a1=a0.clone().add(V(l*.45*Math.sin(a),.56+rnd()*.7,l*.45*Math.cos(a)));
      let a2=a1.clone().add(V(l*.75*Math.sin(a),.37+rnd()*.66,l*.75*Math.cos(a)));
      stem(a0,a1,.074-j*.003,.043);stem(a1,a2,.044,.014);
      clusters.push(a2);
      for(const dir of [-1,1]){
        let a3=a1.clone().add(V(Math.sin(a+dir*.76)*l*.64,.78+rnd()*.55,Math.cos(a+dir*.76)*l*.64));
        stem(a1,a3,.031,.007);clusters.push(a3);
      }
    }
    const branches=makeGeo(v,u,null,i);
    v=[];u=[];i=[];
    const colors=[];
    for(const [j,p] of clusters.entries())for(let n=0;n<3;n++){
      const a=j*.73+tau*n/3, tilt=.05+rnd()*1.34,r=.65+rnd()*.5;
      let right=V(Math.cos(a),0,Math.sin(a)).multiplyScalar(r);
      let up=V(-Math.sin(a)*Math.sin(tilt),Math.cos(tilt),Math.cos(a)*Math.sin(tilt)).multiplyScalar(r);
      let k=v.length/3;
      const c=(.36+.15*rnd())*(p.y/4.7)**1.9;
      for(const [x,y] of [[-1,-1],[1,-1],[1,1],[-1,1]]){
        const q=p.clone().addScaledVector(right,x).addScaledVector(up,y);
        v.push(...q.toArray()); u.push((x+1)/2,(y+1)/2);
        const bright=c*(y>0?1:.63);colors.push((kind?.71:.94)*bright,bright,.84*bright);
      }
      i.push(k,k+1,k+2,k,k+2,k+3);
    }
    return [branches,makeGeo(v,u,colors,i)];
  }
  const trees=[treeShape(0),treeShape(1)];
  function tree(x,y,z,s) {
    const form=trees[rnd()<.5?0:1],r=rnd()*tau;
    mesh(planter,form[0],timber,x,y,z,r).scale.setScalar(s);
    mesh(planter,form[1],leaf,x,y,z,r).scale.setScalar(s);
  }
  // A lighter tree for groves seen from a distance: a plain trunk under the same canopy.
  const bole=new T.CylinderGeometry(.09,.2,5.3,6,1,true);bole.translate(0,2.65,0);
  function grove(x,y,z,s) {
    const form=trees[rnd()<.5?0:1],r=rnd()*tau;
    mesh(planter,bole,timber,x,y,z,r).scale.setScalar(s);
    mesh(planter,form[1],leaf,x,y,z,r).scale.setScalar(s);
  }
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
  const sedge=sedgeGeometry(),blades=new T.MeshStandardMaterial({vertexColors:true,side:T.DoubleSide,roughness:1});
  const underlight=new T.MeshBasicMaterial({color:0xffddb1});
  function garden(x,z,r,s) {
    // Poured stone rim, recessed warm line and a cantilevered wood seat.
    shadow(planter,x,z,4.1*r,4.1*r,.43,.015);
    block(planter,x,z,r*1.94,r*1.94);
    cyl(planter,x,.19,z,r,r,.38,stone,40);
    cyl(planter,x,.395,z,r+.008,r+.008,.036,rim,40);
    cyl(planter,x,.421,z,r+.013,r+.013,.018,underlight,40);
    cyl(planter,x,.46,z,r+.07,r+.07,.062,nosing,40);
    cyl(planter,x,.496,z,r-.16,r-.16,.028,bed,40);
    tree(x,.49,z,s);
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
    garden(sx*27,sz*27,2.18,1.18);
    garden(sx*29,sz*43,1.69,.95);
    garden(sx*43,sz*29,1.69,1.04);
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
  const ridge=outline(RIM),pv=[],pi=[],pc=[];
  for(let j=0;j<=RIM;j++){
    const a=tau*j/RIM;
    for(const [k,h,c] of [[1,-.36,.8],[1.129,1.5,.75],[1.348,1.6*(14+elevation(a)),.95],[1.606,1.6*(18+elevation(2*a+1.3)),1.2],[1.78,1,.82]]){
      const x=ridge[j][2]+k*ridge[j][0],z=MID+k*ridge[j][1],open=pass(x,z);
      pv.push(x,-.36+(h+.36)*open,z);pc.push(c*.085,c*.145,c*.084);
    }
    if(j>0)for(let k=0;k<4;k++){
      const n=j*5+k;pi.push(n-5,n,n-4,n-4,n,n+1);
    }
  }
  mesh(planter,makeGeo(pv,null,pc,pi),new T.MeshStandardMaterial({vertexColors:true,roughness:1,side:T.DoubleSide}),0,0,0);
  // A single distant cutout contains an uneven forest silhouette, preserving
  // distant detail without hundreds of high-polygon tree instances.
  const forest=texture(1024,256,(c,w,h)=>{
    for(let j=0;j<72;j++){
      const x=rnd()*w,base=165+rnd()*32,top=25+rnd()*90,r=22+rnd()*37;
      c.fillStyle='#353e31';c.fillRect(x-3,base-45,6,160);
      const shade=.5+rnd()*.48;
      for(let k=0;k<155;k++){
        const a=tau*rnd(),rr=Math.sqrt(rnd()),y=top+(base-top)*(.5+Math.sin(a)*rr*.5);
        let v=shade*(.4+.6*(1-y/h))*(.76+rnd()*.35);
        c.fillStyle='rgb('+Math.round(v*98)+','+Math.round(v*139)+','+Math.round(v*74)+')';
        c.beginPath();c.arc(x+r*Math.cos(a)*rr,y,1+11*rnd(),0,tau);c.fill();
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
  const treeLine=new T.MeshBasicMaterial({map:forest,alphaTest:.32,side:T.DoubleSide}),panel=new T.PlaneGeometry();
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
  const crown=new T.MeshStandardMaterial({map:canopy,color:0x9cc270,alphaTest:.38,side:T.DoubleSide,roughness:1,metalness:0});
  for(const [k,y,tile,wide] of [[1.05,12.5,8.2,26],[1.19,17.5,9.4,30]]){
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
