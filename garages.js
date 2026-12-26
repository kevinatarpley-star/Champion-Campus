import {rearBench} from './garages-bench.js?v=5c9cb4ea';
// Four radial training halls. Local +Z points toward the commons. Units are meters.
import {doorShop} from './doors.js?v=32cbc02f';
export function buildGarages(api) {
  const {T,scene,box,cyl,mesh,label,mat,block,shadow}=api;
  const buildDoors=doorShop(api);
  const result = [], pi = Math.PI;
  // Classroom floors or the headquarters sit on a flat deck above every hall.
  const stacked = true;
  let seed = 528;
  const rand = () => ((seed = (Math.imul(seed,1664525)+1013904223) >>> 0) / 4294967296);
  const navy=api.clad(mat(0x0c1923,.55,.15)), reveal=mat(0x09131b), iron=mat(0x475661,.42,.64),
        frame=mat(0x253747,.44,.4), enamel=mat(0x930f18,.42,.12), deepRed=mat(0x8d1019,.38,.25),
        chrome=mat(0xbdc6c9,.26,.78), rubber=mat(0x171d21,.8),
        brass=mat(0xcaa56a,.24,1), porcelain=mat(0xd1d5d1), paint=mat(0xe4dccd,.65),
        glazing=mat(0x385265,.13,.53), overhead=mat(0x5f6c74,.72,.06);
  const led=new T.MeshBasicMaterial({color:0xffe1b0}), accent=new T.MeshBasicMaterial({color:0xffc48c});
  const shade=mat(0x0b0e12,.48,.5), sash=mat(0x0a0d11,.44,.52), truss=mat(0x14171b,.55,.35);
  const daylight=new T.MeshStandardMaterial({color:0xa8c9d8,opacity:.16,transparent:true,roughness:.08,metalness:.3,depthWrite:false,side:T.DoubleSide});
  // These maps are generated locally. Course geometry is baked into a single repeat
  // so the mortar reads at walking distance without a mesh per block.
  function canvasMap(w,h,draw) {
    const c=document.createElement('canvas'); c.width=w;c.height=h;
    const ctx=c.getContext('2d',{alpha:false,willReadFrequently:true});draw(ctx,w,h);
    const tex=new T.CanvasTexture(c);
    tex.colorSpace=T.SRGBColorSpace;tex.wrapS=tex.wrapT=T.RepeatWrapping;
    tex.anisotropy=4;return tex;
  }
  function grit(ctx,w,h,strength,pores) {
    const raw=ctx.getImageData(0,0,w,h), p=raw.data;
    for(let i=0;i<p.length;i+=4){
      const a=(rand()-.5)*strength-(rand()<pores?rand()*18:0);
      p[i]+=a;p[i+1]+=a;p[i+2]+=a;
    }
    ctx.putImageData(raw,0,0);
  }
  const blocks=canvasMap(1024,512,(ctx,w,h)=>{
    ctx.fillStyle='#081420';ctx.fillRect(0,0,w,h);
    for(let j=0;j<8;j++)for(let i=-1;i<8;i++){
      const x=128*i+64*(j%2),y=64*j,n=Math.round(rand()*6);
      ctx.fillStyle='rgb('+(14+n)+','+(31+n)+','+(46+n)+')';ctx.fillRect(x+1,y+1,126,62);
      ctx.fillStyle='rgba(190,211,222,.17)';ctx.fillRect(x+2,y+2,124,1);ctx.fillRect(x+2,y+2,1,60);
      ctx.fillStyle='rgba(0,6,11,.34)';ctx.fillRect(x+1,y+61,126,2);ctx.fillRect(x+125,y+2,2,60);
    }
    grit(ctx,w,h,14,.08);
  });
  const epoxy=canvasMap(768,768,(ctx,w,h)=>{
    ctx.fillStyle='#848c91';ctx.fillRect(0,0,w,h);
    // Blend a few tiled scales of aggregate and roller marks into the finish.
    for(const count of [9,33,98]){
      const base=document.createElement('canvas');base.width=base.height=count;
      const c=base.getContext('2d'),buf=c.createImageData(count,count);
      for(let i=0;i<buf.data.length;i+=4){
        const n=rand()*255;
        buf.data.set([n,n,n,255],i);
      }
      c.putImageData(buf,0,0);ctx.globalAlpha=.039;ctx.drawImage(base,0,0,w,h);
    }
    ctx.globalAlpha=1;
    grit(ctx,w,h,16,.028);
    ctx.fillStyle='#484f54';ctx.fillRect(0,0,1,h);ctx.fillRect(0,0,w,1);
    ctx.fillStyle='#afb5b9';ctx.fillRect(1,1,1,h);ctx.fillRect(1,1,w,1);
  });
  const surfaces=new Map();
  function finish(src,u,v,rough) {
    const key=src.id+'-'+u+'-'+v;
    if(!surfaces.has(key)){
      const map=src.clone();map.repeat.set(u,v);map.needsUpdate=true;
      const m=new T.MeshStandardMaterial({map,roughness:rough,metalness:.04});
      if(src===epoxy)m.name='Shop floor';
      if(src===blocks){m.name='Champion cinderblock';m.bumpMap=map;m.bumpScale=.016;}
      surfaces.set(key,m);
    }
    return surfaces.get(key);
  }
  function wall(p,x,z,w,h,d){
    box(p,x,h/2,z,w,h,d,finish(blocks,Math.max(w,d)/3.2,h/1.6,.84));
    block(p,x,z,w,d);
  }
  function beam(p,a,b,t,m){
    const start=new T.Vector3(...a),end=new T.Vector3(...b),mid=start.clone().lerp(end,.5);
    const d=end.sub(start);
    const obj=box(p,mid.x,mid.y,mid.z,t,d.length(),t,m);
    obj.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),d.normalize());
    return obj;
  }
  // Small reusable material studies keep the bay hardware legible without modelling
  // thousands of individual screws, steel perforations or printed adhesive edges.
  const face=new T.PlaneGeometry(1,1);
  function panel(p,x,y,z,w,h,m,ry=0,rx=0){
    const o=new T.Mesh(face,m);o.position.set(x,y,z);o.scale.set(w,h,1);
    o.rotation.set(rx,ry,0,'YXZ');p.add(o);return o;
  }
  function print(w,h,draw){
    return new T.MeshStandardMaterial({map:canvasMap(w,h,draw),metalness:.13,roughness:.44});
  }
  // Ribs every 152 mm (six inches), as on 1.5 inch roof deck, painted off-white and gone a little grey.
  const ribs=canvasMap(768,512,(c,w,h)=>{
    c.fillStyle='#b4b5b1';c.fillRect(0,0,w,h);const u=w/6;
    for(let i=0;i<6;i++){
      const x=i*u,g=c.createLinearGradient(x,0,x+u,0);
      for(const [t,col] of [[0,'#c0c1bd'],[.52,'#babbb7'],[.58,'#6f716f'],[.66,'#4c4e4d'],[.84,'#565857'],[.92,'#d3d4cf'],[1,'#c0c1bd']])g.addColorStop(t,col);
      c.fillStyle=g;c.fillRect(x,0,u+1,h)
    }
    c.fillStyle='rgba(20,22,22,.5)';c.fillRect(0,0,2,h);
    for(let i=0;i<300;i++){c.globalAlpha=.02+rand()*.06;c.fillStyle=rand()<.6?'#4a4438':'#ffffff';c.fillRect(rand()*w,rand()*h,2+rand()*5,30+rand()*200)}
    c.globalAlpha=1;grit(c,w,h,8,.004)
  });
  ribs.repeat.set(47.6/.914,19.94/2.4);
  // The light that reaches it comes up off grass and stone and is yellow. The paint is a cool white to answer it.
  const decking=new T.MeshStandardMaterial({map:ribs,color:0xb4c2de,roughness:.86,metalness:.02});decking.name='Roof deck underside';
  // See-through layers of dirt. Each is drawn once for a whole wall or floor, so nothing in it repeats up close.
  function film(w,h,draw){
    const c=document.createElement('canvas');c.width=w;c.height=h;draw(c.getContext('2d'),w,h);
    const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;map.anisotropy=4;
    return new T.MeshStandardMaterial({map,transparent:true,depthWrite:false,roughness:.95,metalness:0,polygonOffset:true,polygonOffsetFactor:-1})
  }
  const blot=(c,x,y,r,rgb,a,sx=1,sy=1)=>{c.save();c.translate(x,y);c.scale(sx,sy);const g=c.createRadialGradient(0,0,0,0,0,r);g.addColorStop(0,'rgba('+rgb+','+a+')');g.addColorStop(.5,'rgba('+rgb+','+a*.55+')');g.addColorStop(1,'rgba('+rgb+',0)');c.fillStyle=g;c.fillRect(-r,-r,2*r,2*r);c.restore()};
  const scuffed=film(1024,256,(c,w,h)=>{
    // Broad uneven fading, then grime that climbs from the floor.
    for(let i=0;i<60;i++)blot(c,rand()*w,rand()*h,40+rand()*130,rand()<.6?'6,9,14':'150,165,185',.05+rand()*.09,1.5,.7);
    const foot=c.createLinearGradient(0,h,0,h*.72);foot.addColorStop(0,'rgba(16,14,12,.62)');foot.addColorStop(.35,'rgba(16,14,12,.24)');foot.addColorStop(1,'rgba(16,14,12,0)');c.fillStyle=foot;c.fillRect(0,h*.6,w,h*.4);
    for(let i=0;i<90;i++)blot(c,rand()*w,h-rand()*46,8+rand()*30,'18,15,12',.1+rand()*.2,1.6,1);
    // Hands, elbows and tires lean here: about a metre up.
    for(let i=0;i<120;i++)blot(c,rand()*w,h*.70+(rand()-.5)*34,5+rand()*18,'14,12,11',.05+rand()*.13,1.5,.8);
    c.lineCap='round';
    for(let i=0;i<210;i++){const dim=rand()<.72,x=rand()*w,y=h*(.55+rand()*.42),l=dim?3+rand()*22:1.5+rand()*6,a=(rand()-.5)*(dim?1:2.6);c.strokeStyle=dim?'rgba(12,11,11,'+(.14+rand()*.3)+')':'rgba(150,160,174,'+(.08+rand()*.2)+')';c.lineWidth=.4+rand()*(dim?1.5:.6);c.beginPath();c.moveTo(x,y);c.quadraticCurveTo(x+l*.5*Math.cos(a),y+l*.5*Math.sin(a)+(rand()-.5)*4,x+l*Math.cos(a),y+l*Math.sin(a));c.stroke()}
    // Paint knocked off the corners of a few blocks shows the grey underneath.
    for(let i=0;i<46;i++){c.fillStyle='rgba(140,140,138,'+(.14+rand()*.3)+')';c.beginPath();c.ellipse(rand()*w,h*(.5+rand()*.48),.4+rand()*1.1,.4+rand()*.8,rand()*3,0,7);c.fill()}
  });
  scuffed.name='Wall wear';
  const patina=film(1024,424,(c,w,h)=>{
    for(let i=0;i<120;i++)blot(c,rand()*w,rand()*h,30+rand()*120,rand()<.68?'20,20,22':'206,202,192',.05+rand()*.13);
    // A bay is six metres. Oil and dirt gather under where the engine stands, and along the bench.
    for(let j=0;j<8;j++){
      const x=(j+.5)*w/8;
      for(let i=0;i<9;i++)blot(c,x+(rand()-.5)*60,h*(.50+rand()*.24),4+rand()*17,'18,13,9',.14+rand()*.26,1.2,1);
      for(let i=0;i<34;i++){c.fillStyle='rgba(14,11,9,'+(.2+rand()*.45)+')';c.beginPath();c.ellipse(x+(rand()-.5)*88,h*(.12+rand()*.8),.5+rand()*1.7,.5+rand()*1.4,rand()*3,0,7);c.fill()}
      blot(c,x,h*.115,58,'16,15,14',.3,1.2,.32)
    }
    // The walk along the doors is worn paler.
    const lane=c.createLinearGradient(0,h*.80,0,h);lane.addColorStop(0,'rgba(196,192,182,0)');lane.addColorStop(.6,'rgba(196,192,182,.13)');lane.addColorStop(1,'rgba(196,192,182,.05)');c.fillStyle=lane;c.fillRect(0,h*.8,w,h*.2)
  });
  patina.name='Floor wear';
  const rubberMarks=canvasMap(256,512,(c,w,h)=>{
    c.fillStyle='#000';c.fillRect(0,0,w,h);
    c.strokeStyle='#ccc';c.lineCap='round';
    for(const a of [47,209])for(let k=0;k<140;k++){
      c.globalAlpha=.012+rand()*.09;c.lineWidth=rand()*2.5;
      const x=a+rand()*19-9,y0=rand()*220,y1=310+rand()*200;
      c.beginPath();c.moveTo(x-8,y0);c.bezierCurveTo(x+11,230,x,290,x+rand()*16-8,y1);c.stroke();
    }
    for(let i=0;i<100;i++){
      c.globalAlpha=.04+rand()*.27;c.lineWidth=rand()*2;
      c.beginPath();c.arc(rand()*w,rand()*h,rand()*43,0,rand()*1.6);c.stroke();
    }
    c.fillStyle='#b0b0b0';
    for(let j=0;j<23;j++){
      let x=50+rand()*160,y=80+rand()*355;
      for(let i=0;i<5;i++){
        c.globalAlpha=.08+rand()*.45;
        c.beginPath();c.ellipse(x+rand()*12,y+rand()*11,1+rand()*2,1+rand()*3,rand(),0,2*pi);c.fill();
      }
    }
  });
  rubberMarks.colorSpace=T.NoColorSpace;
  const marks=new T.MeshBasicMaterial({alphaMap:rubberMarks,color:0x150f0b,transparent:true,opacity:.32,depthWrite:false});
  // The bays hold their benches, lamps, doors and floor marks. Lifts, hoses, drains, tire machines,
  // carts, jacks, hand tools and cars stood here as simple shapes. Kev's rule of 2026-12-25: a tool,
  // a car part or a piece of shop equipment is accurate to the real one, or it is not there.
  // The bench on the back wall: garages-bench.js, to a maker's published sizes. One set of shapes serves all 32.
  const brushed=canvasMap(1024,256,(c,w,h)=>{
    c.fillStyle='#d2d4d5';c.fillRect(0,0,w,h);
    for(let i=0;i<5200;i++){c.globalAlpha=.03+rand()*.09;c.fillStyle=rand()<.5?'#ffffff':'#8d9194';c.fillRect(rand()*w-90,rand()*h,40+rand()*320,.5+rand()*.6)}
    for(let i=0;i<70;i++){c.globalAlpha=.03+rand()*.07;c.strokeStyle='#6d7174';c.lineWidth=.4+rand()*.5;const x=rand()*w,y=rand()*h;c.beginPath();c.moveTo(x,y);c.lineTo(x+(rand()-.5)*60,y+(rand()-.5)*34);c.stroke()}
    c.globalAlpha=1
  });
  const stainless=new T.MeshStandardMaterial({map:brushed,metalness:1,roughness:.33});stainless.name='Brushed stainless';
  const holes=canvasMap(64,64,(c,w,h)=>{c.fillStyle='#4a4e52';c.fillRect(0,0,w,h);const g=c.createRadialGradient(32,31,0,32,31,11);g.addColorStop(0,'#050607');g.addColorStop(.72,'#0a0c0d');g.addColorStop(.86,'#24272a');g.addColorStop(1,'rgba(74,78,82,0)');c.fillStyle=g;c.fillRect(16,16,32,32);c.strokeStyle='rgba(190,196,200,.5)';c.lineWidth=1.4;c.beginPath();c.arc(32,32,10.2,.5,2.6);c.stroke()});
  const perforated=new T.MeshStandardMaterial({map:holes,roughness:.5,metalness:.1});perforated.name='Perforated panel';
  const glowing=new T.MeshBasicMaterial({color:0xfff1dc});glowing.name='LED warm bench';
  const bench=rearBench(T,{red:mat(0x87141a,.27,0),charcoal:mat(0x3b3e42,.42,.05),black:mat(0x16181a,.36,.1),label:mat(0xd9dadb,.3,0),steel:stainless,panel:perforated,light:glowing});
  function workbench(p,x){
    block(p,x,-52.31,3.7,.72);
    for(const [g,m] of bench)mesh(p,g,m,x,0,-52.66)
  }
  // A bay without a lift. The number, the place and the door are still the bay's own.
  function emptyBay(p,x,n) {
    const z=-40.5,g=new T.Group();g.name='Bay '+n;g.position.set(x,0,z);g.userData.dynamic=true;p.add(g);
    const spot=new T.Vector3(x,0,-37.2).applyMatrix4(p.matrixWorld);
    result.push({x:spot.x,z:spot.z,number:n,group:g,occupied:false,fitted:false,shade:null});
  }
  const vent=print(192,128,(c,w,h)=>{
    c.fillStyle='#14202a';c.fillRect(0,0,w,h);
    for(let i=3;i<h;i+=8){
      c.fillStyle='#334451';c.fillRect(0,i,w,4);
      c.fillStyle='#71808b';c.fillRect(0,i,w,1);
    }
    c.fillStyle='#15232e';c.fillRect(91,0,7,h);
  });
  function shutter(p,x,j){
    const z=-35.849;
    // Raised, segmented sectional door, torsion tube, trolley and frame brackets.

    for(const d of [-1,1]){

      box(p,x+2.584*d,5.224,z-1.73,.042,1.123,.049,iron);
      box(p,x+2.62*d,1.014,-33.489,.168,.191,.083,rubber);
      box(p,x+2.621*d,1.038,-33.437,.116,.072,.026,j%3===0?accent:led);
    }
    box(p,x,4.931,z-.144,.079,.103,5.54,iron);
    box(p,x,5.268,z-2.886,.098,.819,.078,frame);
    box(p,x,4.922,z-2.806,.414,.246,.613,chrome);
    box(p,x,4.806,z-2.568,.345,.098,.113,led);
    box(p,x,4.971,-33.748,4.979,.052,.055,chrome);
    box(p,x,4.973,-33.751,2.178,.134,.136,iron);
  }
  function exterior(p,i){
    // Flush transom glazing and shallow ventilated metal fins on the upper side walls.
    for(const d of [-1,1]){
      box(p,24.047*d,4.821,-42.945,.095,2.182,17.946,iron);
      box(p,24.102*d,4.799,-42.945,.048,1.974,17.714,glazing);
      box(p,24.185*d,5.956,-42.945,.51,.077,18.226,frame);
      box(p,24.185*d,3.732,-42.945,.381,.078,18.067,frame);
      for(let l=-6;l<=6;l++)box(p,d*24.181,4.861,-42.945+l*1.478,.295,2.047,.067,frame,d*.264);
      box(p,24.073*d,2.258,-43,.19,.087,19.998,enamel);
      box(p,24.05*d,.416,-43,.161,.821,19.98,frame);
      box(p,24.262*d,3.799,-36.579,.294,7.68,2.126,navy);
      box(p,24.438*d,3.799,-37.533,.052,7.689,.103,enamel);
      label(p,'ABCD'[i],d*24.439,5.872,-36.58,1.627,1.969,d*pi/2);
      label(p,'GARAGE',d*24.439,4.738,-36.58,1.582,.368,d*pi/2);
      box(p,24.41*d,4.241,-36.58,.169,.054,1.762,led);
      block(p,24.19*d,-36.58,.544,2.157);
      // Scupper drains, strapped downpipes and exterior exhaust louvers.
      for(const z of [-39.615,-46.354,-52.585]){
        cyl(p,d*24.223,3.596,z,.095,.095,7.153,iron,10);
        for(let y of [.82,3.263,6.21])box(p,d*24.165,y,z,.388,.098,.242,frame);
        box(p,d*24.143,7.236,z,.464,.485,.462,iron);
      }
      for(let z of [-44.871,-49.435]){
        box(p,24.066*d,1.565,z,.15,1.125,1.741,frame);
        panel(p,24.157*d,1.565,z,1.627,1.031,vent,d*pi/2);
      }
      if(!stacked)for(let k of [0,1]){
        const x=d*(11.984+k*7.993),z=-43.418;
        box(p,x,8.114,z,3.037,1.33,1.512,frame);
        box(p,x,8.809,z,3.114,.158,1.636,iron);
        panel(p,x,8.462,z+.767,2.819,.483,vent);
        for(const dx of [-.704,.704]){
          cyl(p,x+dx,8.929,z,.584,.584,.12,rubber,14);
          for(let n=-3;n<=3;n++)box(p,x+dx,9.005,z+n*.15,2*Math.sqrt(.59*.59-(n*.15)**2),.029,.026,chrome);
        }
      }
    }
    // A pair of trunk lines above the workbenches with red drop valves.
    for(let y of [4.88,5.26]){
      box(p,0,y,-49.565,47.384,.082,.082,y>5?iron:deepRed);
      for(let x=-18;x<=18;x+=6)box(p,x,y,-49.565,.126,.14,.158,chrome);
    }
    for(let x=-18;x<=18;x+=6){
      box(p,x,5.353,-49.565,.04,1.013,.04,frame);
      box(p,x,4.054,-49.565,.041,1.663,.041,deepRed);
      cyl(p,x,3.267,-49.565,.068,.068,.131,brass,8);
    }
    for(let z of [-42.245,-47.168]){
      box(p,0,6.463,z,47.668,.466,.559,iron);
      for(let x=-22;x<=22;x+=2)box(p,x,6.463,z,.041,.5,.599,chrome);
    }
  }
  const gable = [-1,1].map(d=>{
    const geo=new T.BufferGeometry();
    geo.setAttribute('position',new T.Float32BufferAttribute([0,0,0,0,1.33,0,0,0,-6.67],3));
    geo.setIndex(d===1?[0,2,1]:[0,1,2]);geo.computeVertexNormals();
    return geo;
  });
  const hallNames=['SERVICE & REPAIR','DIAGNOSTICS','PERFORMANCE','RESTORATION'];
  function shell(p,i) {
    box(p,0,-.079,-43,48,.164,20,finish(epoxy,8,20/6,.47));
    // Rear wall: masonry to above the benches, then black-framed window lights.
    box(p,0,1.75,-52.83,47.91,3.5,.34,finish(blocks,47.91/3.2,3.5/1.6,.84));
    box(p,0,6.95,-52.83,47.91,.5,.34,finish(blocks,47.91/3.2,.5/1.6,.84));
    block(p,0,-52.83,47.91,.34);
    for(let j=0;j<=8;j++)box(p,-24+6*j,5.1,-52.83,.62,3.2,.34,finish(blocks,.62/3.2,3.2/1.6,.84));
    for(let j=0;j<8;j++){
      const cx=-21+6*j;
      panel(p,cx,5.1,-52.83,5.38,3.2,daylight);
      for(const dx of [-2.69,-.9,.9,2.69])box(p,cx+dx,5.1,-52.83,.085,3.2,.16,sash);
      for(const y of [3.52,4.57,5.63,6.68])box(p,cx,y,-52.83,5.38,.085,.16,sash);
    }
    for(const d of [-1,1]){
      wall(p,d*23.834,-42.99,.332,7.2,19.94);
      box(p,d*23.64,.167,-43,.072,.319,19.6,rubber);
      box(p,d*23.632,2.026,-43,.086,.091,19.6,enamel);
      box(p,d*23.632,2.143,-43,.086,.026,19.6,porcelain);
      box(p,d*23.619,4.799,-43,.12,1.994,17.72,reveal);
      box(p,d*23.538,4.799,-43,.073,1.817,17.55,glazing);
      box(p,d*23.487,4.943,-43,.042,.066,17.57,iron);
      for(let j=0;j<=12;j++)box(p,d*23.49,4.807,-51.77+j*1.462,.06,1.884,.069,frame);
      // Steel corner fins frame the cantilever and the masonry.
      box(p,d*23.873,3.709,-33.368,.53,7.412,1.57,frame);
      box(p,d*23.873,3.715,-32.563,.395,6.991,.09,navy);
      box(p,d*23.873,3.758,-32.51,.07,6.727,.017,accent);
      box(p,d*23.813,6.897,-43,.515,.784,20.3,navy);
      box(p,d*24.075,6.533,-43,.035,.038,20.3,brass);
    }
    box(p,0,.145,-52.632,47.56,.278,.073,rubber);
    box(p,0,3.159,-52.63,47.56,.121,.079,enamel);
    box(p,0,3.297,-52.63,47.56,.03,.079,porcelain);
    if(stacked){
      box(p,0,7.391,-43,48.01,.336,20.03,iron);
      // The underside of the floor above: painted steel deck, a rib every six inches, sheets lapped every three feet.
      panel(p,0,7.216,-43,47.6,19.94,decking,0,pi/2);
    }
    // Dirt and wear: at the foot of the walls, at hand height, and in broad patches over the floor.
    for(const d of [-1,1])panel(p,d*23.662,1.92,-43,19.5,3.3,scuffed,-d*pi/2);
    for(let k=0;k<3;k++)panel(p,-15.9+k*15.9,1.92,-52.655,15.9,2.4,scuffed);
    panel(p,0,.0165,-43,47.4,19.4,patina,0,-pi/2);
    // Three sawtooth roof sections with high-level glazing.
    if(!stacked)for(let j=0;j<3;j++){
      const z=-33-j*6.67;
      const roof=box(p,0,7.812,z-3.328,48.39,.178,6.89,iron);
      roof.rotation.x=-Math.atan2(1.324,6.67);
      box(p,0,7.826,z,48.18,1.28,.076,glazing);
      box(p,0,8.48,z,48.41,.16,.254,frame);
      box(p,0,7.175,z,48.4,.24,.22,frame);
      for(let q=-24;q<=24;q+=2)box(p,q,7.79,z+.02,.083,1.363,.132,iron);
      for(const d of [-1,1]){
        const end=new T.Mesh(gable[(d+1)/2],frame);end.position.set(d*24,7.15,z);p.add(end);
      }
    }
    // Trusses double as the rails for bay illumination.
    for(let j=0;j<=8;j++){
      const x=-24+j*6;
      if(j>0&&j<8){
        wall(p,x,-33.395,.595,5.659,.79);
        box(p,x,2.767,-32.952,.431,5.482,.118,frame);
        box(p,x,.543,-32.879,.388,.984,.049,navy);
        box(p,x,3.644,-32.879,.081,2.79,.045,led);
        box(p,x,2.735,-51.935,.171,5.454,.314,frame);
        block(p,x,-51.935,.171,.314);
        box(p,x,2.442,-34.446,.153,4.736,.179,iron);
        block(p,x,-34.446,.175,.186);
        shadow(p,x,-33.456,1.58,2.28,.65);
      }
      box(p,x,5.87,-42.911,.201,.277,19.99,truss);
      box(p,x,7.087,-42.911,.181,.187,19.99,truss);
      beam(p,[x,5.84,-32.97],[x,5.543,-31.214],.108,frame);
      for(let k=0;k<10;k++)beam(p,[x,5.875+1.2*(k%2),-32.93-1.994*k],[x,7.075-1.2*(k%2),-34.924-1.994*k],.091,truss);
    }
    // A continuous overhang, restrained copper shadow line and inset white sign.
    box(p,0,5.266,-33.16,48.01,.369,.445,frame);
    box(p,0,5.069,-32.908,47.78,.052,.105,accent);
    box(p,0,5.652,-32.323,48.65,.209,2.697,overhead);
    box(p,0,5.636,-31.006,48.703,.331,.135,navy);
    box(p,0,5.478,-30.934,48.673,.033,.058,brass);
    box(p,0,6.617,-32.892,48.31,1.902,.468,navy);
    box(p,0,7.581,-32.885,48.76,.137,.678,iron);
    for(const d of [-1,1]) {
      box(p,d*17.306,6.591,-32.632,13.005,1.501,.166,glazing);
      box(p,d*17.306,6.845,-32.538,13.005,.051,.074,frame);
      for(let q=0;q<=9;q++)
        box(p,d*(10.81+q*1.438),6.591,-32.521,.082,1.598,.117,frame);
    }
    box(p,0,6.699,-32.374,21.171,2.053,.742,frame);
    box(p,0,6.703,-31.972,20.978,1.896,.083,navy);
    box(p,0,7.713,-32.019,21.603,.129,.803,iron);
    box(p,-7.513,6.677,-31.902,.058,1.165,.065,enamel);
    label(p,'ABCD'[i],-8.972,6.686,-31.88,1.233,1.296);
    label(p,i===0?'CHAMPION UNIVERSITY':hallNames[i],1.372,6.667,-31.881,i===0?14.92:12.3,1.147);
    label(p,'CHAMPION UNIVERSITY',0,1.95,-53.04,17.754,1.282,pi);
    box(p,0,.95,-53.04,17.73,.093,.035,enamel);
  }

  for(let i=0;i<4;i++){
    const p=new T.Group();p.name='Garage '+'ABCD'[i];p.rotation.y=i*pi/2;scene.add(p);p.updateMatrixWorld(true);
    shell(p,i);exterior(p,i);
    const addDoor=buildDoors(p,i*pi/2);
    for(let j=0;j<8;j++){
      const n=i*8+j+1,x=-21+6*j, bay=String(n).padStart(2,'0');
      workbench(p,x);emptyBay(p,x,n);shutter(p,x,j);
      result.at(-1).door=addDoor(j,x);
      panel(p,x+rand()*.13-.065,.022,-39.154,2.52,9.4+rand()*1.38,marks,(rand()-.5)*.061,-pi/2);
      box(p,x,4.829,-33.33,5.417,.477,.626,iron);
      box(p,x,4.781,-32.993,5.23,.378,.053,navy);
      box(p,x,4.813,-32.913,1.218,.609,.135,navy);
      label(p,bay,x,4.812,-32.84,.791,.485);
      for(const d of [-1,1]) {
        // Door tracks, edge protection and lane markings
        box(p,x+d*2.588,2.354,-33.59,.111,4.681,.151,iron);
        box(p,x+d*2.588,4.675,-35.953,.111,.125,4.892,iron);
        box(p,x+d*2.492,.009,-40.473,.048,.01,13.04,paint);
        box(p,x+d*2.115,.009,-33.962,.785,.01,.048,paint);
      }
      // Black dome pendants with warm lamps hang over the middle of each bay.
      for(const z of [-39.76,-44.13,-48.74]){
        box(p,x,6.2,z,.022,1.66,.022,iron);
        cyl(p,x,5.25,z,.1,.52,.36,shade,24);
        cyl(p,x,5.062,z,.46,.46,.014,led,20);
      }
      box(p,x,.009,-33.345,5.331,.015,.207,rubber);
      box(p,x,.017,-33.345,5.279,.009,.102,iron);
      box(p,x,5.498,-31.536,4.165,.046,.081,led);
      shadow(p,x,-33.372,7.642,3.71,.329);
    }
  }
  return result;
}
