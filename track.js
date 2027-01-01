// Closed, meter-scale road course. All surfaces and signage are made locally.
export function buildTrack({T, scene, box, cyl, mat, label, block, plate, tarmac=m=>m}) {
  const circuit = new T.Group();
  circuit.name = 'Champion Circuit';
  scene.add(circuit);
  const route = [
    [0,95],[26,95],[48,95],[67,92],[80,84],[88,70],[90,52],
    [84,28],[82,13],[86,-2],[98,-23],[100,-42],[95,-60],
    [84,-73],[68,-80],[48,-80],[23,-76],[6,-78],[-18,-89],
    [-39,-94],[-57,-90],[-74,-77],[-85,-59],[-89,-41],
    [-85,-19],[-82,-1],[-87,18],[-98,38],[-100,56],[-95,72],
    [-82,86],[-66,93],[-48,95],[-25,95]
  ];
  const curve = new T.CatmullRomCurve3(route.map(([x,z])=>new T.Vector3(x,.05,z)),true);
  curve.arcLengthDivisions = 2048;
  const length = curve.getLength();
  const count = Math.ceil(length / 1.2);
  const frames = Array.from({length:count+1},(_,i)=>{
    const u = i/count, p=curve.getPointAt(u), t=curve.getTangentAt(u);
    // Width eases out along the start straight, in both directions.
    const s = Math.min(u,1-u)*length, a=Math.max(0,Math.min(1,(s-43)/21));
    const w = 6.4 - 1.0*a*a*(3-2*a);
    return {p,dx:-t.z,dz:t.x,w,u};
  });
  const red=mat(0xc6202e,.44), white=mat(0xe8e9e5,.42,.16), blue=mat(0x0c1923,.45,.19);
  const metal=mat(0x97a0a6,.39,.63), graphite=mat(0x29333b,.63), rubber=mat(0x15191e,.9);
  // Deterministic aggregate texture, tire wear and joint repairs. Longitudinal UVs
  // wrap an integer number of times around the course to keep the seam continuous.
  let seed=320197;
  const random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
  function surface(w,h,paint) {
    const c=document.createElement('canvas'); c.width=w; c.height=h;
    const ctx=c.getContext('2d');
    paint(ctx,w,h);
    const map=new T.CanvasTexture(c);
    map.wrapS=map.wrapT=T.RepeatWrapping;
    map.colorSpace=T.SRGBColorSpace; map.anisotropy=4;
    return new T.MeshStandardMaterial({map,roughness:.92,metalness:.02,side:T.DoubleSide});
  }
  const road=surface(768,1536,(ctx,w,h)=>{
    const pixels=ctx.createImageData(w,h), d=pixels.data;
    const wear=Array.from({length:w},(_,i)=>{
      const x=i/w;
      return 79+4*Math.sin(6.28*x)+2*Math.sin(74*x)+random()*3
        -[.2,.35,.445,.60,.71,.86].reduce((s,a)=>s+10*Math.exp(-((x-a)**2)/.001),0);
    });
    for(let i=0;i<w*h;i++){
      const v=wear[i%w]+(random()-.5)*34+(random()-.5)*21;
      d[4*i]=v-2; d[4*i+1]=v; d[4*i+2]=v+4; d[4*i+3]=255;
    }
    ctx.putImageData(pixels,0,0);
    for(let i=0;i<50;i++){
      let x=random()*w, y=random()*h;
      ctx.strokeStyle='rgba(20,21,25,.19)'; ctx.lineWidth=.7+random()*1.5;
      ctx.beginPath(); ctx.moveTo(x,y);
      for(let j=0;j<9;j++)ctx.lineTo(x+=random()*13-4,y+=random()*11);
      ctx.stroke();
    }
    for(let i=0;i<5;i++){
      const x=w*(.12+random()*.62),y=100+random()*700;
      for(const o of [0,106]){
        ctx.beginPath(); ctx.moveTo(x+o,y);ctx.quadraticCurveTo(x+o+7,y+202,x+o-13,y+380);
        ctx.lineWidth=9; const gradient=ctx.createLinearGradient(0,y,0,y+380);
        gradient.addColorStop(0,'rgba(16,15,20,0)');gradient.addColorStop(.5,'rgba(16,15,20,.19)');gradient.addColorStop(1,'rgba(16,15,20,0)');
        ctx.strokeStyle=gradient; ctx.stroke();
      }
    }
  });
  tarmac(road);road.name='Circuit asphalt';
  const kerb=surface(64,256,(c,w,h)=>{
    c.fillStyle='#bd202e';c.fillRect(0,0,w,h);c.fillStyle='#f2efe8';c.fillRect(0,0,w,h/2);
    for(let i=0;i<8;i++){c.fillStyle='#10182030';c.fillRect(0,i*32,w,3);c.fillStyle='#ffffff44';c.fillRect(0,i*32+3,w,2)}
    for(let i=0;i<900;i++){c.fillStyle='#11182129';c.fillRect(random()*w,random()*h,2,3)}
  });
  const panels=surface(512,128,(c,w,h)=>{
    c.fillStyle='#b5b7b8'; c.fillRect(0,0,w,h);
    for(let i=0;i<8000;i++){c.fillStyle=(i%2?'#11111114':'#ffffff22');c.fillRect(random()*w,random()*h,2,3)}
    c.fillStyle='#606970';c.fillRect(0,0,3,h);
    for(const x of [54,458]) for(const y of [27,96]){
      c.beginPath();c.arc(x,y,3,0,Math.PI*2);c.fill();
    }
    c.fillStyle='#132838';c.fillRect(0,0,w,26);
    c.fillStyle='#bd202d';c.fillRect(0,26,w,5);
  });
  // A continuous sweep along the same centerline as the touring camera.
  function strip(edgeA,edgeB,material,repeats=1,vertical=false,opening=false) {
    const pts=[], uv=[], idx=[];
    frames.forEach(({p,dx,dz,w,u},i)=>{
      for(const [j,edge] of [edgeA,edgeB].entries()){
        const [offset,y]=edge(w);
        pts.push(p.x+dx*offset,y,p.z+dz*offset);
        if(vertical) uv.push(u*repeats,j); else uv.push(j,u*repeats);
      }
      if(i>0) {
        const k=2*i-2;
        // Keep a 14 metre opening in the outside barrier at the southeast service entrance.
        // The asphalt and start/finish geometry remain continuous.
        const p0=frames[i-1].p,p1=frames[i].p;
        const gap=opening&&p0.x>92&&p1.x>92&&((p0.z+p1.z)/2)<-34&&((p0.z+p1.z)/2)>-51;
        if(!gap)idx.push(k,k+1,k+2,k+2,k+1,k+3);
      }
    });
    const g=new T.BufferGeometry();
    g.setAttribute('position',new T.Float32BufferAttribute(pts,3));
    g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(idx);g.computeVertexNormals();
    const mesh = new T.Mesh(g,material);
    mesh.receiveShadow=true; circuit.add(mesh);
    return mesh;
  }
  strip(w=>[-w,.05],w=>[w,.05],road,Math.round(length/26));
  for(const sign of [-1,1]){
    // Sweeping in increasing lateral order keeps the top normals upward.
    const face=(a,b,m,repeat=1)=>strip(...(sign<0?[b,a]:[a,b]).map(([d,y])=>w=>[sign*(w+d),y]),m,repeat);
    face([-.01,.05],[.16,.05],white);
    face([.16,.05],[.75,.103],kerb,Math.round(length/3.1));
    face([.75,.103],[.89,.043],kerb,Math.round(length/3.1));
    face([.89,.043],[1.65,-.055],graphite);
  }
  strip(w=>[w+2.65,-.06],w=>[w+2.76,1.04],panels,Math.round(length/4),true,true);
  strip(w=>[w+2.76,1.04],w=>[w+3.07,1.04],metal,1,false,true);
  strip(w=>[w+3.07,1.04],w=>[w+3.07,-.06],panels,Math.round(length/4),true,true);

  // The circuit access has a real breach in the outside safety barrier rather
  // than a disconnected road painted across a solid wall. Driver entry requires
  // controlled sessions; this is an architectural simulation, not a certified track.
  const access=new T.Group();access.name='Circuit controlled entry';circuit.add(access);
  const amber=mat(0xdbaa30,.52,.08);
  for(const z of [-53,-32]){
    box(access,111.2,1.55,z,.3,3.1,.32,graphite);
    box(access,111.2,3.1,z,.4,.16,.5,amber);
    block(access,111.2,z,.5,.5);
  }
  box(access,111.2,3.2,-42.5,.24,.22,21.2,blue);
  label(access,'AUTHORIZED TRACK ACCESS',111.42,2.7,-42.5,12,.72,Math.PI/2);
  // White hold bar before entering an active lane.
  box(access,118,.062,-42,0.23,.013,6.7,white);

  // Finish stripe, grid brackets and staggered starting boxes.
  const check=surface(128,128,(c,w,h)=>{
    c.fillStyle='#e9e8dd';c.fillRect(0,0,w,h);
    c.fillStyle='#141a21';c.fillRect(0,0,w/2,h/2);c.fillRect(w/2,h/2,w/2,h/2);
  });
  check.map.repeat.set(1,10);
  const finish=new T.Mesh(new T.PlaneGeometry(1.24,12.8),check);
  finish.rotation.x=-Math.PI/2;finish.position.set(0,.061,95);circuit.add(finish);
  for(let i=0;i<10;i++){
    const x=-4-i*4.36, z=95+(i%2===0?-2.6:2.6);
    box(circuit,x,.06,z,.12,.012,2.65,white);
    // The painted strips meet edge to edge. Where two lie in one another the paint turns black in the pictures.
    for(const s of [-1,1]) box(circuit,x-.755,.06,z+s*1.26,1.39,.012,.13,white);
  }
  const gate=new T.Group();gate.position.set(0,0,95);gate.rotation.y=-Math.PI/2;
  circuit.add(gate);
  for(const side of [-1,1]){
    const x=side*7.92;
    box(gate,x,.48,0,.95,.97,1.75,blue);
    box(gate,x,.89,0,1,.07,1.8,red);
    for(const d of [-.54,.54])box(gate,x,3.65,d,.28,5.54,.28,white);
    for(let i=0;i<5;i++)box(gate,x,1.55+i,0,.15,.13,1.49,metal).rotation.x=(i%2?1:-1)*.75;
    block(gate,x,0,1,1.82);
  }
  box(gate,0,6.22,0,17.1,1.67,1.5,blue);
  box(gate,0,7.1,0,17.25,.14,1.6,white);
  box(gate,0,5.39,0,17.15,.09,1.6,red);
  for(const s of [-1,1]){
    label(gate,'CHAMPION UNIVERSITY',0,6.24,s*.77,11.9,1.06,s>0?0:Math.PI);
    for(const side of [-1,1])plate(gate,side*7.1,6.24,s*.78,1.42,s>0?0:Math.PI);
  }
  box(gate,0,4.98,0,2.88,.76,.38,rubber);
  const signal=new T.MeshBasicMaterial({color:0x62f596});
  for(let i=-2;i<=2;i++){
    for(const h of [4.81,5.15]){
      const bulb=cyl(gate,i*.53,h,.21,.128,.128,.06,h<5?signal:mat(0x541a22),12);
      bulb.rotation.x=Math.PI/2;
    }
  }

  // Covered viewing gallery looking back towards the starting grid.
  const stand=new T.Group();
  stand.position.set(-19,0,105); stand.rotation.y=Math.PI; circuit.add(stand);
  for(let i=0;i<8;i++){
    const z=-1.27-i*.87, y=.9+.46*i;
    box(stand,0,y/2,z,36,y,.88,graphite);
    box(stand,0,y,z,36,.07,.89,metal);
    for(let section=-1;section<=1;section++){
      const x=section*11.85;
      const color=i===3?red:(i===4?white:blue);
      box(stand,x,y+.22,z,10.6,.24,.52,color);
      box(stand,x,y+.5,z-.23,10.6,.48,.12,color).rotation.x=-.12;
    }
  }
  for(let i=-3;i<=3;i++){
    const x=i*5.92;
    box(stand,x,3.85,-8,.24,7.7,.24,white);
    box(stand,x,7.85,-4,.22,.32,9.55,metal).rotation.x=-.08;
    box(stand,x,6.5,-6.4,.18,.17,4.36,white).rotation.x=-.72;
  }
  box(stand,0,8.05,-4,37.5,.24,9.7,blue).rotation.x=-.08;
  box(stand,0,8.39,.83,37.56,.33,.26,red);
  box(stand,0,5.88,-8.12,36,.12,.13,metal);
  box(stand,0,4.92,-8.12,36,.12,.13,metal);
  block(stand,0,-4.5,36,7.48);
  return {curve};
}
