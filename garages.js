// Four radial training halls. Local +Z points toward the commons. Units are meters.
// The left half is a four-bay shop. The right half holds reception, waiting, a classroom, offices
// and restrooms. The rooms arrive from rooms.js with their light. This file builds what
// stands around them: outer walls, the sign, doors, cars on the lifts and what stops a visitor.
import {openRooms} from './rooms.js?v=0cb70d50';
import {plan} from './rooms-plan.js?v=e62914bb';
import {doorShop} from './doors.js?v=117f468a';
export function buildGarages(api) {
  const {T,scene,box,cyl,label,mat,block,shadow,car}=api;
  const buildDoors=doorShop(api);
  const result = [], pi = Math.PI;
  // Classroom floors or the headquarters sit on a flat deck above every hall.
  const stacked = true;
  let seed = 528;
  const rand = () => ((seed = (Math.imul(seed,1664525)+1013904223) >>> 0) / 4294967296);
  const navy=api.clad?.(mat(0x0c1923,.55,.15))||mat(0x0c1923,.55,.15), reveal=mat(0x09131b), iron=mat(0x475661,.42,.64),
        frame=mat(0x253747,.44,.4), enamel=mat(0xd91b2a,.25,.29), deepRed=mat(0x8d1019,.38,.25),
        chrome=mat(0xbdc6c9,.26,.78), rubber=mat(0x171d21,.8),
        brass=mat(0xcaa56a,.24,1), porcelain=mat(0xd1d5d1), paint=mat(0xe4dccd,.65),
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
  const face=new T.PlaneGeometry(1,1);
  function panel(p,x,y,z,w,h,m,ry=0,rx=0){
    const o=new T.Mesh(face,m);o.position.set(x,y,z);o.scale.set(w,h,1);
    o.rotation.set(rx,ry,0,'YXZ');p.add(o);return o;
  }
  function print(w,h,draw){
    return new T.MeshStandardMaterial({map:canvasMap(w,h,draw),metalness:.13,roughness:.44});
  }
  const vent=print(192,128,(c,w,h)=>{
    c.fillStyle='#14202a';c.fillRect(0,0,w,h);
    for(let i=3;i<h;i+=8){
      c.fillStyle='#334451';c.fillRect(0,i,w,4);
      c.fillStyle='#71808b';c.fillRect(0,i,w,1);
    }
    c.fillStyle='#15232e';c.fillRect(91,0,7,h);
  });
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
    }
  }

  const hallNames=['SERVICE & REPAIR','DIAGNOSTICS','PERFORMANCE','RESTORATION'];
  function shell(p,i) {
    box(p,0,-.13,-43,48,.06,20,iron);
    // Outer faces only. The rooms inside bring their own walls.
    for(let j=0;j<8;j++){
      const cx=-21+6*j;
      for(const [y,h] of [[1.95,3.9],[6.95,.56]])box(p,cx,y,-52.95,6,h,.12,finish(blocks,6/3.2,h/1.6,.84));
      box(p,cx-3,5.3,-52.95,1,2.76,.12,finish(blocks,1/3.2,2.76/1.6,.84))
    }
    for(const d of [-1,1]){
      box(p,d*23.91,3.6,-42.99,.18,7.2,19.94,finish(blocks,19.94/3.2,7.2/1.6,.84));
      // Steel corner fins frame the cantilever and the masonry.
      box(p,d*23.873,3.709,-32.88,.53,7.412,.6,frame);
      box(p,d*23.873,3.715,-32.563,.395,6.991,.09,navy);
      box(p,d*23.873,3.758,-32.51,.07,6.727,.017,accent);
      box(p,d*24.075,6.533,-43,.035,.038,20.3,brass)
    }
    box(p,0,7.391,-43,48.01,.336,20.03,iron);
    for(let j=1;j<8;j++){
      const x=-24+j*6;
      box(p,x,2.83,-33.1,.8,5.66,.22,finish(blocks,.8/3.2,5.66/1.6,.84));
      box(p,x,2.767,-32.952,.431,5.482,.118,frame);
      box(p,x,.543,-32.879,.388,.984,.049,navy);
      box(p,x,3.644,-32.879,.081,2.79,.045,led);
      block(p,x,-33.3,.9,.7);
      shadow(p,x,-32.9,1.58,1.4,.65)
    }
    for(let j=0;j<=8;j++)beam(p,[-24+j*6,5.84,-32.97],[-24+j*6,5.543,-31.214],.108,frame);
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


  const carPaint=[0x9c1421,0x2b495a,0xe4cdb0,0x747d85];
  function lift(p,x,n) {
    const z=-40.5,g=new T.Group();g.name='Lift '+n;g.position.set(x,0,z);g.userData.dynamic=true;p.add(g);
    // Each hall has one car in, and never in the same bay as its neighbour.
    const occupied=(n-1)%5===0;
    let shade=null;
    if(occupied){
      const v=(n-1)%4;car(g,0,.075,0,0,v,carPaint[v]);
      // The projected contact stays on the slab when the car goes up.
      const footprint=new T.Group();footprint.userData.dynamic=true;
      footprint.position.set(x,0,z);p.add(footprint);
      const body=shadow(footprint,0,0,3.64,6.25,.8,.09);
      if(body){
        body.material=body.material.clone();
        shade=height=>{
          const t=height/1.55;
          body.material.opacity=.86-.62*t;body.position.y=t>0?.02:.09;
          body.scale.set(3.64+t*1.7,6.25+t*1.36,1)
        }
      }
      block(p,x,z,1.97,4.76)
    }
    // Posts under the runways: hidden in the slab until the lift goes up.
    for(const s of [-1,1])for(const e of [-1.5,1.5])box(g,s*.8,-.80,e,.16,1.6,.16,chrome);
    const spot=new T.Vector3(x,0,-37.2).applyMatrix4(p.matrixWorld);
    result.push({x:spot.x,z:spot.z,number:n,group:g,occupied,shade});
  }
  // Halls A and C have the classroom beside the shop, B and D the reception.
  const kinds=['a','b','a','b'],halls=[];
  for(let i=0;i<4;i++){
    const p=new T.Group();p.name='Garage '+'ABCD'[i];p.rotation.y=i*pi/2;scene.add(p);p.updateMatrixWorld(true);
    halls.push(p);shell(p,i);exterior(p,i);
    for(const [x,z,w,d] of plan[kinds[i]])block(p,x+w/2,z+d/2,w,d);
    const addDoor=buildDoors(p,i*pi/2);
    for(let j=0;j<4;j++){
      const n=i*4+j+1,x=-21+6*j,bay=String(n).padStart(2,'0');
      lift(p,x,n);result.at(-1).door=addDoor(j,x,j===0);result.at(-1).hall=i;
      box(p,x,4.829,-33.08,5.2,.477,.2,iron);
      box(p,x,4.781,-32.96,5.2,.378,.053,navy);
      box(p,x,4.813,-32.913,1.218,.609,.135,navy);
      label(p,bay,x,4.812,-32.84,.791,.485);
      box(p,x,.004,-33.1,4.9,.015,.3,rubber)
    }
    // Over the glass half: what is behind it.
    for(const [title,x] of kinds[i]==='a'?[['CLASSROOM',4.5],['RECEPTION',15]]:[['RECEPTION',9],['CLASSROOM',19.4]]){
      box(p,x,4.83,-32.95,3.4,.46,.09,navy);label(p,title,x,4.83,-32.9,2.9,.33)
    }
    for(let j=0;j<8;j++){
      box(p,-21+6*j,5.498,-31.536,4.165,.046,.081,led);shadow(p,-21+6*j,-32.4,7.642,3.0,.3)
    }
  }
  // The rooms follow after the first picture of the walk. Each model serves two halls.
  result.halls=halls;
  result.rooms=async options=>{
    if(typeof Image==='undefined')return;
    const [a,b]=await Promise.all(['a','b'].map(k=>openRooms(k,options).catch(e=>{console.warn('Rooms',k,e);return null})));
    halls.forEach((p,i)=>{
      const model=kinds[i]==='a'?a:b;if(!model)return;const made=model.put(p);
      made.lifts.forEach((list,j)=>{
        const g=result[i*4+j].group;
        for(const o of list){o.position.set(21-6*j,.012,40.5);g.add(o)}
      });
      p.userData.zones=made.zones
    })
  };
  // Small things in rooms nobody can see from here are left out: rear rooms unless the visitor is in
  // that hall, furniture unless the visitor stands on that side of the campus.
  result.show=(eye,all)=>{
    let moved=false;
    halls.forEach((p,i)=>{
      const zones=p.userData.zones;if(!zones)return;
      const a=i*pi/2,x=eye.x*Math.cos(a)-eye.z*Math.sin(a),z=eye.x*Math.sin(a)+eye.z*Math.cos(a);
      const inside=Math.abs(x)<24&&z<-33&&z>-53&&eye.y<7.3,near=eye.y<9&&Math.abs(x)<40&&z<12&&z>-70;
      for(const k in zones)for(const [o,kind] of zones[k]){
        // Indoors, only what the glass and the open doors let the visitor see.
        const shop=x<.3,people=kinds[i]==='a'?'class':'lobby',other=kinds[i]==='a'?'lobby':'class';
        const seen=/^r\d/.test(k)?inside&&(!shop||k==='r0'):kind!=='prop'?eye.y<9:
          !inside?near&&k!=='corridor':k==='shop'?shop||x<(kinds[i]==='a'?9:15)||z<-44.9:k===other?!shop&&(k==='lobby'||x>14||z<-44):k===people||!shop||z<-44;
        const on=!!all||seen;
        if(o.visible!==on){o.visible=on;moved=true}
      }
    });
    return moved
  };
  return result;
}
