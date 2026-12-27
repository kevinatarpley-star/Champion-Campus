import {sunlight} from './light.js?v=ec069073';
import {groundwork} from './atmosphere-ground.js?v=d9c30bc3';
import {ink,unfilm} from './light-finish.js?v=26a3de82';
// A clear spring day: high sun, a photographed sky and fresh grass. Until the photograph has loaded, and
// wherever it cannot be, a painted sky stands in for it.
export function environment(api,renderer) {
 const {T,scene,texture,mesh,box}=api;
 ink.value||=new T.Vector4(0,1.5,1.5,1.5);groundwork(api);
 // One sun for the sky, the light, the shadow map and the painted shadows beyond its reach.
 const SUN=[-40,46,-24];api.sun=SUN;
 const sky=new T.Mesh(new T.SphereGeometry(312,48,24),new T.ShaderMaterial({
  uniforms:{sun:{value:new T.Vector3(...SUN).normalize()},photo:{value:null},real:{value:0},uInk:ink},side:T.BackSide,depthWrite:false,
  vertexShader:'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*vec4(mat3(viewMatrix)*position,1.0);}',
  fragmentShader:unfilm+`uniform vec3 sun;uniform sampler2D photo;uniform float real; varying vec3 d;
  float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
  float noise(vec2 p){vec2 a=floor(p),b=fract(p);b=b*b*(3.-2.*b);return mix(mix(hash(a),hash(a+vec2(1,0)),b.x),mix(hash(a+vec2(0,1)),hash(a+vec2(1)),b.x),b.y);}
  void main(){vec3 v=normalize(d);
  // The photograph holds the upper half of the sky and has its film curve already.
  if(real>.5){vec3 c=texture2D(photo,vec2(atan(v.x,-v.z)*.15915494+.5,1.-min(acos(clamp(v.y,-1.,1.))*.63661977,.998))).rgb;
    // The finishing steps want light, not a picture: the curve is taken off again, and the sun gets its glare back.
    if(uInk.x>.5){c=mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(vec3(.04045),c));c=unfilmed(c);float s=max(0.,dot(v,sun));c+=vec3(1.,.95,.86)*(40.*smoothstep(.99988,.99997,s)+1.6*pow(s,1400.)+.22*pow(s,60.));}
    gl_FragColor=vec4(c,1.);return;}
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
 // The haze is a colour of the picture too. With the finishing steps on it is given as light.
 const haze=scene.fog.color.clone();let lift=null;const hazy=()=>scene.fog.color.copy(lift?lift(T,haze,2.05):haze);api.toLight=f=>{lift=f;hazy()};
 // Kloofendal 48d Partly Cloudy, Pure Sky (Poly Haven, CC0), turned so its sun stands where ours does.
 // It is the sky of the look-around pictures too, so the walk and the pictures share one day.
 if(typeof Image!=='undefined')new T.TextureLoader().load('./mats/sky.jpg',t=>{
  t.minFilter=T.LinearFilter;t.generateMipmaps=false;t.wrapS=T.RepeatWrapping;const u=sky.material.uniforms;u.photo.value=t;u.real.value=1;
  haze.set(0xc3cad5);hazy();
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
 const sun=sunlight(T,scene,SUN,{small:matchMedia('(pointer:coarse)').matches});
 // Only until the measured light is in (light.js). It then takes this one's place on every surface.
 scene.add(new T.HemisphereLight(0xdfe8f5,0x8f8b7c,.95));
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
 // The lawns. mats/lawn.webp is two metres of real blades from straight above, taken from the modelled grass of the
 // look-around pictures. The shader lays it twice, turned and sized apart, so no tile shows, then gives it the
 // tones of a lawn: dry patches, thick patches, drifts as wide as a field, and daisies the size of daisies.
 // Every lawn on the campus asks lawnAt(x,z) for its colour, so there is no seam between them.
 const blades=api.picture('lawn.webp',matchMedia('(pointer:coarse)').matches?512:1024,matchMedia('(pointer:coarse)').matches?512:1024,(c,w,h)=>{c.fillStyle='rgb(89,106,57)';c.fillRect(0,0,w,h)});
 blades.wrapS=blades.wrapT=T.RepeatWrapping;blades.repeat.set(.5,.5);
 // Blades stand up: seen flat they give no white sheen the way a floor does.
 api.lawn={uniforms:{uLawn:{value:blades}},end:'#include <lights_fragment_end>\nreflectedLight.directSpecular*=.12;reflectedLight.indirectSpecular*=.12;',glsl:`uniform sampler2D uLawn;
float lawnRnd(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float lawnWave(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(lawnRnd(i),lawnRnd(i+vec2(1.,0.)),f.x),mix(lawnRnd(i+vec2(0.,1.)),lawnRnd(i+vec2(1.)),f.x),f.y);}
vec3 lawnAt(vec2 p){
  float wide=lawnWave(p*.031+7.)*.62+lawnWave(p*.083)*.38,mid=lawnWave(p*.34+3.)*.6+lawnWave(p*.91+1.7)*.4;
  vec3 c=mix(texture2D(uLawn,p*.5).rgb,texture2D(uLawn,mat2(.8,.6,-.6,.8)*p*.39+.37).rgb,smoothstep(.38,.62,lawnWave(p*.7+11.)));
  c*=mix(vec3(.42,.53,.33),vec3(.56,.59,.39),smoothstep(.34,.66,wide));
  c*=mix(vec3(1.),vec3(1.28,1.09,1.02),.7*smoothstep(.52,.74,mid));
  c*=mix(vec3(.70,.85,.72),vec3(1.),smoothstep(.22,.46,mid));
  float field=smoothstep(.62,.74,lawnWave(p*.12+21.));vec2 q=p*7.;float w=max(length(fwidth(q)),1e-4);
  if(field>0.){vec2 i=floor(q);
    if(lawnRnd(i+.5)<.17*field){float r=.06+.03*lawnRnd(i+1.3),d=length(fract(q)-.3-.4*vec2(lawnRnd(i+3.1),lawnRnd(i+8.7))),cover=min(1.,r*r/(w*w)*3.);
      c=mix(c,vec3(.74,.74,.70),cover*(1.-smoothstep(r-w*.5,r+w*.5,d)));c=mix(c,vec3(.72,.46,.03),cover*(1.-smoothstep(r*.34-w*.5,r*.34+w*.5,d)));}}
  return c;
}
`};
 let grass=new T.MeshStandardMaterial({map:blades,roughness:.95,metalness:0}),base=new T.PlaneGeometry(540,540);grass.name='Spring turf';
 grass.customProgramCacheKey=()=>'lawn';
 grass.onBeforeCompile=s=>{Object.assign(s.uniforms,api.lawn.uniforms);s.fragmentShader=api.lawn.glsl+s.fragmentShader.replace('#include <map_fragment>','{vec3 at=cameraPosition-(vec4(vViewPosition,0.)*viewMatrix).xyz;diffuseColor.rgb=lawnAt(at.xz);}').replace('#include <lights_fragment_end>',api.lawn.end)};
 let g=mesh(scene,base,grass,0,-.06,0);g.rotation.x=-Math.PI/2;
 let shape=new T.Shape();shape.moveTo(-56,-56);shape.lineTo(56,-56);shape.lineTo(56,56);shape.lineTo(-56,56);shape.closePath();
 let hole=new T.Path();hole.absarc(0,0,7.8,0,Math.PI*2,true);shape.holes.push(hole);
 let geo=new T.ShapeGeometry(shape,96);let plaza=mesh(scene,geo,api.slabs(paving([150,149,142],1/6,true),{tint:[.345,.338,.318]}),0,0,0);plaza.rotation.x=-Math.PI/2;
 // Keep the terrain outside the recessed lounge.
 
 let ground=new T.Shape();ground.moveTo(-2600,-2600);ground.lineTo(2600,-2600);ground.lineTo(2600,2600);ground.lineTo(-2600,2600);ground.closePath();
 let cut=new T.Path();cut.absarc(0,0,7.96,0,2*Math.PI,true);ground.holes.push(cut);
 g.geometry=new T.ShapeGeometry(ground,96);base.dispose();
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
