// Wood that is wood. One scan of walnut (mats/wood.webp, made by render/bake-wood.py) lies on every wooden piece at its true
// size, however large the piece is. The grain runs along a slat, a rail, a deck board or a table top. A wide top is glued
// up from planks. A wall or a counter front is veneer: upright sheets, every second one mirrored. The ends show end grain.
// No two pieces show the same spot of the scan, and none is quite as light as its neighbour.
//   api.timber(material,{plank,sheet,ring,worn})   plank and sheet are widths in metres; ring: a flat ring, its boards
//                                                  bent along it; worn: 0 lacquered … 1 out in the weather
// The colour is the material's own: api.WALNUT, api.OAK and api.DECK are the three in use.
const grain=`
uniform sampler2D uWood;
// vPieceO is one number for the whole piece, but comes in a hair different at every dot: it is rounded before use.
float tmRnd(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float tmDeep;vec2 tmLeanX,tmLeanY;float tmSlope;
vec3 timberAt(vec3 base,float PLANK,float SHEET,bool ring,float worn){
  vec3 a=abs(vPieceN),s=vPieceS,P=vPieceP;int f=a.x>a.y&&a.x>a.z?0:a.y>a.z?1:2;float u,v,W,own=floor(vPieceO*4096.+.5)*.0317;bool leaf=false,end_=false;
  if(ring){float r=length(P.xy),t=atan(P.y,P.x);float len=2.4,k=6.2832*r/len;float b=floor(t*r/len);u=t*r;v=r;W=1e3;own+=b*.731;}
  else{
    int g=s.x>=s.y&&s.x>=s.z?0:s.y>=s.z?1:2;leaf=s.y>.9&&max(s.x,s.z)>.9;if(leaf&&f!=1)g=1;
    int c=3-f-g;end_=f==g;if(end_){c=f==0?1:0;g=3-f-c;}
    u=P[g];v=P[c];W=s[c];
  }
  float n=ring?1.:max(1.,floor(W/(leaf&&!end_?SHEET:PLANK)+.5)),w=W/n,x=ring?0.:v/w+.5*n,i=clamp(floor(x),0.,n-1.),q=ring?v:(x-i)*w;
  float pair=leaf?floor(i*.5):i,turn=leaf&&mod(i,2.)>.5?-1.:1.,r=tmRnd(vec2(pair+.37,own)),r2=tmRnd(vec2(i+7.1,own+3.3));if(turn<0.)q=w-q;
  vec2 size=vec2(1./.8),uv=vec2(u,q)*size+vec2(r*7.31,r*3.77),dx=vec2(dFdx(u),turn*dFdx(v))*size,dy=vec2(dFdy(u),turn*dFdy(v))*size;
  // The ends: the rings lie close, and the wood drinks more finish.
  if(end_){uv=vec2(uv.x*.6,uv.y*2.7);dx*=vec2(.6,2.7);dy*=vec2(.6,2.7);}
  float t=textureGrad(uWood,uv,dx,dy).r/.42,broad=textureGrad(uWood,uv*vec2(.21,.137)+.31,dx*vec2(.21,.137),dy*vec2(.21,.137)).r/.42;
  float px=max(length(dx),length(dy))*.8,near_=clamp(1.6-px/.0007,0.,1.);
  tmSlope=0.;if(near_>0.)tmSlope=near_*(textureGrad(uWood,uv+vec2(0.,.0007),dx,dy).r/.42-t)*mix(.17,.75,worn);
  tmLeanX=vec2(turn*dFdx(v),turn*dFdy(v));
  t*=mix(1.,broad,.62);float tone=.86+.28*r2;
  vec3 c=base*tone*pow(vec3(max(t,.02)),vec3(1.,1.22,1.5))*mix(vec3(1.),vec3(1.05,1.,.93),r);
  if(n>1.5){float m=min(q,w-q),line=clamp((.0006-m)/max(px,1e-5)+.5,0.,1.)*min(1.,.0009/max(px,1e-5));c*=1.-(leaf?.55:.4)*line;}
  if(end_)c*=.62;
  tmDeep=clamp((end_?.62:mix(.44,.74,worn))+.16*(1.-t),.2,.95);
  return c;
}
`;
const bent=`{vec3 eX=dFdx(vViewPosition),eY=dFdy(vViewPosition),a=cross(eY,normal),b=cross(normal,eX);float d=dot(eX,a);if(abs(d)>1e-14)normal=normalize(abs(d)*normal+sign(d)*tmSlope*(tmLeanX.x*a+tmLeanX.y*b));}`;
export function woodwork(api){
 const {T}=api,phone=typeof matchMedia==='function'&&matchMedia('(pointer:coarse)').matches;let map=null;
 const scan=()=>{if(!map){map=api.picture('wood.webp',1024,2048,(c,w,h)=>{c.fillStyle='#adadad';c.fillRect(0,0,w,h)});map.wrapS=map.wrapT=T.RepeatWrapping;map.anisotropy=phone?4:8}return map};
 api.WALNUT=0x553c2b;api.OAK=0xa3805a;api.DECK=0x70543f;api.CEDAR=0x9c6a42;
 // A new material in that wood or stone, for the modules that build with it.
 const fresh=(color,name)=>{const m=new T.MeshStandardMaterial({color,roughness:.7,metalness:0});m.name=name;return m};
 api.woods=(color,name,o)=>api.timber(fresh(color,name),o);api.stonework=(color,o)=>{const m=fresh(color,'Cast stone');return api.cast?.(m,o)||m};
 let bed;api.earth=()=>{if(!bed){bed=fresh(0x4a3527,'Mulch');api.mulch?.(bed)}return bed};
 api.timber=(m,{plank=.16,sheet=.61,ring=false,worn=0}={})=>{
  m.name||='Walnut';m.defines.PIECE='';if(typeof document==='undefined'||!document.createElementNS)return m;
  const how=[plank.toFixed(3),sheet.toFixed(3),ring,worn.toFixed(2)].join(',');m.customProgramCacheKey=()=>'timber '+how;
  m.onBeforeCompile=s=>{s.uniforms.uWood={value:scan()};
   s.fragmentShader=s.fragmentShader.replace('void main() {',grain+'\nvoid main() {').replace('#include <map_fragment>',`diffuseColor.rgb=timberAt(diffuseColor.rgb,${how});`)
    .replace('#include <roughnessmap_fragment>','float roughnessFactor=tmDeep;').replace('#include <normal_fragment_maps>',bent)};
  return m
 }
}
