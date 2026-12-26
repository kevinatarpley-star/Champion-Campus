// What lies underfoot, sharp from standing height and free of repeats from the air. Each kind asks the world where it
// is, so no two slabs are alike and nothing shows a tile:
//   api.slabs(material,{size,tint})   cast concrete slabs: every one its own pour, 7 mm joints with broken edges and
//                                     dirt beside them, pores you can see at your feet (mats/stone-face.webp)
//   api.terrazzo(material)            marble chips ground flat and polished (mats/terrazzo.webp)
//   api.tarmac(material)              scanned asphalt under whatever lines the material has painted on it
// The pictures of stone-face and terrazzo are worked out from real sizes by render/bake-surfaces.py.
const common=`
float gndRnd(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float gndWave(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(gndRnd(i),gndRnd(i+vec2(1.,0.)),f.x),mix(gndRnd(i+vec2(0.,1.)),gndRnd(i+vec2(1.)),f.x),f.y);}
`;
const slab=common+`
uniform sampler2D uStone;
vec3 slabAt(vec2 p,float size,vec3 tint,out vec2 lean,out float rough){
  vec2 px2=fwidth(p);float px=max(max(px2.x,px2.y),1e-5);
  vec2 g=p/size,i=floor(g),f=(g-i)*size,m=min(f,size-f);float edge=min(m.x,m.y),own=gndRnd(i+.37),k=own*6.2832;
  mat2 turn=mat2(cos(k),sin(k),-sin(k),cos(k));
  vec3 a=textureGrad(uStone,turn*p*.8333+own*7.3,turn*dFdx(p)*.8333,turn*dFdy(p)*.8333).rgb;lean=(a.rg*2.-1.)*turn*.9;
  float broad=gndWave(p*.19),mid=gndWave(p*.83+4.),fine=gndWave(p*3.7+9.),tone=a.b/.715;
  tone=mix(1.,tone,1.25)*(1.+.13*(own-.5))*mix(.90,1.07,broad)*mix(.95,1.035,mid);
  // Leaves, wheels and rain leave marks: a few darker blooms, and dirt that keeps to the joints.
  tone*=1.-.16*smoothstep(.70,.88,gndWave(p*.47+17.))*smoothstep(.3,.7,fine);
  tone*=1.-.26*exp(-edge/.022)*(.35+.65*fine)-.10*exp(-edge/.11)*mid;
  // Edges are not sawn: they wander by a millimetre or two and are rounded off.
  float ragged=.0036+.0016*(gndWave(p*61.)-.5),cut=clamp((ragged-edge)/px+.5,0.,1.)*min(1.,.0085/px);
  vec2 out_=m.x<m.y?vec2(f.x<size*.5?-1.:1.,0.):vec2(0.,f.y<size*.5?-1.:1.);lean+=out_*.55*smoothstep(.0105,.0036,edge)*min(1.,.004/px);
  rough=clamp(.70-.10*mid-.05*broad+.25*(1.-a.b/.715)+.2*cut,.3,1.);
  return tint*tone*mix(vec3(1.),vec3(1.02,1.,.965),broad)*(1.-.80*cut);
}
`;
const chips=common+`
uniform sampler2D uChips;
vec3 terrazzoAt(vec2 p,out vec2 lean,out float rough){
  mat2 turn=mat2(.777,.629,-.629,.777);float way=smoothstep(.46,.54,gndWave(p*1.1+5.));
  vec3 c=mix(texture2D(uChips,p*1.25).rgb,texture2D(uChips,turn*p*1.25+.43).rgb,way);
  float broad=gndWave(p*.31),mid=gndWave(p*1.7+3.);c*=mix(.90,1.06,broad)*mix(.97,1.02,mid);
  // Ground flat, but never quite: lamps in it waver a little. Feet dull it where people walk.
  lean=vec2(gndWave(p*2.3)-.5,gndWave(p*2.3+31.)-.5)*.011;rough=mix(.15,.30,smoothstep(.35,.75,gndWave(p*.55+8.)))+.05*(mid-.5);
  return c;
}
`;
const road=common+`
uniform sampler2D uGrit,uGritLean;
vec3 gritAt(vec2 p,out vec2 lean){
  float way=smoothstep(.40,.60,gndWave(p*.55+2.));mat2 turn=mat2(-.469,.883,-.883,-.469);
  vec3 a=texture2D(uGrit,p*.4167).rgb,b=texture2D(uGrit,turn*p*.4167+.31).rgb;vec2 m=texture2D(uGritLean,p*.4167).rg*2.-1.,n=(texture2D(uGritLean,turn*p*.4167+.31).rg*2.-1.)*turn;
  lean=mix(m,n,way);return mix(a,b,way);
}
`;
const here='vec3 gP=cameraPosition-(vec4(vViewPosition,0.)*viewMatrix).xyz;vec2 gLean;float gRough=.8;',tilt='if(inverseTransformDirection(normal,viewMatrix).y>.6)normal=normalize((viewMatrix*vec4(gLean.x,1.,gLean.y,0.)).xyz);';
export function groundwork(api){
 const {T}=api,phone=typeof matchMedia==='function'&&matchMedia('(pointer:coarse)').matches;
 const sheet=(file,size,fill,plain)=>{const m=api.picture(file,size,size,(c,w,h)=>{c.fillStyle=fill;c.fillRect(0,0,w,h)});m.wrapS=m.wrapT=T.RepeatWrapping;m.anisotropy=phone?4:8;if(plain)m.colorSpace=T.NoColorSpace;return m};
 const later=f=>{let m=null;return ()=>m||=f()},stone=later(()=>sheet('stone-face.webp',1024,'rgb(128,128,182)',true)),marble=later(()=>sheet('terrazzo.webp',1024,'#a8a49c')),grit=later(()=>sheet('scans/asphalt.jpg',1024,'#777')),gritLean=later(()=>sheet('scans/asphalt-bumps.jpg',1024,'rgb(128,128,255)',true));
 const dress=(m,key,uniforms,glsl,colour,rough='gRough')=>{
  if(typeof document==='undefined'||!document.createElementNS)return m;
  m.customProgramCacheKey=()=>key;m.userData.ground=true;
  m.onBeforeCompile=s=>{for(const k in uniforms)s.uniforms[k]={value:uniforms[k]()};
   s.fragmentShader=glsl+s.fragmentShader.replace('#include <map_fragment>',here+'\n'+colour).replace('#include <roughnessmap_fragment>','float roughnessFactor='+rough+';').replace('#include <normal_fragment_maps>',tilt)};
  return m
 };
 api.slabs=(m,{size=1.5,tint=[.375,.367,.345]}={})=>dress(m,'slabs '+size+tint,{uStone:stone},slab,`diffuseColor.rgb=slabAt(gP.xz,${size.toFixed(3)},vec3(${tint.join(',')}),gLean,gRough);`);
 api.terrazzo=m=>dress(m,'terrazzo',{uChips:marble},chips,'diffuseColor.rgb=terrazzoAt(gP.xz,gLean,gRough);');
 api.tarmac=(m,{much=1}={})=>dress(m,'tarmac '+much,{uGrit:grit,uGritLean:gritLean},road,`#include <map_fragment>
   vec3 gC=gritAt(gP.xz,gLean);float gT=pow(dot(gC,vec3(.2126,.7152,.0722))/.0595,1.5),gB=gndWave(gP.xz*.11)*.6+gndWave(gP.xz*.47)*.4,paint=smoothstep(.10,.22,dot(diffuseColor.rgb,vec3(.33)));
   diffuseColor.rgb*=mix(mix(1.,gT,${(.95*much).toFixed(2)}),mix(1.,gT,.35),paint)*mix(1.05,1.38,gB);gLean*=mix(2.4,1.1,paint);gRough=clamp(mix(.90-.10*gB,.62,paint)+.10*(1.-gT),.4,1.);`)
}
