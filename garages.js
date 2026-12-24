// Four radial training halls. Local +Z points toward the commons. Units are meters.
import {doorShop} from './doors.js?v=32cbc02f';
export function buildGarages(api) {
  const {T,scene,box,cyl,label,mat,block,shadow,car}=api;
  const buildDoors=doorShop(api);
  const result = [], pi = Math.PI;
  // Classroom floors or the headquarters sit on a flat deck above every hall.
  const stacked = true;
  let seed = 528;
  const rand = () => ((seed = (Math.imul(seed,1664525)+1013904223) >>> 0) / 4294967296);
  const navy=mat(0x0c1923,.55,.15), reveal=mat(0x09131b), iron=mat(0x475661,.42,.64),
        frame=mat(0x253747,.44,.4), enamel=mat(0xd91b2a,.25,.29), deepRed=mat(0x8d1019,.38,.25),
        chrome=mat(0xbdc6c9,.26,.78), rubber=mat(0x171d21,.8),
        brass=mat(0xbe9156,.41,.58), porcelain=mat(0xd1d5d1), paint=mat(0xe4dccd,.65),
        glazing=mat(0x385265,.13,.53), overhead=mat(0x5f6c74,.72,.06);
  const led=new T.MeshBasicMaterial({color:0xffe1b0}), accent=new T.MeshBasicMaterial({color:0xffc48c});
  const shade=mat(0x0b0e12,.48,.5), sash=mat(0x0a0d11,.44,.52);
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
  const scope=new T.MeshBasicMaterial({map:canvasMap(512,276,(ctx,w,h)=>{
    ctx.fillStyle='#0a1929';ctx.fillRect(0,0,w,h);
    ctx.fillStyle='#253a49';ctx.fillRect(0,0,w,40);
    ctx.font='bold 17px sans-serif';ctx.fillStyle='white';ctx.fillText('CHAMPION   /   DIAGNOSTICS',16,26);
    ctx.fillStyle='#5fc0ae';ctx.fillRect(468,15,24,10);
    ctx.fillStyle='#233747';
    for(let i=20;i<w;i+=26)ctx.fillRect(i,58,1,200);
    for(let i=60;i<h;i+=25)ctx.fillRect(20,i,470,1);
    for(let i=0;i<2;i++){
      ctx.beginPath();ctx.lineWidth=3;ctx.strokeStyle=i?'#ffbd78':'#77d9cc';
      for(let x=21;x<490;x++){
        let y= i ? ((x+38)%82<37?190:240) : 108+31*Math.sin(x*.077)*(.6+rand()*.45);
        ctx.lineTo(x,y);
      }
      ctx.stroke();
    }
  })});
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
  const coated=(a,b,c)=>print(256,256,(ctx,w,h)=>{
    const g=ctx.createLinearGradient(0,0,w,0);
    [[0,b],[.02,c],[.057,a],[.68,a],[.956,b],[.978,c],[1,b]].forEach(([x,col])=>g.addColorStop(x,col));
    ctx.fillStyle=g;ctx.fillRect(0,0,w,h);
    for(let i=0;i<54;i++){
      ctx.fillStyle=i%3?'#35171d59':'#ded1b665';
      ctx.fillRect((i%2?3:252)+8*(rand()-.5),rand()*h,.9+rand()*3,rand()*2);
    }
    grit(ctx,w,h,14,.008);
  });
  const enamelSkin=coated('#cc1524','#881420','#e84145');
  const darkSkin=coated('#313e47','#17232a','#4a5965');
  const pegboard=print(512,192,(ctx,w,h)=>{
    const g=ctx.createLinearGradient(0,0,0,h);
    [[0,'#495562'],[.27,'#252e35'],[1,'#10181c']].forEach(([x,col])=>g.addColorStop(x,col));
    ctx.fillStyle=g;ctx.fillRect(0,0,w,h);
    for(let j=4;j<h;j+=7)for(let i=4;i<w;i+=7){
      ctx.fillStyle='#798187';ctx.fillRect(i,j+1,2,2);ctx.fillStyle='#070e13';ctx.fillRect(i,j,2,2);
    }
  });
  const branding=print(128,512,(c,w,h)=>{
    c.fillStyle='#101b25';c.fillRect(0,0,w,h);c.translate(0,h);c.rotate(-pi/2);
    c.fillStyle='#ef2a36';c.fillRect(0,1,h,6);
    c.fillStyle='white';c.font='italic 900 81px sans-serif';c.textAlign='center';c.fillText('CHAMPION',256,96,464);
    grit(c,w,h,8,.005);
  });
  const oil=print(256,100,(c,w,h)=>{
    c.fillStyle='#142029';c.fillRect(0,0,w,h);c.fillStyle='#f5f4ee';c.font='bold 45px sans-serif';c.fillText('USED OIL',11,56,233);
    c.fillStyle='#d01926';c.fillRect(0,66,w,34);c.fillStyle='white';c.font='bold 21px sans-serif';c.fillText('RECOVERY',63,92);
  });
  const safety=print(128,192,(c,w,h)=>{
    c.fillStyle='white';c.fillRect(0,0,w,h);c.fillStyle='#c90c1a';c.fillRect(0,0,w,32);
    c.fillStyle='white';c.font='900 22px sans-serif';c.fillText('WARNING',5,25,119);
    c.fillStyle='#111214';c.fillRect(11,42,106,50);
    c.fillStyle='#ffcc35';c.beginPath();c.moveTo(65,44);c.lineTo(92,90);c.lineTo(38,90);c.fill();
    c.fillStyle='black';c.font='bold 32px sans-serif';c.fillText('!',59,83);
    c.font='bold 12px sans-serif';c.fillText('PINCH HAZARD',11,112);
    c.font='bold 11px sans-serif';c.fillText('KEEP CLEAR',12,132);c.fillText('OF MOVING PARTS',12,146,105);
    c.fillRect(10,156,106,2);for(let x=12;x<115;x+=4)c.fillRect(x,165,1+rand()*2,18);
  });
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
  const hoseGeo=new Map();
  function tube(p,x,y,z,id,pts,radius,material,segments=14,angle=0) {
    if(!hoseGeo.has(id)){
      const path=new T.CatmullRomCurve3(pts.map(pt=>new T.Vector3(...pt)));
      hoseGeo.set(id,new T.TubeGeometry(path,segments,radius,5,false));
    }
    const o=new T.Mesh(hoseGeo.get(id),material);o.position.set(x,y,z);o.rotation.y=angle;p.add(o);return o;
  }
  function bolt(p,x,y,z){
    cyl(p,x,y,z,.023,.023,.035,chrome,6);
  }
  // Pneumatic reels and drop lines hang at the frame, outside the lift path.
  function services(p,x,j) {
    const z=-41.07;
    box(p,x,5.512,z,.077,.492,.151,iron);
    cyl(p,x,5.202,z,.274,.274,.18,rubber,16).rotation.z=pi/2;
    for(const dx of [-.1,.1]){
      cyl(p,x+dx,5.202,z,.317,.317,.038,deepRed,16).rotation.z=pi/2;
      cyl(p,x+dx*1.24,5.202,z,.092,.092,.051,chrome,10).rotation.z=pi/2;
    }
    tube(p,x,5.202,z,'drop',[[0,0,.272],[0,-1.05,.24],[.04,-2.633,.275],[.025,-3.221,.169]],.018,rubber,6);
    cyl(p,x+.027,2.036,z+.178,.048,.048,.067,enamel,8);
    cyl(p,x+.025,1.927,z+.169,.028,.028,.137,brass,8);
    if(j%2===0){
      // A small hand-held pneumatic impact, still connected to the drop.
      box(p,x+.025,1.792,z+.169,.073,.161,.076,deepRed);
      cyl(p,x+.025,1.695,z+.18,.072,.072,.216,iron,10).rotation.x=pi/2;
      cyl(p,x+.025,1.695,z+.323,.027,.027,.095,chrome,8).rotation.x=pi/2;
    }
  }
  // Drawers, castors, brushed trim and recessed pulls face the center aisle.
  function workbench(p,x,n) {
    const z=-50.92;
    shadow(p,x,z,4.95,2.4,.78);
    block(p,x,z,4.26,.86);
    box(p,x,1.66,z-.38,4.2,1.23,.085,pegboard);
    box(p,x,1.62,z-.761,4.17,2.36,.748,frame);
    for(const dx of [-2.074,2.074])box(p,x+dx,1.66,z-.101,.095,1.23,.572,deepRed);
    box(p,x-.9,1.623,z-.263,.141,.236,.235,iron);
    box(p,x,.56,z,4.25,.9,.79,enamel);
    box(p,x,.11,z,4.12,.14,.68,rubber);
    box(p,x,1.05,z,4.36,.082,.92,chrome);
    box(p,x,1.09,z,4.36,.025,.92,iron);
    box(p,x,2.49,z-.14,4.28,.61,.56,enamel);
    box(p,x,2.207,z+.16,4.12,.037,.05,chrome);
    box(p,x,2.15,z+.03,3.98,.04,.072,led);
    for(let j=-1;j<=1;j++){
      box(p,x+j*1.4,.55,z+.404,1.36,.839,.026,deepRed);
      for(let row=0;row<5;row++){
        const y=.93-row*.144;
        box(p,x+j*1.4,y-.057,z+.43,1.335,row===4?.209:.128,.035,enamelSkin);
        box(p,x+j*1.4,y,z+.465,1.313,.027,.048,chrome);
      }
      box(p,x+j*1.4,2.5,z+.151,1.37,.533,.022,deepRed);
      box(p,x+j*1.4,2.5,z+.167,1.34,.511,.02,enamelSkin);
      box(p,x+j*1.4,2.32,z+.199,.42,.032,.038,chrome);
    }
    // Monitor and a hanging tool rail under the overhead cabinets.
    box(p,x-.9,1.625,z-.11,1.36,.76,.115,rubber);
    box(p,x-.9,1.63,z-.046,1.28,.69,.018,(n%4===0||n>=9&&n<17)?scope:glazing);
    box(p,x-.9,1.315,z+.011,.08,.009,.017,accent);
    box(p,x+.966,1.879,z-.293,1.73,.066,.044,iron);
    for(let i=0;i<7;i++){
      if((i+n)%7===4) continue;
      const xx=x+.31+i*.21,h=.31+i*.038;
      box(p,xx,1.91-h*.5,z-.245,.036,h,.033,chrome);
      cyl(p,xx,1.91-h,z-.245,.042,.042,.043,i>3?enamel:chrome,8).rotation.x=pi/2;
    }
  }
  function drain(p,x,z){
    shadow(p,x,z,.99,.98,.78);block(p,x,z,.61,.61);
    cyl(p,x,.401,z,.234,.23,.555,enamelSkin,18);
    cyl(p,x,.69,z,.115,.234,.097,enamel,18);
    cyl(p,x,.153,z,.24,.219,.085,deepRed,18);
    cyl(p,x,.76,z,.077,.082,.129,iron,12);
    cyl(p,x,1.061,z,.033,.033,.564,chrome,10);
    cyl(p,x,1.37,z,.305,.061,.156,enamel,24);
    cyl(p,x,1.462,z,.311,.31,.048,deepRed,24);
    cyl(p,x,1.488,z,.291,.291,.012,rubber,24);
    cyl(p,x,1.499,z,.063,.063,.009,chrome,10);
    for(const dx of [-.158,.158])for(const dz of [-.158,.158])
      cyl(p,x+dx,.071,z+dz,.065,.065,.053,rubber,8).rotation.z=pi/2;
    box(p,x+.19,.844,z,.036,.562,.033,iron);
    box(p,x+.19,1.114,z,.054,.04,.319,rubber);
    panel(p,x,.509,z+.234,.256,.099,oil);
    tube(p,x,0,z,'suction',[[.077,.744,.11],[.215,.657,.149],[.309,.239,.112],[.332,.261,-.089],[.285,.731,-.16],[.197,1.035,-.081]],.015,rubber,12);
    cyl(p,x+.072,.754,z+.096,.033,.033,.082,brass,8);
    box(p,x+.107,.791,z+.095,.125,.026,.028,deepRed);
    cyl(p,x-.136,.694,z+.095,.052,.052,.049,chrome,10).rotation.x=pi/2;
    cyl(p,x-.136,.694,z+.121,.044,.044,.007,porcelain,10).rotation.x=pi/2;
    box(p,x-.131,.702,z+.127,.005,.031,.003,iron).rotation.z=-.7;
  }
  const carPaint=[0x9c1421,0x2b495a,0xe4cdb0,0x747d85,0x194437,0xac4325,0xc9cbcd,0x1a2933];
  function lift(p,x,n) {
    const z=-40.5,g=new T.Group();g.name='Lift '+n;g.position.set(x,0,z);g.userData.dynamic=true;p.add(g);
    const occupied=(n-1)%3===0 || n===8;
    let shade=null;
    if(occupied){
      car(g,0,.006,0,0,(n-1)%4,carPaint[(n-1)%carPaint.length]);
      // Only the body and arms travel upward. The projected contact stays on the slab.
      const footprint=new T.Group();footprint.userData.dynamic=true;
      footprint.position.set(x,0,z);p.add(footprint);
      const body=shadow(footprint,0,0,3.64,6.25,.68);
      if(body){
        body.material=body.material.clone();
        const patches=new T.Group();footprint.add(patches);
        let shared;
        for(const d of [-1,1])for(const e of [-1,1]){
          const spot=shadow(patches,d*.812,e*1.392,.631,1.04,.78,.018);
          spot.material=shared??=spot.material.clone()
        }
        shade=height=>{
          const t=height/1.55;
          shared.opacity=.78*Math.max(0,1-5*t);
          body.material.opacity=.86-.62*t;
          body.scale.set(3.64+t*1.7,6.25+t*1.36,1)
        }
      }
      block(p,x,z,1.97,4.76);
    }
    for(const side of [-1,1]){
      const dx=1.598*side,px=x+dx;
      block(p,px,z,.431,.531);shadow(p,px,z,1.14,1.25,.65);
      box(p,px,.048,z,.553,.084,.623,iron);
      box(p,px,2.171,z,.295,4.226,.371,enamelSkin);
      for(let i of [-1,1]){
        for(let k of [-1,1])bolt(p,px+.204*i,.105,z+.243*k);
        box(p,px+.126*i,2.178,z+.189,.026,4.113,.035,enamel);
      }
      box(p,px,2.231,z+.19,.202,3.894,.016,deepRed);
      box(p,px-side*.15,2.08,z,.042,3.924,.212,iron);
      box(p,px-side*.188,2.061,z,.032,3.871,.054,chrome);
      box(p,px,4.299,z,.333,.136,.409,deepRed);
      panel(p,px,3.4,z+.21,.183,.737,branding);
      panel(p,px,.781,z+.211,.146,.223,safety);
      panel(p,px,1.578,z+.209,.117,.18,safety);
      box(g,dx-side*.215,.464,0,.172,.793,.371,enamel);
      for(const end of [-1,1]){
        const a=[dx-side*.238,.123,.14*end],b=[.758*side,.123,.974*end];
        beam(g,a,[.972*side,.123,.73*end],.143,deepRed);
        beam(g,[1.036*side,.123,.639*end],b,.104,iron);
        cyl(g,b[0],.186,b[2],.093,.093,.149,rubber,10);
        cyl(g,a[0],.207,a[2],.073,.073,.058,chrome,10);
      }
    }
    box(p,x,4.195,z,3.19,.221,.302,enamel);
    box(p,x,3.979,z,2.891,.047,.068,iron);
    box(p,x+1.84,1.952,z,.204,.262,.191,frame);
    cyl(p,x+1.846,2.158,z,.106,.106,.206,rubber,12);
    cyl(p,x+1.846,2.265,z,.088,.088,.064,iron,12);
    tube(p,x+1.841,0,z,'hydraulic',[[0,1.937,.084],[.17,1.914,.136],[.19,1.52,.151],[.164,1.139,.14],[.011,1.032,.116],[-.107,1.136,.064]],.016,rubber,11);
    cyl(p,x+1.834,1.725,z,.091,.091,.207,iron,12);
    box(p,x+1.867,1.366,z,.235,.554,.242,rubber);
    box(p,x+1.872,1.376,z+.128,.202,.406,.029,iron);
    for(let i=0;i<2;i++)
      cyl(p,x+1.872,1.463-i*.164,z+.164,.046,.046,.048,i?enamel:led,10).rotation.x=pi/2;
    const spot=new T.Vector3(x,0,-37.2).applyMatrix4(p.matrixWorld);
    result.push({x:spot.x,z:spot.z,number:n,group:g,occupied,shade});
  }

  // The rounded tire profile has an open bore and recessed circumferential ribs.
  const profile=[[.204,-.056],[.209,-.098],[.249,-.114],[.284,-.115],[.32,-.103],[.327,-.077],[.327,-.033],[.322,-.025],[.327,-.016],[.327,.016],[.322,.025],[.327,.033],[.327,.077],[.32,.103],[.284,.115],[.249,.114],[.209,.098],[.204,.056],[.204,-.056]];
  const tireGeo=new T.LatheGeometry(profile.map(([r,h])=>new T.Vector2(r,h)),20);
  function tire(p,x,y,z,standing=false){
    const o=new T.Mesh(tireGeo,rubber);o.position.set(x,y,z);
    if(standing)o.rotation.z=pi/2;p.add(o);return o;
  }
  function tireShop(p,x,j){
    const z=-45.931;
    block(p,x,z,1.233,1.135);shadow(p,x,z,2.13,1.95,.74);
    box(p,x,.4,z,.837,.776,.755,enamelSkin);
    box(p,x,.095,z,.886,.116,.815,rubber);
    for(let v=-1;v<=1;v++){
      box(p,x+.204*v,.14,z+.435,.115,.043,.267,iron).rotation.x=.28;
      box(p,x+.204*v,.118,z+.549,.126,.046,.093,rubber);
    }
    box(p,x,.757,z,.87,.097,.766,deepRed);
    if(j%2===0) {
      // Swing-arm changer, four clamping jaws and a bead-breaker shoe.
      cyl(p,x,.85,z,.317,.317,.103,chrome,20);
      for(const d of [-1,1])for(const k of [-1,1]){
        box(p,x+d*.153,.922,z+k*.153,.123,.043,.065,iron,d*k*pi*.25);
        box(p,x+d*.19,.95,z+k*.19,.043,.072,.063,chrome);
      }
      box(p,x-.16,1.077,z-.473,.169,1.97,.146,enamelSkin);
      box(p,x-.16,1.941,z-.173,.168,.127,.812,deepRed);
      cyl(p,x-.162,1.694,z+.182,.037,.037,.847,chrome,10);
      box(p,x-.13,1.257,z+.184,.136,.073,.079,iron);
      cyl(p,x-.16,2.153,z+.179,.042,.042,.126,rubber,10);
      beam(p,[x+.391,.581,z-.241],[x+.629,.546,z+.211],.077,iron);
      box(p,x+.624,.427,z+.217,.211,.225,.061,chrome,-.42);
      tube(p,x,0,z,'bead',[[-.24,1.71,-.404],[-.494,1.435,-.256],[-.486,.858,-.093],[-.271,.514,.14]],.015,rubber,9);
      if(j===0)tire(p,x,1.018,z);
    }else{
      // Balancer with spin shaft, safety hood and raised control head.
      cyl(p,x+.639,.675,z,.062,.062,.674,chrome,12).rotation.z=pi/2;
      tire(p,x+.67,.675,z,true);
      cyl(p,x+.67,.675,z,.21,.21,.16,iron,14).rotation.z=pi/2;
      cyl(p,x+.786,.675,z,.09,.09,.171,chrome,12).rotation.z=pi/2;
      for(let k=-2;k<=2;k++){
        box(p,x+.671,.675+.458*Math.cos(k*.453),z+.458*Math.sin(k*.453),.41,.063,.231,darkSkin).rotation.x=k*.453;
      }
      beam(p,[x+.353,.437,z-.306],[x+.602,.954,z-.389],.071,iron);
      box(p,x-.17,1.115,z-.244,.103,.655,.089,iron);
      box(p,x-.17,1.407,z-.171,.631,.39,.105,rubber);
      panel(p,x-.17,1.407,z-.115,.579,.319,scope);
      block(p,x+.717,z,.499,.819);
    }
    const dx=x+(j%2?-1.178:1.407);
    const count=j===0?4:2;
    for(let v=0;v<count;v++)tire(p,dx+rand()*.041,.127+v*.23,z+rand()*.035);
    block(p,dx,z,.684,.684);shadow(p,dx,z,1.226,1.213,.74);
  }

  function diagnosticCart(p,x,z,angle){
    const c=new T.Group();p.add(c);c.position.set(x,0,z);c.rotation.y=angle;
    shadow(c,0,0,1.874,1.294,.71);block(c,0,0,.867,.631);
    for(const d of [-1,1]){
      box(c,d*.336,.639,0,.064,.953,.411,deepRed);
      for(const q of [-1,1])cyl(c,d*.317,.084,q*.19,.073,.073,.064,rubber,10).rotation.z=pi/2;
    }
    for(let k=0;k<3;k++){
      const y=.219+k*.39;
      box(c,0,y,0,.833,.063,.543,darkSkin);
      box(c,0,y+.054,.268,.839,.066,.031,enamel);
    }
    box(c,0,.376,-.069,.487,.21,.306,iron);
    box(c,0,.704,.006,.616,.099,.292,rubber);
    box(c,.332,1.146,-.211,.085,.34,.071,chrome);
    box(c,.087,1.373,-.219,.826,.489,.087,reveal);
    panel(c,.087,1.374,-.174,.762,.421,scope);
    box(c,0,1.061,.083,.504,.042,.219,rubber);
    box(c,.501,.936,0,.243,.051,.051,chrome);
    box(c,.61,.936,0,.051,.061,.5,rubber);
    tube(c,0,0,0,'obd',[[.365,1.265,-.216],[.526,1.111,.012],[.52,.523,.18],[.485,.377,.031],[.425,.438,-.17],[.302,.632,-.119]],.014,rubber,13);
  }

  function trolleyJack(p,x,z){
    const q=new T.Group();p.add(q);q.rotation.y=.31;q.position.set(x,0,z);
    shadow(q,0,0,1.073,1.863,.68);block(q,0,0,.502,1.299);
    for(const d of [-1,1]){
      box(q,.132*d,.119,0,.067,.151,.774,enamel).rotation.x=-.087;
      for(const f of [-1,1])cyl(q,.162*d,.079,.309*f,.069,.069,.065,rubber,10).rotation.z=pi/2;
    }
    beam(q,[0,.112,.255],[0,.244,-.276],.141,iron);
    cyl(q,0,.304,-.281,.099,.099,.082,rubber,10);
    beam(q,[0,.124,.321],[0,1.194,.814],.048,chrome);
    beam(q,[0,1.024,.736],[0,1.245,.842],.057,rubber);
    box(q,0,.141,.311,.253,.129,.17,deepRed);
  }
  function accents(p,x,j,i){
    const n=i*8+j;
    // Each hall has different stations and a few tools left in active use.
    if([0,1,5,7,16,23,30].includes(n))tireShop(p,x+(n%2?.78:-.83),n%4);
    if(i===1||[2,17,20,28].includes(n))diagnosticCart(p,x+(j%2?1.838:-1.843),j%3===0?-44.35:-46.3,j%2?-.43:.41);
    if([0,3,6,14,18,21,25,29].includes(n))trolleyJack(p,x+1.972,-43.926);
    const c=x+(j%2?1:-1)*(.662+rand()*.653);
    if(n%3!==0){
      // Aerosol cans with silver shoulders and colored caps; folded shop towel.
      for(let k=0;k<2+(n%2);k++){
        const px=c+k*.099,h=.16+rand()*.051;
        cyl(p,px,1.103+h/2,-50.811,.041,.041,h,k?chrome:enamel,8);
        cyl(p,px,1.119+h,-50.811,.035,.035,.041,k?navy:deepRed,8);
      }
      box(p,c-.374,1.119,-50.774,.286,.03,.207,frame,.09);
      box(p,c-.383,1.147,-50.786,.282,.027,.207,frame,.14);
    }else{
      box(p,c,1.175,-50.839,.481,.121,.319,rubber,.129);
      box(p,c,1.236,-50.839,.486,.04,.324,deepRed,.129);
      box(p,c,1.267,-50.839,.218,.034,.037,iron,.129);
    }
  }
  const vent=print(192,128,(c,w,h)=>{
    c.fillStyle='#14202a';c.fillRect(0,0,w,h);
    for(let i=3;i<h;i+=8){
      c.fillStyle='#334451';c.fillRect(0,i,w,4);
      c.fillStyle='#71808b';c.fillRect(0,i,w,1);
    }
    c.fillStyle='#15232e';c.fillRect(91,0,7,h);
  });
  const header=print(512,80,(c,w,h)=>{
    c.fillStyle='#0b1720';c.fillRect(0,0,w,h);c.fillStyle='#ae1a29';c.fillRect(0,0,9,h);
    c.fillStyle='white';c.font='bold italic 48px sans-serif';c.fillText('CHAMPION',30,59,275);
    c.font='bold 19px sans-serif';c.fillText('TWO POST',346,34);c.fillText('SERVICE LIFT',346,60);
    grit(c,w,h,12,.025);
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
    panel(p,x,4.188,-40.342,1.236,.192,header);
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
    if(stacked)box(p,0,7.391,-43,48.01,.336,20.03,iron);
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
      box(p,x,5.87,-42.911,.201,.277,19.99,frame);
      box(p,x,7.087,-42.911,.181,.187,19.99,frame);
      beam(p,[x,5.84,-32.97],[x,5.543,-31.214],.108,frame);
      for(let k=0;k<10;k++)beam(p,[x,5.875+1.2*(k%2),-32.93-1.994*k],[x,7.075-1.2*(k%2),-34.924-1.994*k],.091,iron);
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
      workbench(p,x,n);lift(p,x,n);accents(p,x,j,i);shutter(p,x,j);
      result.at(-1).door=addDoor(j,x);
      drain(p,x-1.974-rand()*.126,-38.31-rand()*.844);
      panel(p,x+rand()*.13-.065,.022,-39.154,2.52,9.4+rand()*1.38,marks,(rand()-.5)*.061,-pi/2);
      if(j<7) services(p,x+2.82,j);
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
