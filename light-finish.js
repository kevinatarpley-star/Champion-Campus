// The last steps of every frame, as a camera would take them. The campus is drawn in real light values first. Then:
//  - corners, joints and the feet of things are darkened, where less light gets in than the measured light
//    (light.js, a metre apart) can know;
//  - lamps, bright cloud and sun on water spill a little, as they do in a lens;
//  - one film curve turns light into picture, the same one the walk always had, and a whisper of grain keeps the
//    sky from banding.
// Signs, screens and Kev's logo must keep their exact colours, so they are lifted by the curve's own inverse first.
const tone=`
float curve(float x){float a=x*x,b=a*a;return 15.5*b*a-40.14*b*x+31.96*b-6.868*a*x+.4298*a+.1191*x-.00232;}
const mat3 AIN=mat3(.856627153315983,.137318972929847,.11189821299995,.0951212405381588,.761241990602591,.0767994186031903,.0482516061458583,.101439036467562,.811302368396859);
const mat3 AOUT=mat3(1.1271005818144368,-.1413297634984383,-.14132976349843826,-.11060664309660323,1.157823702216272,-.11060664309660294,-.016493938717834573,-.016493938717834257,1.2519364065950405);
const mat3 WIDE=mat3(.6274,.0691,.0164,.3293,.9195,.0880,.0433,.0113,.8956);
const mat3 SLIM=mat3(1.6605,-.1246,-.0182,-.5876,1.1329,-.1006,-.0728,-.0083,1.1187);
`;
const film=tone+`
vec3 filmed(vec3 c){
  c=AIN*(WIDE*c);c=clamp((log2(max(c,1e-10))+12.47393)/16.499999,0.,1.);
  c=vec3(curve(c.r),curve(c.g),curve(c.b));c=pow(max(AOUT*c,vec3(0.)),vec3(2.2));c=SLIM*c;
  c=pow(max(c,vec3(0.)),vec3(1.24))*1.13;return clamp(mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,1.12),0.,1.);
}
`;
// The way back: from a colour on the screen to the light that would give it.
const unfilm=tone+`
uniform vec4 uInk;
float uncurve(float y){float x=.12+.72*y;for(int i=0;i<4;i++){float a=x*x,b=a*a,d=93.*b*x-200.7*b+127.84*a*x-20.604*a+.8596*x+.1191;x-=clamp((curve(x)-y)/max(d,.12),-.2,.2);}return clamp(x,0.,1.);}
vec3 unfilmed(vec3 c){
  c=clamp(c,0.,1.);float l=dot(c,vec3(.2126,.7152,.0722));c=max(vec3(l)+(c-l)/1.12,vec3(0.));c=pow(c/1.13,vec3(.80645));
  c=pow(max(WIDE*c,vec3(0.)),vec3(.454545));c=inverse(AOUT)*c;c=vec3(uncurve(c.r),uncurve(c.g),uncurve(c.b));
  c=exp2(c*16.499999-12.47393);return max(SLIM*(inverse(AIN)*c),vec3(0.))/uInk.yzw;
}
`;
export const ink={value:null};
// Marks everything that is meant to be seen in its own exact colour.
export function keepColours(T,scene){
  ink.value||=new T.Vector4(0,1.5,1.5,1.5);const seen=new Set();
  scene.traverse(o=>{for(const m of [].concat(o.material||[])){
    if(seen.has(m)||m.toneMapped!==false||m.userData.inked||!(m.isMeshBasicMaterial||m.isSpriteMaterial))continue;seen.add(m);m.userData.inked=true;
    const own=Object.hasOwn(m,'onBeforeCompile')?m.onBeforeCompile:null,key=own?m.customProgramCacheKey():'';
    m.onBeforeCompile=(s,r)=>{own?.call(m,s,r);s.uniforms.uInk=ink;s.fragmentShader=unfilm+s.fragmentShader.replace('#include <fog_fragment>','if(uInk.x>.5)gl_FragColor.rgb=unfilmed(min(gl_FragColor.rgb,vec3(.88)));\n#include <fog_fragment>')};
    m.customProgramCacheKey=()=>'ink'+key;m.needsUpdate=true
  }})
}
// A lamp is far brighter than anything it lights. Given as light it glows by itself, in the lens and in the eye.
export function realLamps(scene){
  const seen=new Set();
  scene.traverse(o=>{for(const m of [].concat(o.material||[])){
    if(seen.has(m)||!m.isMeshBasicMaterial||m.map||m.alphaMap||m.transparent||m.userData.lamp)continue;seen.add(m);
    const c=m.color;if(.2126*c.r+.7152*c.g+.0722*c.b<.45||Math.min(c.r,c.g,c.b)<.2)continue;
    m.userData.lamp=true;m.toneMapped=true;c.multiplyScalar(2.6);m.needsUpdate=true
  }})
}
// Window panes: smooth, and drawn so that they mirror in full (the rest of it is in light.js).
export function realGlass(scene){
  const seen=new Set();
  scene.traverse(o=>{for(const m of [].concat(o.material||[])){
    if(seen.has(m)||!m.isMeshStandardMaterial||!m.transparent||m.map||m.alphaMap||m.bumpMap||m.opacity>.66||/water|petal/i.test(m.name))continue;seen.add(m);
    m.premultipliedAlpha=true;m.roughness=Math.min(m.roughness,.05);m.needsUpdate=true
  }})
}
// A colour given for the screen (the haze), as light.
export function asLight(T,colour,eyes){
  const curve=x=>{const a=x*x,b=a*a;return 15.5*b*a-40.14*b*x+31.96*b-6.868*a*x+.4298*a+.1191*x-.00232},out=new T.Color();
  for(const k of ['r','g','b']){const y=Math.pow(Math.pow(colour[k]/1.13,.80645),.454545);let lo=0,hi=1;for(let i=0;i<30;i++){const m=(lo+hi)/2;curve(m)<y?lo=m:hi=m}out[k]=Math.pow(2,lo*16.499999-12.47393)/eyes}
  return out
}
export {unfilm};
export function finisher(T,renderer,{small=false}={}){
  const gl=renderer.getContext();if(!renderer.capabilities.isWebGL2||!(renderer.extensions.has('EXT_color_buffer_float')||renderer.extensions.has('EXT_color_buffer_half_float')))return null;
  ink.value||=new T.Vector4(0,1.5,1.5,1.5);
  const half={type:T.HalfFloatType,minFilter:T.LinearFilter,magFilter:T.LinearFilter,depthBuffer:false},scene=new T.Scene(),lens=new T.OrthographicCamera(-1,1,1,-1,0,1),quad=new T.Mesh(new T.PlaneGeometry(2,2));quad.frustumCulled=false;scene.add(quad);
  const depth=new T.DepthTexture(4,4);depth.type=T.UnsignedIntType;depth.minFilter=depth.magFilter=T.NearestFilter;
  const light=new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType,samples:4,depthTexture:depth}),nook=[0,1].map(()=>new T.WebGLRenderTarget(4,4,{...half,type:T.UnsignedByteType})),glow=Array.from({length:small?4:5},()=>new T.WebGLRenderTarget(4,4,half));
  const pass=(uniforms,fragmentShader,more={})=>new T.ShaderMaterial({uniforms,depthTest:false,depthWrite:false,toneMapped:false,vertexShader:'varying vec2 at;void main(){at=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'precision highp float;varying vec2 at;\n'+fragmentShader,...more});
  const eye={near:{value:.1},far:{value:2700},tall:{value:new T.Vector2()},size:{value:new T.Vector2()}},read=`uniform sampler2D tDepth;uniform float near,far;uniform vec2 tall,size;
float away(vec2 p){float d=texture2D(tDepth,p).r;return near*far/(far-d*(far-near));}
vec3 spot(vec2 p){float z=away(p);return vec3((p*2.-1.)*tall*z,-z);}`;
  // How closed in is this point? Ten looks round it, out to a metre and a bit, turned from pixel to pixel.
  const shut=pass({tDepth:{value:depth},...eye},read+`
void main(){
  vec3 p=spot(at);if(-p.z>90.){gl_FragColor=vec4(1.);return;}
  vec2 t=1./size;vec3 a=spot(at+vec2(t.x,0.))-p,b=p-spot(at-vec2(t.x,0.)),c=spot(at+vec2(0.,t.y))-p,d=p-spot(at-vec2(0.,t.y));
  vec3 n=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(d.z)?c:d));
  float turn=6.2832*fract(52.9829189*fract(dot(floor(at*size),vec2(.06711056,.00583715)))),sum=0.;
  for(int i=0;i<LOOKS;i++){
    float k=(float(i)+.5)/float(LOOKS),r=1.25*k*sqrt(k)+.015,q=float(i)*2.39996+turn;vec2 o=vec2(cos(q),sin(q))*min(r/(-p.z),.35)/(2.*tall);
    vec3 v=spot(at+o)-p;float vv=dot(v,v),reach=1.45;sum+=max(dot(v,n)-.012*(-p.z)*.35-.006,0.)/(sqrt(vv)+.03)*clamp(1.-vv/(reach*reach),0.,1.);
  }
  float open=clamp(1.-1.75*sum/float(LOOKS),0.,1.);gl_FragColor=vec4(mix(open,1.,smoothstep(55.,90.,-p.z)));
}`,{defines:{LOOKS:small?7:12}});
  // Smooth it along the surface, never across an edge.
  const even=pass({tDepth:{value:depth},tNook:{value:null},way:{value:new T.Vector2()},...eye},read+`
uniform sampler2D tNook;uniform vec2 way;
void main(){float z=away(at),s=texture2D(tNook,at).r*.2,w=.2;
  for(int i=1;i<=3;i++){float g=i==1?.17:i==2?.12:.07;for(int k=-1;k<=1;k+=2){vec2 q=at+way*float(i*k);float h=g*max(0.,1.-abs(away(q)-z)/(.05*z+.03));s+=texture2D(tNook,q).r*h;w+=h;}}
  gl_FragColor=vec4(s/w);}`);
  const down=pass({t:{value:null},px:{value:new T.Vector2()},first:{value:0}},`uniform sampler2D t;uniform vec2 px;uniform float first;
vec3 g(vec2 o){vec3 c=min(texture2D(t,at+o*px).rgb,vec3(24.));if(first>.5){float l=dot(c,vec3(.2126,.7152,.0722));c*=smoothstep(.95,2.6,l)/(1.+l*.12);}return c;}
void main(){gl_FragColor=vec4(g(vec2(0.))*.2+(g(vec2(-1.,-1.))+g(vec2(1.,-1.))+g(vec2(-1.,1.))+g(vec2(1.,1.)))*.125+(g(vec2(-2.,0.))+g(vec2(2.,0.))+g(vec2(0.,-2.))+g(vec2(0.,2.)))*.075,1.);}`);
  const rise=pass({t:{value:null},px:{value:new T.Vector2()},much:{value:1}},`uniform sampler2D t;uniform vec2 px;uniform float much;
void main(){vec3 c=texture2D(t,at).rgb*4.;for(int k=-1;k<=1;k+=2){c+=2.*(texture2D(t,at+vec2(px.x*float(k),0.)).rgb+texture2D(t,at+vec2(0.,px.y*float(k))).rgb);c+=texture2D(t,at+px*vec2(float(k),1.)).rgb+texture2D(t,at+px*vec2(float(k),-1.)).rgb;}gl_FragColor=vec4(c/16.*much,1.);}`,{blending:T.AdditiveBlending,transparent:true});
  const last=pass({tLight:{value:light.texture},tNook:{value:null},tGlow:{value:null},eyes:{value:new T.Vector3(1.5,1.5,1.5)},seed:{value:0},on:{value:new T.Vector2(1,1)}},film+`uniform sampler2D tLight,tNook,tGlow;uniform vec3 eyes;uniform float seed;uniform vec2 on;
float grain(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+seed)*43758.5453);}
void main(){
  vec3 c=texture2D(tLight,at).rgb;float l=dot(c*eyes,vec3(.2126,.7152,.0722)),shut=texture2D(tNook,at).r;
  // The sun reaches into corners that the sky cannot: full light keeps half of its darkening.
  shut=mix(shut,1.,.55*smoothstep(.7,2.2,l));c*=mix(1.,shut,on.x);c+=texture2D(tGlow,at).rgb*.055*on.y;
  vec2 v=at-.5;c*=1.-.14*dot(v,v);
  c=filmed(c*eyes);c=mix(c*12.92,1.055*pow(max(c,vec3(0.)),vec3(1./2.4))-.055,step(vec3(.0031308),c));
  gl_FragColor=vec4(c+(grain(gl_FragCoord.xy)-.5)*(1.6/255.),1.);
}`);
  const run=(m,to)=>{quad.material=m;renderer.setRenderTarget(to);renderer.render(scene,lens)};let W=0,H=0;
  const fit=()=>{const s=renderer.getDrawingBufferSize(new T.Vector2());if(s.x===W&&s.y===H)return;W=s.x;H=s.y;light.setSize(W,H);const w=Math.ceil(W/2),h=Math.ceil(H/2);for(const n of nook)n.setSize(w,h);eye.size.value.set(w,h);glow.forEach((g,i)=>g.setSize(Math.max(2,W>>i+1),Math.max(2,H>>i+1)))};
  let tries=0;const works=()=>{
    // The first frames say whether this driver takes the steps. If not: once more without the extra samples, then not at all.
    if(tries>3)return true;const bad=gl.getError();if(!bad){tries++;return true}
    if(light.samples){light.samples=0;light.dispose();W=0;return null}return false
  };
  return {draw(world,camera,white=[1,1,1]){
    if(tries<4)while(gl.getError());
    const auto=renderer.info.autoReset;if(auto)renderer.info.reset();renderer.info.autoReset=false;
    fit();const eyes=renderer.toneMappingExposure;ink.value.set(1,eyes*white[0],eyes*white[1],eyes*white[2]);
    const {near,far,projectionMatrix:{elements:e}}=camera;eye.near.value=near;eye.far.value=far;eye.tall.value.set(1/e[0],1/e[5]);
    renderer.setRenderTarget(light);renderer.clear();renderer.render(world,camera);
    const air=near>1;if(!air){run(shut,nook[0]);for(const [i,x,y] of [[0,1,0],[1,0,1]]){even.uniforms.tNook.value=nook[i].texture;even.uniforms.way.value.set(x/eye.size.value.x*1.4,y/eye.size.value.y*1.4);run(even,nook[1-i])}}
    let from=light;down.uniforms.first.value=1;for(const g of glow){down.uniforms.t.value=from.texture;down.uniforms.px.value.set(1/from.width,1/from.height);run(down,g);from=g;down.uniforms.first.value=0}
    const auto_=renderer.autoClear;renderer.autoClear=false;for(let i=glow.length-1;i>0;i--){rise.uniforms.t.value=glow[i].texture;rise.uniforms.px.value.set(1/glow[i].width,1/glow[i].height);run(rise,glow[i-1])}renderer.autoClear=auto_;
    last.uniforms.tNook.value=nook[0].texture;last.uniforms.tGlow.value=glow[0].texture;last.uniforms.eyes.value.set(eyes*white[0],eyes*white[1],eyes*white[2]);last.uniforms.seed.value=(last.uniforms.seed.value+.37)%10;last.uniforms.on.value.set(air?0:1,1);
    run(last,null);ink.value.set(0,eyes,eyes,eyes);renderer.info.autoReset=auto;
    const fine=works();return fine===null?this.draw(world,camera,white):fine
  }}
}
