// Dusk light, cloud field and reflection environment, all generated on device.
export function environment(api,renderer) {
 const {T,scene,texture,mesh,box}=api;
 const sky=new T.Mesh(new T.SphereGeometry(312,48,24),new T.ShaderMaterial({
  uniforms:{sun:{value:new T.Vector3(-.86,.24,-.46).normalize()}},side:T.BackSide,depthWrite:false,
  vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*vec4(mat3(viewMatrix)*position,1.0);}',
  fragmentShader:`uniform vec3 sun; varying vec3 d;
  float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
  float noise(vec2 p){vec2 a=floor(p),b=fract(p);b=b*b*(3.-2.*b);return mix(mix(hash(a),hash(a+vec2(1,0)),b.x),mix(hash(a+vec2(0,1)),hash(a+vec2(1)),b.x),b.y);}
  void main(){vec3 v=normalize(d);float l=max(0.,dot(v,sun)),h=max(0.,v.y);
  vec3 col=mix(vec3(.94,.78,.61),vec3(.29,.48,.7),smoothstep(.0,.44,h));col=mix(col,vec3(.045,.13,.29),pow(h,.84));
  vec2 p=v.xz/(.15+h)*vec2(2.2,4.8);float n=noise(p)*.53+noise(p*2.11)*.26+noise(p*4.53)*.13+noise(p*9.12)*.08;
  col=mix(col,vec3(1.,.9,.83)*(.75+.35*l),smoothstep(.50,.82,n)*.66*smoothstep(.0,.15,h));
  col+=vec3(1.,.54,.22)*(.65*pow(l,9.)+1.5*pow(l,86.)+2.*pow(l,780.))+vec3(3.)*smoothstep(.99981,.99994,l);
  gl_FragColor=vec4(col,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  }`}));
 sky.renderOrder=-10;sky.frustumCulled=false;scene.add(sky);
 scene.fog=new T.FogExp2(0xc0ced2,.0024);
 let env=texture(512,256,(c,w,h)=>{
   c.scale(.5,.5);w*=2;h*=2;let g=c.createLinearGradient(0,0,0,h);
   for(let [v,k] of [[0,'#47688a'],[.31,'#aacdef'],[.465,'#ffe4c9'],[.49,'#f2efea'],[.505,'#454750'],[.56,'#343b3b'],[1,'#666566']])g.addColorStop(v,k);
   c.fillStyle=g;c.fillRect(0,0,w,h);
   for(let i=0;i<32;i++){let y=252-46*Math.pow(Math.sin(i*2),4);c.fillStyle=i%4?'#19202a':'#344355';c.fillRect(32*i,y,31,266-y);if(i%3===0){c.fillStyle='#fffde7';c.fillRect(32*i,y,30,4)}}
   for(let i=0;i<8;i++){c.fillStyle='#fff9ef';c.fillRect(i*128,120,103,11)}
 });
 env.mapping=T.EquirectangularReflectionMapping;scene.environment=env;
 const sun=new T.DirectionalLight(0xffd5a4,2.5);
 sun.position.set(-52,31,-21);sun.castShadow=true;
 const n=matchMedia('(pointer:coarse)').matches?1024:1536;
 sun.shadow.mapSize.set(n,n);Object.assign(sun.shadow.camera,{left:-65,right:92,top:65,bottom:-65,near:.5,far:165});
 sun.shadow.normalBias=.035;sun.shadow.bias=-.00013;sun.shadow.radius=3;
 scene.add(sun,new T.HemisphereLight(0xc7ddff,0xe5b993,.82));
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
 let grass=paving([74,99,61],64,false),base=new T.PlaneGeometry(540,540);
 let g=mesh(scene,base,grass,0,-.06,0);g.rotation.x=-Math.PI/2;
 let shape=new T.Shape();shape.moveTo(-56,-56);shape.lineTo(56,-56);shape.lineTo(56,56);shape.lineTo(-56,56);shape.closePath();
 let hole=new T.Path();hole.absarc(0,0,7.8,0,Math.PI*2,true);shape.holes.push(hole);
 let geo=new T.ShapeGeometry(shape,96);let plaza=mesh(scene,geo,paving([150,149,142],1/6,true),0,0,0);plaza.rotation.x=-Math.PI/2;
 // Keep the terrain outside the recessed lounge.
 
 let ground=new T.Shape();ground.moveTo(-2600,-2600);ground.lineTo(2600,-2600);ground.lineTo(2600,2600);ground.lineTo(-2600,2600);ground.closePath();
 let cut=new T.Path();cut.absarc(0,0,7.96,0,2*Math.PI,true);ground.holes.push(cut);
 g.geometry=new T.ShapeGeometry(ground,96);grass.map.repeat.set(.15,.15);base.dispose();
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
