// What lies underfoot, sharp from standing height and free of repeats from the air. Each kind asks the world where it
// is, so no two slabs are alike and nothing shows a tile:
//   api.slabs(material,{size,tint,shine})   shine: 1 as cast, .4 honed and sealed. Cast concrete slabs: every one its own pour, 7 mm joints with broken edges and
//                                     dirt beside them, pores you can see at your feet (mats/stone-face.webp)
//   api.terrazzo(material)            marble chips ground flat and polished (mats/terrazzo.webp)
//   api.tarmac(material)              scanned asphalt under whatever lines the material has painted on it
//   api.cast(material,{foot})         cast concrete without joints, on any face, bent or straight: planters, kerbs,
//                                     steps, plinths, in the material's own colour. foot: how high the ground stands
//                                     there; rain splashes dirt up from it
//   api.boulder(material)             scanned rock on any shape, no two alike, with moss where rain stays
//   api.mulch(material)               the scanned forest floor, without its moss: the beds under the trees
// The pictures of stone-face and terrazzo are worked out from real sizes by render/bake-surfaces.py.
const common=`
float gndRnd(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float gndWave(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(gndRnd(i),gndRnd(i+vec2(1.,0.)),f.x),mix(gndRnd(i+vec2(0.,1.)),gndRnd(i+vec2(1.)),f.x),f.y);}
`;
const slab=common+`
uniform sampler2D uStone;
vec3 slabAt(vec2 p,float size,vec3 tint,float shine,out vec2 lean,out float rough){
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
  rough=clamp((.70-.10*mid-.05*broad+.25*(1.-a.b/.715))*shine+.2*cut,.12,1.);lean*=mix(.35,1.,shine);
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
// A place on any face: the two of the three ways that lie in it.
const flat='vec3 gN=normalize(cross(dFdx(gP),dFdy(gP))),gB=abs(gN);vec2 gU=gB.y>.6?gP.xz:gB.x>gB.z?gP.zy:gP.xy;';
const casting=common+`
uniform sampler2D uStone;
vec3 castAt(vec3 p,vec3 n,vec3 tint,float foot,out vec3 lean,out float rough){
  vec3 w=pow(abs(n),vec3(6.));w/=w.x+w.y+w.z;vec3 X=dFdx(p)*.8333,Y=dFdy(p)*.8333,q=p*.8333,t;float tone=0.;lean=vec3(0.);
  if(w.y>.02){t=textureGrad(uStone,q.xz,X.xz,Y.xz).rgb;tone+=w.y*t.b;lean.xz+=w.y*(t.rg*2.-1.);}
  if(w.x>.02){t=textureGrad(uStone,q.zy+.31,X.zy,Y.zy).rgb;tone+=w.x*t.b;lean.zy+=w.x*(t.rg*2.-1.);}
  if(w.z>.02){t=textureGrad(uStone,q.xy+.57,X.xy,Y.xy).rgb;tone+=w.z*t.b;lean.xy+=w.z*(t.rg*2.-1.);}
  vec2 b=w.y>.5?p.xz:vec2(p.x+p.z,p.y);float broad=gndWave(b*.9+3.),mid=gndWave(b*3.1+9.);tone=mix(1.,tone/.715,1.2);rough=clamp(.74+.3*(1.-tone)-.08*mid,.3,1.);
  tone*=mix(.90,1.07,broad)*mix(.95,1.04,mid);
  // Rain runs down in faint streaks, and splashes earth up from the ground.
  if(w.y<.5){tone*=1.-.10*smoothstep(.45,.85,gndWave(vec2((p.x+p.z)*7.,p.y*.8)));tone*=1.-.30*exp(-max(p.y-foot,0.)/.075)*(.45+.8*mid);}
  lean*=.9;return tint*tone;
}
`;
const boulders=common+`
uniform sampler2D uRock;
vec3 rockAt(vec3 p,vec3 n,out vec3 lean){
  vec3 w=pow(abs(n),vec3(5.));w/=w.x+w.y+w.z;vec3 q=p*.667,X=dFdx(q),Y=dFdy(q),c=vec3(0.),l=vec3(.35,.55,.1);lean=vec3(0.);const float e=.0016;
  if(w.y>.03){vec3 t=textureGrad(uRock,q.xz,X.xz,Y.xz).rgb;float h=dot(t,l);c+=w.y*t;lean.xz+=w.y*(vec2(h)-vec2(dot(textureGrad(uRock,q.xz+vec2(e,0.),X.xz,Y.xz).rgb,l),dot(textureGrad(uRock,q.xz+vec2(0.,e),X.xz,Y.xz).rgb,l)));}
  if(w.x>.03){vec3 t=textureGrad(uRock,q.zy+.31,X.zy,Y.zy).rgb;float h=dot(t,l);c+=w.x*t;lean.zy+=w.x*(vec2(h)-vec2(dot(textureGrad(uRock,q.zy+.31+vec2(e,0.),X.zy,Y.zy).rgb,l),dot(textureGrad(uRock,q.zy+.31+vec2(0.,e),X.zy,Y.zy).rgb,l)));}
  if(w.z>.03){vec3 t=textureGrad(uRock,q.xy+.57,X.xy,Y.xy).rgb;float h=dot(t,l);c+=w.z*t;lean.xy+=w.z*(vec2(h)-vec2(dot(textureGrad(uRock,q.xy+.57+vec2(e,0.),X.xy,Y.xy).rgb,l),dot(textureGrad(uRock,q.xy+.57+vec2(0.,e),X.xy,Y.xy).rgb,l)));}
  lean=clamp(lean*9.,-.8,.8);c*=vec3(2.5,2.3,2.05)*mix(.72,1.3,gndWave(p.xz*1.3+7.));
  float moss=smoothstep(.45,.9,n.y)*smoothstep(.52,.70,gndWave(p.xz*2.7)*.6+gndWave(p.xz*9.)*.4)*.6;return mix(c,vec3(.075,.105,.032)*(.6+4.*dot(c,l)),moss);
}
`;
const earth=common+`
uniform sampler2D uWoods;
vec3 earthAt(vec2 p,out vec2 lean){
  mat2 turn=mat2(.6,.8,-.8,.6);float way=smoothstep(.42,.58,gndWave(p*1.7+5.));vec2 a=p*.9,b=turn*p*.9+.37;
  vec3 c=mix(texture2D(uWoods,a).rgb,texture2D(uWoods,b).rgb,way),d=mix(texture2D(uWoods,a+vec2(.0017,0.)).rgb,texture2D(uWoods,b+turn*vec2(.0017,0.)).rgb,way),e=mix(texture2D(uWoods,a+vec2(0.,.0017)).rgb,texture2D(uWoods,b+turn*vec2(0.,.0017)).rgb,way);
  float l=dot(c,vec3(.45,.45,.1));lean=clamp((vec2(l)-vec2(dot(d,vec3(.45,.45,.1)),dot(e,vec3(.45,.45,.1))))*5.,-.8,.8);
  // Bark and leaves, not moss: the green goes, twigs and chips stay.
  return vec3(.082,.050,.030)*pow(l/.155,1.5)*mix(.78,1.12,gndWave(p*2.3));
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
 const later=f=>{let m=null;return ()=>m||=f()},stone=later(()=>sheet('stone-face.webp',1024,'rgb(128,128,182)',true)),marble=later(()=>sheet('terrazzo.webp',1024,'#a8a49c')),grit=later(()=>sheet('scans/asphalt.jpg',1024,'#777')),rock=later(()=>sheet('scans/rock.jpg',1024,'#555049')),woods=later(()=>api.share?.woods||sheet('scans/forest_floor.jpg',1024,'#7d7a52')),gritLean=later(()=>sheet('scans/asphalt-bumps.jpg',1024,'rgb(128,128,255)',true));
 // The drawing such a material carries is for the offline pictures; here the scan takes its place.
 const bare=m=>{if(typeof document!=='undefined'&&document.createElementNS)m.map=null;return m};
 const dress=(m,key,uniforms,glsl,colour,rough='gRough',turn=tilt)=>{
  if(typeof document==='undefined'||!document.createElementNS)return m;
  m.customProgramCacheKey=()=>key;m.userData.ground=true;
  m.onBeforeCompile=s=>{for(const k in uniforms)s.uniforms[k]={value:uniforms[k]()};
   s.fragmentShader=glsl+s.fragmentShader.replace('#include <map_fragment>',here+'\n'+colour).replace('#include <roughnessmap_fragment>','float roughnessFactor='+rough+';').replace('#include <normal_fragment_maps>',turn)};
  return m
 };
 api.slabs=(m,{size=1.5,tint=[.375,.367,.345],shine=1}={})=>dress(bare(m),['slabs',size,tint,shine].join(' '),{uStone:stone},slab,`diffuseColor.rgb=slabAt(gP.xz,${size.toFixed(3)},vec3(${tint.join(',')}),${shine.toFixed(2)},gLean,gRough);`);
 api.terrazzo=m=>dress(bare(m),'terrazzo',{uChips:marble},chips,flat+'diffuseColor.rgb=terrazzoAt(gU,gLean,gRough);');
 api.cast=(m,{foot=0}={})=>dress(m,'cast '+foot,{uStone:stone},casting,`vec3 gTurn;diffuseColor.rgb=castAt(gP,inverseTransformDirection(normalize(vNormal),viewMatrix),diffuseColor.rgb,${foot.toFixed(3)},gTurn,gRough);`,'gRough','normal=normalize(normal+(viewMatrix*vec4(gTurn,0.)).xyz);');
 api.boulder=m=>dress(bare(m),'boulder',{uRock:rock},boulders,'vec3 gTurn;diffuseColor.rgb=rockAt(gP,inverseTransformDirection(normalize(vNormal),viewMatrix),gTurn);gRough=.88;','gRough','normal=normalize(normal+(viewMatrix*vec4(gTurn,0.)).xyz);');
 api.mulch=m=>dress(m,'mulch',{uWoods:woods},earth,'diffuseColor.rgb=earthAt(gP.xz,gLean);gRough=.95;');
 api.tarmac=(m,{much=1}={})=>dress(m,'tarmac '+much,{uGrit:grit,uGritLean:gritLean},road,`#include <map_fragment>
   vec3 gC=gritAt(gP.xz,gLean);float gT=pow(dot(gC,vec3(.2126,.7152,.0722))/.0595,1.5),gB=gndWave(gP.xz*.11)*.6+gndWave(gP.xz*.47)*.4,paint=smoothstep(.10,.22,dot(diffuseColor.rgb,vec3(.33)));
   diffuseColor.rgb*=mix(mix(1.,gT,${(.95*much).toFixed(2)}),mix(1.,gT,.35),paint)*mix(1.05,1.38,gB);gLean*=mix(2.4,1.1,paint);gRough=clamp(mix(.90-.10*gB,.62,paint)+.10*(1.-gT),.4,1.);`)
}
