// The light of the walk. Three things a game of twenty years ago did not have:
//  1. Bounced light. render/bake-light.py measures, in the traced scene of the look-around pictures, how much light
//     falls on a small face looking each of six ways, at some 230,000 points of the campus. Every surface reads
//     that instead of one flat sky colour, so a bay is darker at its back wall, a canopy shades what stands under
//     it, a lamp warms the wall next to it and red walls tint the floor.
//  2. One sun for the whole campus. Two shadow pictures travel with the visitor: a fine one around him and a wide
//     one ahead of him. A shadow is crisp where it starts and softer the farther it falls.
//  3. Reflections that know where they are: fifteen traced pictures, all the way round, of the bays, the benches, a
//     classroom, the offices, eight places in the Commons and the boulevard (render/bake-mirrors.py). A ray is
//     followed to the wall it meets and looked up from there, so windows and lamps lie on a polished floor where
//     they should and move as they should. Elsewhere the sky shines, as far as that place can see it.
// Everything is in the units of the traced scene: its sun is 4.63 strong there, `SUN` here.
export const SUN=2.9;
const TRACED=4.63,BRIGHTEST=4,W=116,H=116,D=70;
// Open sky, the same six ways (+x -x +y -y +z -z), as measured on the open lawns.
export const OPEN=[.49,.99,1.47,.37,.60,.86];
const declare=`
uniform highp sampler3D uBounce;uniform float uBounceOn;uniform mat4 uCabin[2];
vec4 bounceTap(vec2 g,float s){return textureLod(uBounce,vec3((g+.5)/vec2(${W}.,${H}.),(s+.5)/${D}.),0.);}
vec3 bounceEven=vec3(0.);
// Light on a face that looks along n (irradiance over the whole half sphere), and how much of the open sky a mirror
// there would find along r.
vec3 bounceRead(vec2 g,float y,float first,float count,vec3 n,vec3 r,out float mirror){
  vec4 a=bounceTap(g,first+y),b=bounceTap(g,first+count+y);vec3 even=a.rgb*a.rgb*a.rgb*${BRIGHTEST.toFixed(1)};
  float up=a.a*6.,down=b.r*6.,east=b.g*6.,west=b.b*6.,south=b.a*6.,north=max(6.-up-down-east-west-south,0.);
  vec3 q=n*n,s=r*r,seen=vec3(r.x>0.?east:west,r.y>0.?up:down,r.z>0.?south:north),open=vec3(r.x>0.?${OPEN[0]}:${OPEN[1]},r.y>0.?${OPEN[2]}:${OPEN[3]},r.z>0.?${OPEN[4]}:${OPEN[5]});
  mirror=dot(even,vec3(.2126,.7152,.0722))*dot(s,seen)/dot(s,open);
  return even*dot(q,vec3(n.x>0.?east:west,n.y>0.?up:down,n.z>0.?south:north));
}
// A place in one of the four halls: along the front, up, and out from the middle of the campus.
vec3 hallOf(vec3 v,vec3 at,bool side){return side?(at.x<0.?vec3(-v.z,v.y,-v.x):vec3(v.z,v.yx)):(at.z<0.?vec3(v.xy,-v.z):vec3(-v.x,v.yz));}
// The strip under the wall cabinets of a bench (garages-bench.js): a line of light 3.5 m long, 1.40 m up.
vec3 benchLight(vec3 q,vec3 n){
  float a=mod(q.x+24.,6.)-3.;vec3 l=vec3(clamp(a,-1.74,1.74)-a,1.402-q.y,52.415-q.z);if(l.y<.0)return vec3(0.);
  float d=length(l)+.01,seen=q.y>.9?1.:smoothstep(-.05,.25,1.01*l.z-l.y);return vec3(1.,.87,.68)*.85*seen*max(dot(n,l),0.)/d*(l.y/d)/d;
}
// Lamps in a row, each a round pane that looks straight down: how many, how far apart, how high, how far out.
float hangingLamps(vec3 q,vec3 n,vec4 row,float reach){
  float sum=0.;for(int i=0;i<4;i++){if(float(i)>=row.x)break;vec3 l=vec3((float(i)-.5*(row.x-1.))*row.y,row.z,row.w)-q;float d2=dot(l,l)+.03;sum+=max(dot(n,l),0.)*max(l.y,0.)/(d2*d2);}
  return sum*(1.-smoothstep(1.5,2.6,length(vec2(max(abs(q.x)-row.y*1.5,0.),q.z-row.w))));
}
vec3 bounceAt(vec3 p,vec3 n,vec3 r,out float mirror){vec3 lamps_=vec3(0.);
  // Read a little off the surface, so a wall never asks the points on its other side.
  vec3 o=p+n*vec3(.62,.42,.62);vec2 e=abs(o.xz);float d=max(e.x,e.y),w=min(e.x,e.y);bool house=o.z<-32.&&e.x<24.6;
  if(d>32.55&&d<53.1&&w<24.35&&o.y<(house?17.55:12.7)){
    // One of the four halls, each turned to its own front.
    vec3 h=e.x>e.y?(o.x<0.?vec3(-o.z,-o.x,1.):vec3(o.z,o.x,3.)):(o.z<0.?vec3(o.x,-o.z,0.):vec3(-o.x,o.z,2.));
    float y=o.y<7.3?clamp((o.y-.15)/6.05*6.,0.,6.):o.y<12.8?7.+clamp((o.y-8.4)/3.7*4.,0.,4.):12.+clamp((o.y-13.1)/3.8*4.,0.,4.);
    vec3 c=bounceRead(vec2(clamp((h.x+23.8)/47.6*48.,0.,48.),h.z*21.+clamp((h.y-33.1)/19.5*20.,0.,20.)),y,24.,17.,n,r,mirror);
    if(d>49.5&&p.y<1.7&&uBounceOn>.5)c+=benchLight(hallOf(p,p,e.x>e.y),hallOf(n,p,e.x>e.y))*1.5966;
    return c;
  }
  // The kitchen of the food truck and the wrench board have lamps of their own, in spaces far smaller than the steps
  // of the measurement.
  vec3 k=abs((uCabin[0]*vec4(p-n*.01,1.)).xyz);if(max(k.x,max(k.y,k.z))<1.){mirror=.8;return vec3(2.5,2.25,1.8)*(.72+.28*n.y);}
  k=abs((uCabin[1]*vec4(p,1.)).xyz);if(max(k.x,max(k.y,k.z))<1.){mirror=1.4;return vec3(3.4,3.2,2.85)*(.75+.25*n.y);}
  // Hanging lamps: four over the counter of the coffee bar, three over the billiards table (hangout.js places both).
  if(o.y<2.7&&abs(p.x)<16.&&abs(p.z)<7.){
    if(p.x<-10.2)lamps_=hangingLamps(vec3(3.47-p.z,p.y,p.x+13.29),vec3(-n.z,n.y,n.x),vec4(4.,1.0733,1.92,.782),1.)*vec3(1.,.83,.60)*.62;
    else if(p.x>10.2)lamps_=hangingLamps(vec3(p.z+3.5,p.y,12.84-p.x),vec3(n.z,n.y,-n.x),vec4(3.,.772,2.07,0.),1.)*vec3(1.,.86,.66)*.85;
  }
  float near_=1.-smoothstep(52.,56.5,max(d,o.y*1.6+14.));vec3 c=lamps_*1.5966;mirror=0.;
  if(near_>0.){float m;c+=near_*bounceRead(clamp(o.xz+57.,0.,114.),clamp(log(max((o.y+.45)/2.13+1.,1.))/.2295,0.,11.),0.,12.,n,r,m);mirror+=near_*m;}
  if(near_<1.){float m;c+=(1.-near_)*bounceRead(clamp((o.xz-vec2(-210.,-130.))/6.,vec2(0.),vec2(87.,105.)),clamp(log(max((o.y-.6)/3.83+1.,1.))/.42,0.,5.),58.,6.,n,r,m);mirror+=(1.-near_)*m;}
  return c;
}
`;
const mirror=`
uniform mediump sampler2DArray uMirror;
vec3 mirrorTap(float layer,vec3 d,float lod){d=normalize(d);return textureLod(uMirror,vec3(atan(d.x,-d.z)*.15915494+.5,acos(clamp(d.y,-1.,1.))*.31830989,layer),lod).rgb*2.4;}
// Where a ray that starts at p leaves the room, seen from the place the picture was taken.
vec3 mirrorRay(vec3 p,vec3 r,vec3 lo,vec3 hi,vec3 eye){vec3 s=vec3(r.x<0.?-1.:1.,r.y<0.?-1.:1.,r.z<0.?-1.:1.),t=(mix(lo,hi,s*.5+.5)-p)*s/max(abs(r),vec3(1e-4));return p+r*max(min(t.x,min(t.y,t.z)),.02)-eye;}
// What stands round the Commons, blended from the two pictures taken nearest to the place.
vec3 mirrorCommons(vec3 p,vec3 r,float lod){
    vec3 c;
    vec3 at[8]=vec3[8](vec3(0.,1.2,5.4),vec3(16.,1.6,16.),vec3(21.3,1.6,21.3),vec3(-16.4,1.6,-16.4),vec3(16.4,1.6,-16.4),vec3(-15.2,1.6,15.2),vec3(0.,1.,21.5),vec3(-10.6,1.4,3.47));
    float a=0.,b=0.;int i=0,j=0;for(int k=0;k<8;k++){vec3 q=p-at[k];float n=1./(dot(q,q)+.6);n*=n;if(n>a){b=a;j=i;a=n;i=k;}else if(n>b){b=n;j=k;}}
    vec3 lo=vec3(-32.7,min(0.,p.y),-32.7),hi=vec3(32.7,46.,32.7);c=mirrorTap(5.+float(i),mirrorRay(p,r,lo,hi,at[i]),lod);
    if(b>.02*a)c=mix(c,mirrorTap(5.+float(j),mirrorRay(p,r,lo,hi,at[j]),lod),b/(a+b));
    return c;
}
bool mirrorAt(vec3 p,vec3 r,float rough,out vec3 c){
  float lod=clamp(log2(max(float(textureSize(uMirror,0).x)*.318*rough*rough,1.)),0.,8.);vec2 e=abs(p.xz);float d=max(e.x,e.y),w=min(e.x,e.y);
  if(d>32.7&&d<53.05&&w<24.3&&p.y<(p.z<-32.&&e.x<24.6?17.55:12.75)){
    // Every hall as if it were the north one.
    vec3 h,v;if(e.x>e.y){if(p.x<0.){h=vec3(-p.z,p.y,p.x);v=vec3(-r.z,r.y,r.x);}else{h=vec3(p.z,p.y,-p.x);v=vec3(r.z,r.y,-r.x);}}else if(p.z<0.){h=p;v=r;}else{h=vec3(-p.x,p.y,-p.z);v=vec3(-r.x,r.y,-r.z);}
    if(p.y<7.3){
      float k=smoothstep(51.35,51.6,-h.z)*(1.-smoothstep(2.05,2.3,h.y));c=vec3(0.);
      if(k<1.)c+=(1.-k)*mirrorTap(0.,mirrorRay(h,v,vec3(-23.67,0.,-52.66),vec3(23.67,6.4,-33.),vec3(-15.,1.7,-40.5)),lod);
      if(k>0.)c+=k*mirrorTap(1.,mirrorRay(vec3(mod(h.x+24.,6.)-3.,h.yz),v,vec3(-27.,0.,-52.64),vec3(27.,6.4,-33.),vec3(0.,1.12,-51.72)),lod);
      return true;
    }
    if(p.z<-32.&&e.x<24.6){bool up=p.y>12.85;c=mirrorTap(up?4.:3.,mirrorRay(h,v,up?vec3(-23.7,12.95,-52.7):vec3(-23.7,8.26,-52.7),up?vec3(23.7,17.1,-32.9):vec3(23.7,12.5,-32.9),up?vec3(-10.,14.3,-41.8):vec3(3.2,9.6,-42.3)),lod);return true;}
    float m=h.x-15.87*floor(h.x/15.87+.5);bool room=h.z<-40.;c=mirrorTap(2.,mirrorRay(vec3(m,h.yz),v,vec3(room?-7.8:-23.7,8.25,-52.6),vec3(room?7.8:23.7,12.3,-33.),vec3(0.,9.75,-43.5)),lod);return true;
  }
  if(d<33.&&p.y<10.){
    c=mirrorCommons(p,r,lod);
    return true;
  }
  if(abs(p.x-46.)<27.&&p.z>108.&&p.z<470.&&p.y<24.){
    float k=smoothstep(385.,415.,p.z);vec3 lo=vec3(19.5,0.,-4000.),hi=vec3(72.5,900.,4000.);c=vec3(0.);
    if(k<1.)c+=(1.-k)*mirrorTap(13.,mirrorRay(p,r,lo,hi,vec3(46.,1.9,clamp(p.z,140.,400.))),lod);if(k>0.)c+=k*mirrorTap(14.,mirrorRay(p,r,lo,hi,vec3(46.,1.9,436.)),lod);return true;
  }
  return false;
}
`;
const spread=`
{
  vec3 bP=cameraPosition-(vec4(vViewPosition,0.)*viewMatrix).xyz,bN=inverseTransformDirection(geometryNormal,viewMatrix),bR=inverseTransformDirection(reflect(-geometryViewDir,geometryNormal),viewMatrix);float bM;
  vec3 bE=bounceAt(bP,bN,bR,bM)*${(SUN/TRACED).toFixed(4)};
  bounceEven=bE;
  #if defined(RE_IndirectDiffuse)
    irradiance=mix(irradiance,bE,uBounceOn);iblIrradiance*=1.-uBounceOn;
  #endif
  #if defined(RE_IndirectSpecular)
    float bS=mix(1.,.62*clamp(bM,0.,1.15),uBounceOn);radiance*=bS;clearcoatRadiance*=bS;
    #ifndef NO_MIRROR
      vec3 bC;if(uBounceFlag.y>.5&&(material.roughness<.78||metalnessFactor>.3)&&mirrorAt(bP,bR,material.roughness,bC))radiance=bC*min(1.,.35+bM*1.4);
    #endif
  #endif
}
`;
// The sun's shadow. Near the visitor the edge widens with the distance the shadow has fallen (the sun is half a
// degree across). Farther off one softness serves.
const shade=`
#if defined(USE_SHADOWMAP)&&NUM_DIR_LIGHT_SHADOWS>1
uniform vec4 uSunReach;
float sunDepth(sampler2D m,vec2 uv){return unpackRGBAToDepth(texture2D(m,uv));}
float sunNear(vec3 c){
  float turn=6.2832*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),texel=1./directionalLightShadows[0].shadowMapSize.x,z=c.z+directionalLightShadows[0].shadowBias,far_=0.,hit=0.;
  for(int i=0;i<SUN_FEEL;i++){float f=sqrt((float(i)+.5)/float(SUN_FEEL)),a=float(i)*2.39996+turn;float d=sunDepth(directionalShadowMap[0],c.xy+vec2(cos(a),sin(a))*f*texel*uSunReach.x);if(d<z){far_+=z-d;hit+=1.;}}
  if(hit<.5)return 1.;
  float soft=clamp(far_/hit*uSunReach.y,1.1,uSunReach.z),lit=0.;
  for(int i=0;i<SUN_TAPS;i++){float f=sqrt((float(i)+.5)/float(SUN_TAPS)),a=float(i)*2.39996+turn;lit+=step(z,sunDepth(directionalShadowMap[0],c.xy+vec2(cos(a),sin(a))*f*texel*soft));}
  return lit/float(SUN_TAPS);
}
float sunWide(vec3 c){
  float texel=1./directionalLightShadows[1].shadowMapSize.x,z=c.z+directionalLightShadows[1].shadowBias,lit=0.;vec2 q=c.xy/texel-.5,f=fract(q);q=(floor(q)+.5)*texel;
  // Nine neighbours, blended by where the point lies between them: smooth, without grain.
  for(int j=-1;j<=2;j++)for(int i=-1;i<=2;i++){vec2 o=vec2(float(i),float(j)),w=clamp(vec2(2.)-abs(o-f),0.,1.);lit+=w.x*w.y*step(z,sunDepth(directionalShadowMap[1],q+o*texel));}
  return lit/9.;
}
float sunlit(vec3 a,vec3 b){
  vec2 e=abs(a.xy-.5),g=abs(b.xy-.5);float k=smoothstep(.44,.485,max(e.x,e.y)),out_=smoothstep(.44,.495,max(g.x,g.y)),lit=1.;
  if(k<1.&&a.z<1.)lit=sunNear(a);
  if(k>0.)lit=mix(lit,out_<1.&&b.z<1.?mix(sunWide(b),1.,out_):1.,k);
  return lit;
}
#endif
`;
// No real surface is one flat colour. Paint, steel and plastic that carry no picture of their own get the faint clouds
// and the uneven shine that cleaning, hands and dust leave (read out of mats/stone-face.webp, three sizes).
const handled=`
#if !defined(USE_MAP)&&!defined(USE_ROUGHNESSMAP)
{
  vec3 hP=cameraPosition-(vec4(vViewPosition,0.)*viewMatrix).xyz,hN=abs(normalize(cross(dFdx(hP),dFdy(hP))));vec2 hU=hN.y>.6?hP.xz:hN.x>hN.z?hP.zy:hP.xy;
  float hA=texture2D(uWear,hU*.37).b,hB=texture2D(uWear,hU.yx*1.9+.3).b,hC=texture2D(uWear,hU*.083+.7).b,hS=(hA+hB*.7+hC*1.3)/3.-.715;
  // Nobody touches a ceiling, and metal is kept.
  float hM=uWearOn*(1.-.7*smoothstep(.2,.6,metalnessFactor))*mix(.12,1.,smoothstep(-.8,-.3,inverseTransformDirection(normalize(vNormal),viewMatrix).y));
  diffuseColor.rgb*=1.+hM*clamp(hS*1.3,-.05,.05);roughnessFactor=clamp(roughnessFactor*(1.-hM*clamp(hS*4.5,-.24,.20)),.03,1.);
}
#endif
`;
// No real edge is a razor. Boxes and cylinders are bent round over their last three millimetres, so an edge catches
// the light as it does on a table, a door or a machine. vPieceP is the place on the piece in its own metres, vPieceS
// its size, vPieceN the way its face looks, vPieceK what studio.js marked the corner with.
const pieces='#ifdef PIECE\nvarying vec3 vPieceP,vPieceS,vPieceN;varying float vPieceK,vPieceO;\n#endif\n';
const measured=`
#ifdef PIECE
{
  mat4 pM=modelMatrix;
  #ifdef USE_INSTANCING
    pM=pM*instanceMatrix;
  #endif
  vPieceS=vec3(length(pM[0].xyz),length(pM[1].xyz),length(pM[2].xyz));vPieceP=position*vPieceS;vPieceN=normal;vPieceK=aPiece;
  vPieceO=fract(dot(pM[3].xyz,vec3(3.1731,7.7193,5.3371)));
}
#endif
`;
const eased=`
#ifdef PIECE
if(abs(vPieceK)>.01){
  vec3 eA=abs(vPieceN),eS=vPieceS;vec2 eD;float eR=.0034;
  if(vPieceK<0.){eD=vec2(-vPieceK*eS.x-length(vPieceP.xz),1.);eR=min(eR,.22*min(eS.x,eS.y));}
  else if(vPieceK>1.5){eD=vec2(eS.y*.5-abs(vPieceP.y),1.);eR=min(eR,.22*min(eS.x,eS.y));}
  else{vec3 e=eS*.5-abs(vPieceP);eD=eA.x>.5?e.yz:eA.y>.5?e.xz:e.xy;eR=min(eR,.22*min(eS.x,min(eS.y,eS.z)));}
  vec3 eX=dFdx(vViewPosition),eY=dFdy(vViewPosition);vec2 eU=dFdx(eD),eV=dFdy(eD);float eOn=clamp(eR/max(length(eX),length(eY))-.55,0.,1.);
  if(eOn>0.&&min(eD.x,eD.y)<eR){
    vec2 k=.7071*clamp(1.-eD/eR,0.,1.),g=eOn*k/sqrt(1.-k*k);
    vec3 a=cross(eY,normal),b=cross(normal,eX);float d=dot(eX,a);
    if(abs(d)>1e-14)normal=normalize(abs(d)*normal+sign(d)*(dot(g,eU)*a+dot(g,eV)*b));
  }
  #ifdef CLAD
  // A building is clad in sheets eight feet long. Between them runs a dark joint of twelve millimetres, and no
  // two sheets hang quite in line, so the sky in them breaks at every joint.
  if(vPieceK>.5&&vPieceK<1.5&&max(eS.x,max(eS.y,eS.z))>3.6){
    vec3 cN=max(floor(eS/2.44+.5),1.),cW=eS/cN,cP=vPieceP/cW+.5*cN,cI=floor(cP+.5),cD=abs(cP-cI)*cW;float cX=max(length(eX),length(eY));
    vec3 cU=step(1.5,cN)*(1.-step(.5,eA))*step(.5,cI)*step(cI,cN-.5),cL=clamp((.006-cD)/cX+.5,0.,1.)*min(1.,.012/cX)*cU;
    float cM=max(cL.x,max(cL.y,cL.z));vec3 cQ=floor(cP)+floor(vPieceO*512.+.5)*vec3(.137,.271,.419)+eA*7.;
    vec3 cR=fract(sin(vec3(dot(cQ,vec3(12.9898,78.233,37.719)),dot(cQ,vec3(39.346,11.135,83.155)),dot(cQ,vec3(73.156,52.235,9.151))))*43.7585);
    normal=normalize(normal+(viewMatrix*vec4((cR-.5)*.016,0.)).xyz);diffuseColor.rgb*=(.96+.08*cR.x)*(1.-.88*cM);roughnessFactor=mix(roughnessFactor,.95,cM);metalnessFactor*=1.-cM;
  }
  #endif
}
#endif
`;
// Glass (realGlass in light-finish.js marks it): what lies behind a pane is dimmed by it, what the pane mirrors is added
// whole. Blended the usual way a pane shows a quarter of what it mirrors, and a wall of windows looks like gauze.
const paned=`
#ifdef PREMULTIPLIED_ALPHA
{
  vec3 pF=F_Schlick(material.specularColor,material.specularF90,saturate(dot(normal,normalize(vViewPosition))));
  gl_FragColor=vec4(max(gl_FragColor.rgb-totalSpecular,vec3(0.))*gl_FragColor.a+totalSpecular,mix(gl_FragColor.a,1.,dot(pF,vec3(.3333))));
}
#endif
`;
// For the panes of the halls (rooms.js), which have a shader of their own.
export const mirrorCode=mirror;
export const wear={value:null},cabin={value:null};
// A small lit space inside something that stands in the open: its middle and half its size, in the group's own metres.
export function litSpace(T,group,middle,half,which=0){group.updateWorldMatrix(true,false);cabin.value?.[which].copy(group.matrixWorld).multiply(new T.Matrix4().makeTranslation(...middle)).multiply(new T.Matrix4().makeScale(...half)).invert()}
export const bounce={value:null},lit={value:0},reach={value:null},mirrors={value:null};
// Goes into the renderer's own standard shader before anything is compiled, so every surface has it: the
// buildings, the furniture that loads later, the lawns, the trees.
export function installLight(T,{small=false}={}){
  const lib=T.ShaderLib.physical,chunk=T.ShaderChunk.lights_fragment_begin,i=chunk.indexOf('#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )'),j=chunk.indexOf('#if ( NUM_RECT_AREA_LIGHTS > 0 )');
  if(i<0||j<0||!lib)return false;
  const sun=`#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )
  DirectionalLight directionalLight=directionalLights[0];getDirectionalLightInfo(directionalLight,directLight);
  #if defined(USE_SHADOWMAP)&&NUM_DIR_LIGHT_SHADOWS>1
    if(receiveShadow&&dot(geometryNormal,directLight.direction)>0.){
      float lit=sunlit(vDirectionalShadowCoord[0].xyz,vDirectionalShadowCoord[1].xyz);
      #ifdef CROWN
        lit=mix(CROWN,1.,lit);   // Leaves and petals let a part of the sun through to the ones behind them.
      #endif
      directLight.color*=lit;
    }
  #endif
  RE_Direct(directLight,geometryPosition,geometryNormal,geometryViewDir,geometryClearcoatNormal,material,reflectedLight);
#endif
`;
  const map=new T.Data3DTexture(new Uint8Array(W*H*D*4),W,H,D);map.format=T.RGBAFormat;map.type=T.UnsignedByteType;map.minFilter=map.magFilter=T.LinearFilter;map.wrapS=map.wrapT=map.wrapR=T.ClampToEdgeWrapping;map.unpackAlignment=1;map.needsUpdate=true;
  // One picture and one switch for every material: a copy of the list of settings still points at these.
  const seen=new T.DataArrayTexture(new Uint8Array(4),1,1,1);seen.needsUpdate=true;seen.clone=()=>seen;mirrors.value=seen;
  map.clone=()=>map;bounce.value=map;reach.value=new T.Vector4(9,60,16,0);const same=v=>{v.clone=()=>v;return v};same(reach.value);
  const flag=new T.Vector2(0,0);flag.clone=()=>flag;lit.value=flag;
    const worn=new T.DataTexture(new Uint8Array([128,128,182,255]),1,1);worn.needsUpdate=true;worn.clone=()=>worn;wear.value=worn;
  const box=[0,1].map(()=>new T.Matrix4().makeTranslation(0,1e6,0));cabin.value=box;
  Object.assign(lib.uniforms,{uCabin:{value:box},uWear:{value:worn},uBounce:{value:map},uMirror:{value:seen},uBounceFlag:{value:flag},uSunReach:{value:reach.value}});
  lib.vertexShader=pieces.replace('#ifdef PIECE','#ifdef PIECE\nattribute float aPiece;')+lib.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n'+measured);
  lib.fragmentShader=pieces+lib.fragmentShader
    .replace('#include <normal_fragment_maps>','#include <normal_fragment_maps>\n'+eased)
    .replace('#include <premultiplied_alpha_fragment>',paned)
    .replace('#include <shadowmap_pars_fragment>','#include <shadowmap_pars_fragment>\n#define SUN_FEEL '+(small?5:8)+'\n#define SUN_TAPS '+(small?9:18)+'\n'+shade)
    .replace('#include <lights_physical_pars_fragment>','#include <lights_physical_pars_fragment>\n'+mirror+declare.replace('uniform float uBounceOn;','uniform vec2 uBounceFlag;\n#define uBounceOn uBounceFlag.x\n'))
    .replace('#include <lights_physical_pars_fragment>','#include <lights_physical_pars_fragment>\nuniform sampler2D uWear;\n#define uWearOn uBounceFlag.x\n')
    .replace('#include <metalnessmap_fragment>','#include <metalnessmap_fragment>\n'+handled)
    .replace('#include <lights_fragment_begin>',chunk.slice(0,i)+sun+chunk.slice(j))
    .replace('#include <lights_fragment_maps>','#include <lights_fragment_maps>\n'+spread);
  return true
}
// The measurements, packed in one gray picture (render/bake-light.py says how).
export async function loadBounce(done=()=>{}){
  if(typeof Image!=='undefined'&&wear.value){const i=new Image();i.onload=()=>{const w=wear.value;w.image=i;w.wrapS=w.wrapT=1000;w.minFilter=1008;w.magFilter=1006;w.generateMipmaps=true;w.isDataTexture=false;w.dispose();w.needsUpdate=true;done()};i.src='./mats/stone-face.webp'}
  const im=await createImageBitmap(await (await fetch('./mats/bounce.webp')).blob(),{colorSpaceConversion:'none',premultiplyAlpha:'none'});
  const c=document.createElement('canvas');c.width=im.width;c.height=im.height;const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(im,0,0);im.close?.();
  const px=g.getImageData(0,0,c.width,c.height).data,map=bounce.value,out=map.image.data,across=c.width/W;
  // Eight gray planes a slice, laid side by side: four for the first slice of a pair (even light and up), and so on.
  for(let z=0;z<D;z++)for(let q=0;q<4;q++){const n=z*4+q,ox=(n%across)*W,oy=Math.floor(n/across)*H;for(let y=0;y<H;y++){let a=((oy+y)*c.width+ox)*4,b=(z*H*W+y*W)*4+q;for(let x=0;x<W;x++,a+=4,b+=4)out[b]=px[a]}}
  map.needsUpdate=true;lit.value.x=1;done()
}
// The sun, and its two shadow pictures. follow() moves them with the visitor and says whether anything was redrawn.
// `shades` are the trees and the furniture: each keeps a list of its copies, nearest first, so a shadow picture
// draws only the ones it can hold.
export function sunlight(T,scene,direction,{small=false}={}){
  const way=new T.Vector3(...direction).normalize(),lamps=[],right=new T.Vector3(),up=new T.Vector3(),at=new T.Vector3(),turn=new T.Matrix4();
  turn.lookAt(way,new T.Vector3(),new T.Vector3(0,1,0));right.setFromMatrixColumn(turn,0);up.setFromMatrixColumn(turn,1);
  for(const [size,bias,normal] of small?[[1024,-.0009,.03],[1024,-.0016,.16]]:[[2048,-.00045,.018],[2048,-.0012,.11]]){
    const l=new T.DirectionalLight(0xfffdf0,lamps.length?0:SUN);l.castShadow=true;l.shadow.mapSize.set(size,size);l.shadow.bias=bias;l.shadow.normalBias=normal;l.shadow.autoUpdate=false;l.shadow.needsUpdate=true;
    scene.add(l,l.target);lamps.push({l,x:1e9,y:0,z:0,half:0})
  }
  lamps[0].l.color.setRGB(1,.985,.905);
  const place=(k,x,y,z,half,deep)=>{
    const s=lamps[k],cam=s.l.shadow.camera,texel=2*half/s.l.shadow.mapSize.x;at.set(x,y,z);
    // Whole steps of one shadow pixel, or every edge would shiver as the visitor walks.
    const r=at.dot(right),u=at.dot(up);at.addScaledVector(right,Math.round(r/texel)*texel-r).addScaledVector(up,Math.round(u/texel)*texel-u);
    s.l.target.position.copy(at);s.l.position.copy(at).addScaledVector(way,deep);s.l.target.updateMatrixWorld();s.l.updateMatrixWorld();
    if(s.half!==half){Object.assign(cam,{left:-half,right:half,top:half,bottom:-half,near:1,far:deep*2});cam.updateProjectionMatrix();s.half=half}
    Object.assign(s,{x,y,z,k});s.l.shadow.needsUpdate=true
  };
  const near=small?13:16,wide=small?80:105;
  // Softness: how far to feel for what throws the shadow, how the edge grows (half a degree of sun), and the widest edge, in shadow pixels.
  const texel=2*near/lamps[0].l.shadow.mapSize.x;reach.value?.set(small?5:9,(near+60)*2*.0093/2/texel,small?7:15,0);
  return {lamp:lamps[0].l,lamps,
    dirty(){for(const s of lamps)s.l.shadow.needsUpdate=true},
    follow(eye,yaw,air,shades=[]){
      let moved=false;
      if(air){if(lamps[1].half!==430){place(1,46,0,130,430,700);place(0,1e4,0,1e4,near,100);moved=true}}
      else{
        const cx=eye.x+Math.sin(yaw)*wide*.42,cz=eye.z-Math.cos(yaw)*wide*.42,a=lamps[0],b=lamps[1];
        if(a.half!==near||Math.hypot(eye.x-a.x,eye.z-a.z)>3.2||Math.abs(eye.y-1.2-a.y)>1.5){place(0,eye.x,eye.y-1.2,eye.z,near,near+60);moved=true}
        if(b.half!==wide||Math.hypot(cx-b.x,cz-b.z)>wide*.24){place(1,cx,0,cz,wide,260);moved=true}
      }
      if(moved)for(const s of shades){
        const n=s.n,d=s.d,[a,b]=lamps;for(let i=0;i<n;i++){d[i]=Math.hypot(s.places[i*16+12]-(s.wide?b.x:eye.x),s.places[i*16+14]-(s.wide?b.z:eye.z));s.order[i]=i}
        s.order.sort((i,j)=>d[i]-d[j]);const far_=s.wide?(air?1e9:wide*1.5+12):near*1.5+s.reach;let m=0;const out=s.o.instanceMatrix.array;
        for(const i of s.order){if(d[i]>far_)break;out.set(s.places.subarray(i*16,i*16+16),m++*16)}
        s.count=m;s.o.instanceMatrix.needsUpdate=true
      }
      return moved
    }}
}

// The fifteen pictures: one tall sheet, each twice as wide as it is high.
export async function loadMirrors(T,done=()=>{}){
  const im=await createImageBitmap(await (await fetch('./mats/mirrors.webp')).blob(),{colorSpaceConversion:'none',premultiplyAlpha:'none'});
  const c=document.createElement('canvas');c.width=im.width;c.height=im.height;const g=c.getContext('2d',{willReadFrequently:true});g.drawImage(im,0,0);im.close?.();
  const w=c.width,h=w/2,n=c.height/h,m=mirrors.value;m.image={data:new Uint8Array(g.getImageData(0,0,w,c.height).data.buffer),width:w,height:h,depth:n};
  m.colorSpace=T.SRGBColorSpace;m.wrapS=T.RepeatWrapping;m.wrapT=T.ClampToEdgeWrapping;m.minFilter=T.LinearMipmapLinearFilter;m.magFilter=T.LinearFilter;m.generateMipmaps=true;m.dispose();m.needsUpdate=true;lit.value.y=1;done()
}
// How bright it is where someone stands, against open air on this day. Pupils and cameras follow it.
export function brightness(x,y,z){
  const px=bounce.value?.image.data;if(!px||!lit.value.x)return null;
  const ax=Math.abs(x),az=Math.abs(z),d=Math.max(ax,az),w=Math.min(ax,az),house=z<-32&&ax<24.6;let u,v,s,indoors=false;const fit=(a,b)=>Math.min(b,Math.max(0,Math.round(a)));
  if(d>32.6&&d<53&&w<24.3&&y<(house?17.5:12.7)){
    const [h,k]=ax>az?(x<0?[-z,1]:[z,3]):(z<0?[x,0]:[-x,2]);u=fit((h+23.8)/47.6*48,48);v=k*21+fit((d-33.1)/19.5*20,20);s=24+(y<7.3?fit((y-.15)/6.05*6,6):y<12.8?7+fit((y-8.4)/3.7*4,4):12+fit((y-13.1)/3.8*4,4));indoors=true
  }else if(d<56){u=fit(x+57,114);v=fit(z+57,114);s=fit(Math.log(Math.max((y+.45)/2.13+1,1))/.2295,11)}
  else{u=fit((x+210)/6,87);v=fit((z+130)/6,105);s=58+fit(Math.log(Math.max((y-.6)/3.83+1,1))/.42,5)}
  const at=((s*H+v)*W+u)*4,f=k=>(px[at+k]/255)**3*BRIGHTEST,sky=.2126*f(0)+.7152*f(1)+.0722*f(2);
  const much=(sky+(indoors?0:1.3))/2.1,part=indoors?.62:.3;return {much,white:[0,1,2].map(k=>Math.pow((sky+.02)/(f(k)+.02),part))}
}
