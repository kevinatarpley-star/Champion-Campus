// A clear spring day: high sun, a photographed sky and fresh grass. Until the photograph has loaded, and
// wherever it cannot be, a painted sky stands in for it.
export function environment(api,renderer) {
 const {T,scene,texture,mesh,box}=api;
 // One sun for the sky, the light, the shadow map and the painted shadows beyond its reach.
 const SUN=[-40,46,-24];api.sun=SUN;
 const sky=new T.Mesh(new T.SphereGeometry(312,48,24),new T.ShaderMaterial({
  uniforms:{sun:{value:new T.Vector3(...SUN).normalize()},photo:{value:null},real:{value:0}},side:T.BackSide,depthWrite:false,
  vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*vec4(mat3(viewMatrix)*position,1.0);}',
  fragmentShader:`uniform vec3 sun;uniform sampler2D photo;uniform float real; varying vec3 d;
  float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
  float noise(vec2 p){vec2 a=floor(p),b=fract(p);b=b*b*(3.-2.*b);return mix(mix(hash(a),hash(a+vec2(1,0)),b.x),mix(hash(a+vec2(0,1)),hash(a+vec2(1)),b.x),b.y);}
  void main(){vec3 v=normalize(d);
  // The photograph holds the upper half of the sky and has its film curve already.
  if(real>.5){gl_FragColor=vec4(texture2D(photo,vec2(atan(v.x,-v.z)*.15915494+.5,1.-min(acos(clamp(v.y,-1.,1.))*.63661977,.998))).rgb,1.);return;}
  float l=max(0.,dot(v,sun)),h=max(0.,v.y);
  vec3 col=mix(vec3(.74,.86,.97),vec3(.30,.56,.93),smoothstep(.0,.40,h));col=mix(col,vec3(.10,.31,.76),pow(h,.9));
  // Fair-weather cumulus with bright tops and soft grey bases.
  vec2 p=v.xz/(.2+h)*vec2(1.5,2.3)+vec2(3.7,1.9);float n=noise(p)*.5+noise(p*2.03)*.27+noise(p*4.1)*.15+noise(p*8.3)*.08;
  float cover=smoothstep(.55,.70,n)*smoothstep(.03,.22,h);
  vec3 cloud=mix(vec3(.77,.82,.90),vec3(1.),smoothstep(.57,.84,n))*(.93+.1*l);
  col=mix(col,cloud,cover*.92);
  col+=vec3(1.,.94,.8)*(.16*pow(l,10.)+.8*pow(l,150.)+2.*pow(l,900.))+vec3(3.)*smoothstep(.99981,.99994,l);
  gl_FragColor=vec4(col,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  }`}));
 sky.renderOrder=-10;sky.frustumCulled=false;scene.add(sky);
 scene.fog=new T.FogExp2(0xcfe1f1,.0019);
 // Kloofendal 48d Partly Cloudy, Pure Sky (Poly Haven, CC0), turned so its sun stands where ours does.
 // It is the sky of the look-around pictures too, so the walk and the pictures share one day.
 if(typeof Image!=='undefined')new T.TextureLoader().load('./mats/sky.jpg',t=>{
  t.minFilter=T.LinearFilter;t.generateMipmaps=false;t.wrapS=T.RepeatWrapping;const u=sky.material.uniforms;u.photo.value=t;u.real.value=1;
  scene.fog.color.set(0xc3cad5);
  if(scene.environment===env){scene.environment=surround(t.image);env.dispose();env=scene.environment}
  api.redraw?.()
 });
 // What shines on every surface and shows in glass, water and polish: that same photographed sky, the woods
 // round the valley and pale paving and lawn below. A painted sky was more than twice as blue as the real one,
 // and turned all shade blue. It is used only until the photograph is in.
 function surround(photo){
  const side=matchMedia('(pointer:coarse)').matches?512:1024,map=texture(side,side/2,(c,w,h)=>{
   if(photo){for(const x of [-.25,.75])c.drawImage(photo,x*w,0,w,h/2);c.fillStyle='rgba(0,0,0,.07)';c.fillRect(0,0,w,h/2)}
   else{const g=c.createLinearGradient(0,0,0,h/2);for(const [v,k] of [[0,'#7f9bc4'],[.6,'#a9c2de'],[.92,'#d7e3ee'],[1,'#eef2f4']])g.addColorStop(v,k);c.fillStyle=g;c.fillRect(0,0,w,h/2)}
   const low=c.createLinearGradient(0,h/2,0,h);for(const [v,k] of [[0,'#4c5838'],[.07,'#68744c'],[.25,'#7a7d66'],[1,'#85837b']])low.addColorStop(v,k);c.fillStyle=low;c.fillRect(0,h/2,w,h/2);
   let n=5;const r=()=>((n=(Math.imul(n,1664525)+1013904223)>>>0)/4294967296);
   for(let i=0;i<520;i++){const x=r()*w,tall=h*(.012+.026*r())*(1+.35*Math.sin(x/w*19)),wide=w*(.004+.007*r()),k=.7+.5*r();c.fillStyle='rgb('+[62*k,80*k,44*k].map(Math.round).join(',')+')';for(const o of [-w,0,w]){c.beginPath();c.ellipse(x+o,h/2-tall*.4,wide,tall*.75,0,0,7);c.fill()}}
  });
  map.mapping=T.EquirectangularReflectionMapping;return map
 }
 let env=surround();scene.environment=env;
 const sun=new T.DirectionalLight(0xfff0d9,2.75);
 sun.position.set(...SUN);sun.castShadow=true;
 const n=matchMedia('(pointer:coarse)').matches?1024:1536;
 sun.shadow.mapSize.set(n,n);Object.assign(sun.shadow.camera,{left:-72,right:92,top:66,bottom:-66,near:.5,far:175});
 sun.shadow.normalBias=.035;sun.shadow.bias=-.00013;sun.shadow.radius=3;
 scene.add(sun,new T.HemisphereLight(0xe2eaf5,0xcfcab8,.92));
 let seed=891,rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
 function paving(color,size,tile){
   let map=texture(512,512,(c,w,h)=>{
    let data=c.createImageData(w,h);
    for(let i=0;i<w*h;i++){let x=i%w,z=i/w|0,s=tile?128:512;
      let joint=tile&&((x%s)<2||(z%s)<2), shade=tile?(Math.sin((x/s|0)*24+(z/s|0)*3)*4+rand()*10+Math.sin(x*.078+z*.011)*1.3):(rand()-.5)*35+Math.sin(z*.062)*3;
      let m=joint?-36:shade;for(let j=0;j<3;j++)data.data[i*4+j]=color[j]+m;data.data[i*4+3]=255
    } c.putImageData(data,0,0)
   });map.wrapS=map.wrapT=T.RepeatWrapping;map.repeat.set(size,size);
   return new T.MeshStandardMaterial({map,roughness:tile?.7:.94,metalness:tile?.09:0});
 }
 // Spring turf: fine fresh green underfoot. Broad lighter and darker drifts lie over it so
 // no two lawns look alike, at eye level or from the air.
 let turf=texture(1024,1024,(c,w,h)=>{
   c.fillStyle='rgb(92,109,55)';c.fillRect(0,0,w,h);
   // Patches a stride or two across: thicker growth, thin spots, clover.
   for(let i=0;i<300;i++){
     const x=rand()*w,y=rand()*h,r=10+rand()*62,v=rand(),tone=v<.42?'126,138,74':v<.8?'60,78,40':'122,118,68',a=.1+rand()*.2;
     for(const ox of [-w,0,w])for(const oy of [-h,0,h]){
       if(x+ox+r<0||x+ox-r>w||y+oy+r<0||y+oy-r>h)continue;
       const g=c.createRadialGradient(x+ox,y+oy,0,x+ox,y+oy,r);g.addColorStop(0,'rgba('+tone+','+a.toFixed(3)+')');g.addColorStop(1,'rgba('+tone+',0)');
       c.fillStyle=g;c.fillRect(x+ox-r,y+oy-r,2*r,2*r)
     }
   }
   for(let i=0;i<26000;i++){
     const x=rand()*w,y=rand()*h,l=3+rand()*7,v=rand();
     c.strokeStyle=v<.5?'rgba(138,156,84,.3)':v<.8?'rgba(56,74,38,.32)':'rgba(170,164,104,.24)';c.lineWidth=1;
     c.beginPath();c.moveTo(x,y);c.lineTo(x+(rand()-.5)*2.4,y-l);c.stroke()
   }
   // Spring lawn flowers in loose colonies: daisies and a few dandelions.
   for(let i=0;i<9;i++){
     const cx=rand()*w,cy=rand()*h,spread=18+rand()*46,gold=rand()<.3;
     for(let j=0;j<16+rand()*26;j++){
       const a=rand()*6.283,d=Math.sqrt(rand())*spread,x=(cx+Math.cos(a)*d+w)%w,y=(cy+Math.sin(a)*d+h)%h;
       c.fillStyle=gold?'rgba(246,212,60,.95)':'rgba(250,250,244,.95)';c.beginPath();c.arc(x,y,gold?1.5:1.7,0,6.283);c.fill();
       if(!gold){c.fillStyle='rgba(240,200,60,.95)';c.fillRect(x-.5,y-.5,1.1,1.1)}
     }
   }
   const raw=c.getImageData(0,0,w,h),d=raw.data;
   for(let i=0;i<d.length;i+=4){const n=(rand()-.5)*22;d[i]+=n*.8;d[i+1]+=n;d[i+2]+=n*.55}
   c.putImageData(raw,0,0)
 });
 turf.wrapS=turf.wrapT=T.RepeatWrapping;
 let grass=new T.MeshStandardMaterial({map:turf,roughness:.95,metalness:0}),base=new T.PlaneGeometry(540,540);grass.name='Spring turf';
 let drift=texture(1024,1024,(c,w,h)=>{
   for(let i=0;i<150;i++){
     // Every drift is drawn nine times so the tile wraps without a seam.
     const x=rand()*w,y=rand()*h,r=26+rand()*104,tone=rand()<.52?'148,146,84':'42,58,34',a=.08+rand()*.13;
     for(const ox of [-w,0,w])for(const oy of [-h,0,h]){
       if(x+ox+r<0||x+ox-r>w||y+oy+r<0||y+oy-r>h)continue;
       const g=c.createRadialGradient(x+ox,y+oy,0,x+ox,y+oy,r);g.addColorStop(0,'rgba('+tone+','+a.toFixed(3)+')');g.addColorStop(1,'rgba('+tone+',0)');
       c.fillStyle=g;c.fillRect(x+ox-r,y+oy-r,2*r,2*r)
     }
   }
 });
 drift.wrapS=drift.wrapT=T.RepeatWrapping;drift.repeat.set(1/320,1/320);
 const meadow=new T.MeshStandardMaterial({map:drift,transparent:true,depthWrite:false,roughness:1,metalness:0});meadow.name='Meadow drifts';
 // The drifts stop at the paved Commons, so nothing floats over the sunken lounge.
 const field=new T.Shape();field.moveTo(-560,-420);field.lineTo(640,-420);field.lineTo(640,720);field.lineTo(-560,720);field.closePath();
 const paved=new T.Path();paved.moveTo(-56,-56);paved.lineTo(-56,56);paved.lineTo(56,56);paved.lineTo(56,-56);paved.closePath();field.holes.push(paved);
 const veil=mesh(scene,new T.ShapeGeometry(field),meadow,0,-.042,0);veil.rotation.x=-Math.PI/2;
 let g=mesh(scene,base,grass,0,-.06,0);g.rotation.x=-Math.PI/2;
 let shape=new T.Shape();shape.moveTo(-56,-56);shape.lineTo(56,-56);shape.lineTo(56,56);shape.lineTo(-56,56);shape.closePath();
 let hole=new T.Path();hole.absarc(0,0,7.8,0,Math.PI*2,true);shape.holes.push(hole);
 let geo=new T.ShapeGeometry(shape,96);let plaza=mesh(scene,geo,paving([150,149,142],1/6,true),0,0,0);plaza.rotation.x=-Math.PI/2;
 // Keep the terrain outside the recessed lounge.
 
 let ground=new T.Shape();ground.moveTo(-2600,-2600);ground.lineTo(2600,-2600);ground.lineTo(2600,2600);ground.lineTo(-2600,2600);ground.closePath();
 let cut=new T.Path();cut.absarc(0,0,7.96,0,2*Math.PI,true);ground.holes.push(cut);
 g.geometry=new T.ShapeGeometry(ground,96);grass.map.repeat.set(.05,.05);base.dispose();
 // Raised borders are flush where the four pedestrian routes cross.
 for(let j=0;j<4;j++){
   let p=new T.Group();scene.add(p);p.rotation.y=j*Math.PI/2;
   for(const side of [-1,1]){
     box(p,side*3.2,.005,-24,.16,.01,15,0x303b43);
     box(p,side*3.48,.005,-24,.029,.01,15,0x957552)
   }
 }
 return sun
}
