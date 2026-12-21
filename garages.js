// Four radial training halls. Local +Z points toward the commons. Units are meters.
export function buildGarages({T,scene,box,cyl,label,mat,block,shadow,car}) {
  const result = [], pi = Math.PI;
  let seed = 528;
  const rand = () => ((seed = (Math.imul(seed,1664525)+1013904223) >>> 0) / 4294967296);
  const navy=mat(0x0c1923,.55,.15), reveal=mat(0x09131b), iron=mat(0x475661,.42,.64),
        frame=mat(0x253747,.44,.4), enamel=mat(0xd91b2a,.25,.29), deepRed=mat(0x8d1019,.38,.25),
        chrome=mat(0xbdc6c9,.26,.78), rubber=mat(0x171d21,.8),
        brass=mat(0xbe9156,.41,.58), porcelain=mat(0xd1d5d1), paint=mat(0xe4dccd,.65),
        glazing=mat(0x385265,.13,.53), overhead=mat(0x5f6c74,.72,.06);
  const led=new T.MeshBasicMaterial({color:0xfff3de}), accent=new T.MeshBasicMaterial({color:0xffc48c});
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
      if(src===blocks){m.bumpMap=map;m.bumpScale=.016;}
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
  // Drawers, castors, brushed trim and recessed pulls face the center aisle.
  function workbench(p,x) {
    const z=-50.92;
    shadow(p,x,z,4.95,2.4,.78);
    block(p,x,z,4.26,.86);
    box(p,x,1.66,z-.38,4.2,1.23,.085,reveal);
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
        box(p,x+j*1.4,y-.057,z+.43,1.335,row===4?.209:.128,.035,enamel);
        box(p,x+j*1.4,y,z+.465,1.313,.027,.048,chrome);
      }
      box(p,x+j*1.4,2.5,z+.151,1.37,.533,.022,deepRed);
      box(p,x+j*1.4,2.5,z+.167,1.34,.511,.02,enamel);
      box(p,x+j*1.4,2.32,z+.199,.42,.032,.038,chrome);
    }
    // Monitor and a hanging tool rail under the overhead cabinets.
    box(p,x-.9,1.625,z-.11,1.36,.76,.115,rubber);
    box(p,x-.9,1.63,z-.046,1.28,.69,.018,scope);
    box(p,x-.9,1.315,z+.011,.08,.009,.017,accent);
    box(p,x+.966,1.879,z-.293,1.73,.066,.044,iron);
    for(let i=0;i<7;i++){
      const xx=x+.31+i*.21,h=.31+i*.038;
      box(p,xx,1.91-h*.5,z-.245,.036,h,.033,chrome);
      cyl(p,xx,1.91-h,z-.245,.042,.042,.043,i>3?enamel:chrome,8).rotation.x=pi/2;
    }
  }
  function drain(p,x,z){
    shadow(p,x,z,.99,.98,.78);block(p,x,z,.61,.61);
    cyl(p,x,.401,z,.234,.23,.555,enamel,18);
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
    box(p,x,.505,z+.231,.154,.106,.01,porcelain);
    box(p,x,.513,z+.238,.125,.05,.006,deepRed);
  }
  const carPaint=[0x9c1421,0x2b495a,0xe4cdb0,0x747d85,0x194437,0xac4325,0xc9cbcd,0x1a2933];
  function lift(p,x,n) {
    const z=-40.5,g=new T.Group();g.name='Lift '+n;g.position.set(x,0,z);g.userData.dynamic=true;p.add(g);
    const occupied=(n-1)%3===0 || n===8;
    if(occupied){
      car(g,0,.036,0,0,(n-1)%4,carPaint[(n-1)%carPaint.length]);
      shadow(p,x,z,3.64,6.25,.68);block(p,x,z,1.97,4.76);
    }
    for(const side of [-1,1]){
      const dx=1.598*side,px=x+dx;
      block(p,px,z,.431,.531);shadow(p,px,z,1.14,1.25,.65);
      box(p,px,.048,z,.553,.084,.623,iron);
      box(p,px,2.171,z,.295,4.226,.371,enamel);
      box(p,px,2.231,z+.19,.202,3.894,.016,deepRed);
      box(p,px-side*.15,2.08,z,.042,3.924,.212,iron);
      box(p,px-side*.188,2.061,z,.032,3.871,.054,chrome);
      box(p,px,4.299,z,.333,.136,.409,deepRed);
      box(p,px,3.4,z+.207,.093,.587,.017,porcelain);
      box(p,px,.623,z+.213,.142,.23,.016,paint);
      box(p,px,.632,z+.231,.112,.071,.014,deepRed);
      box(g,dx-side*.215,.464,0,.172,.793,.371,enamel);
      for(const end of [-1,1]){
        const a=[dx-side*.238,.123,.14*end],b=[.758*side,.123,.974*end];
        beam(g,a,[.972*side,.123,.73*end],.143,deepRed);
        beam(g,[1.036*side,.123,.639*end],b,.104,iron);
        cyl(g,b[0],.174,b[2],.093,.093,.093,rubber,10);
        cyl(g,a[0],.207,a[2],.073,.073,.058,chrome,10);
      }
    }
    box(p,x,4.195,z,3.19,.221,.302,enamel);
    box(p,x,3.979,z,2.891,.047,.068,iron);
    box(p,x+1.867,1.366,z,.235,.554,.242,rubber);
    box(p,x+1.872,1.376,z+.128,.202,.406,.029,iron);
    for(let i=0;i<2;i++)
      cyl(p,x+1.872,1.463-i*.164,z+.164,.046,.046,.048,i?enamel:led,10).rotation.x=pi/2;
    const spot=new T.Vector3(x,0,-37.2).applyMatrix4(p.matrixWorld);
    result.push({x:spot.x,z:spot.z,number:n,group:g,occupied});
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
    wall(p,0,-52.83,47.91,7.2,.34);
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
    box(p,0,5.012,-52.594,47.56,1.741,.138,frame);
    for(let j=0;j<24;j++)box(p,-23+j*2,5.02,-52.517,1.891,1.522,.051,glazing);
    // Three sawtooth roof sections with high-level glazing.
    for(let j=0;j<3;j++){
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
    label(p,hallNames[i],1.372,6.667,-31.881,i===0?14.92:12.3,1.147);
    label(p,'CHAMPION UNIVERSITY',0,5.148,-53.04,17.754,1.282,pi);
    box(p,0,4.057,-53.04,17.73,.093,.035,enamel);
  }

  for(let i=0;i<4;i++){
    const p=new T.Group();p.name='Garage '+'ABCD'[i];p.rotation.y=i*pi/2;scene.add(p);p.updateMatrixWorld(true);
    shell(p,i);
    for(let j=0;j<8;j++){
      const n=i*8+j+1,x=-21+6*j, bay=String(n).padStart(2,'0');
      workbench(p,x);lift(p,x,n);drain(p,x-1.984,-38.78);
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
        for(const z of [-37.36,-43.36,-48.74]){
          box(p,x+d*1.643,5.795,z,.353,.171,3.674,frame);
          box(p,x+d*1.643,5.695,z,.302,.038,3.531,led);
        }
      }
      box(p,x,.009,-33.345,5.331,.015,.207,rubber);
      box(p,x,.017,-33.345,5.279,.009,.102,iron);
      box(p,x,5.498,-31.536,4.165,.046,.081,led);
      shadow(p,x,-33.372,7.642,3.71,.329);
    }
  }
  return result;
}
