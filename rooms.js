// The ground-floor rooms of the four halls and the lecture hall. They are modelled and lit in
// Blender (render/interiors) and arrive with their light already worked out: a light picture for
// walls and floors, and light kept in the corners of the furniture. Units in metres.
import * as T from './three.module.js';
import {mirrorCode,mirrors,lit} from './light.js?v=ec069073';
const vertex=`
in vec4 turn;in vec2 tile;in vec4 light;in vec4 spot;
uniform vec4 paint[COLORS];uniform vec4 feel[COLORS];uniform vec3 mids[ROOMS],lows[ROOMS],highs[ROOMS];
out vec3 vAt,vUp;flat out vec3 vEye;out vec2 vTile;out vec3 vLight;out vec2 vPlace;flat out vec4 vPaint;flat out vec4 vFeel;out float vFog;
flat out vec3 mid,high;flat out vec4 low;
#ifdef PANE
out vec3 vWorld;flat out vec3 vX,vZ;
#endif
void main(){
 int i=int(turn.w+.5);vPaint=paint[i];vFeel=feel[i];
 vec3 p=position/500.;vAt=p+lift;vUp=turn.xyz/127.;vTile=tile/700.;
 #ifdef PICTURE
 vPlace=light.xy/65535.;vLight=vec3(0.);
 #else
 float m=light.w/255.;vLight=light.rgb/255.*(m*m*16.);vPlace=vec2(0.);
 #endif
 vEye=transpose(mat3(modelMatrix))*(cameraPosition-modelMatrix[3].xyz)+lift;
 int room=int(spot.w+.5);
 #ifdef PANE
 // A pane mirrors the room the visitor stands in, whichever side of it that is.
 room=-1;for(int k=0;k<ROOMS;k++)if(room<0&&all(greaterThan(vEye,lows[k]-.3))&&all(lessThan(vEye,highs[k]+.3)))room=k;
 #endif
 int known=max(room,0);mid=mids[known];low=vec4(lows[known],float(room));high=highs[known];
 #ifdef PANE
 vWorld=(modelMatrix*vec4(p,1.)).xyz;vX=modelMatrix[0].xyz;vZ=modelMatrix[2].xyz;
 #endif
 vec4 view=modelViewMatrix*vec4(p,1.);vFog=-view.z;gl_Position=projectionMatrix*view;
}`;
const fragment=`
precision highp float;
in vec3 vAt,vUp;flat in vec3 vEye;in vec2 vTile;in vec3 vLight;in vec2 vPlace;flat in vec4 vPaint;flat in vec4 vFeel;in float vFog;
uniform mediump sampler2DArray around;flat in vec3 mid,high;flat in vec4 low;uniform float bright,haze;uniform vec3 hazeColor;
#ifdef PICTURE
uniform sampler2D lightMap;
#endif
#ifdef SURFACE
uniform sampler2D surface,relief;uniform float metres;
#endif
layout(location=0) out highp vec4 pc_fragColor;
#define gl_FragColor pc_fragColor
vec3 seen(vec3 r,float rough){
 // Meet the room's box, then look at that spot from where the picture was taken.
 vec3 a=(high-vAt)/r,b=(low.xyz-vAt)/r,c=max(a,b);float d=max(.05,min(min(c.x,c.y),c.z));
 vec3 q=normalize(mix(r,vAt+r*d-mid,step(d,200.)));
 return textureLod(around,vec3(atan(q.x,-q.z)/6.2831853+.5,.5-asin(clamp(q.y,-1.,1.))/3.1415927,low.w),min(6.5,sqrt(rough)*7.2)).rgb*12.;
}
void main(){
 vec3 n=normalize(vUp),eye=normalize(vEye-vAt);
 if(dot(n,eye)<0.&&!gl_FrontFacing)n=-n;
 float rough=vPaint.w,metal=vFeel.x,glow=vFeel.y;vec3 c=vPaint.rgb;
 if(glow>0.){gl_FragColor=vec4(c*min(glow*.5,mix(2.4,14.,smoothstep(.5,.8,c.b)))*bright,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  return;}
 float dent=1.;
 #ifdef SURFACE
 c*=texture(surface,vTile).rgb;vec4 h=texture(relief,vTile);rough*=h.g;
 // The relief leans the surface. Its slope is read a pixel to the side and a pixel up.
 vec2 ux=dFdx(vTile),uy=dFdy(vTile);vec3 dx=dFdx(vAt),dy=dFdy(vAt);float s=vFeel.z*.001;
 float hx=(textureGrad(relief,vTile+ux,ux,uy).r-h.r)*s,hy=(textureGrad(relief,vTile+uy,ux,uy).r-h.r)*s;
 vec3 r1=cross(dy,n),r2=cross(n,dx);float det=dot(dx,r1);
 vec3 lean=sign(det)*(hx*r1+hy*r2);float far=1./(1.+vFog*vFog*.004);
 if(abs(det)>1e-12)n=normalize(abs(det)*n-lean*far*.8);
 dent=clamp(1.+dot(n-normalize(vUp),vec3(.25,.75,.2))*.9,.6,1.4);
 #endif
 #ifdef PICTURE
 vec3 l=texture(lightMap,vPlace).rgb*REACH;
 #else
 vec3 l=vLight;
 #endif
 float nv=clamp(dot(n,eye),.02,1.);
 // How strongly a surface of this kind mirrors at this angle (Karis, for phones).
 vec4 k=rough*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04);float e=min(k.x*k.x,exp2(-9.28*nv))*k.x+k.y;vec2 ab=vec2(-1.04,1.04)*e+k.zw;
 vec3 f0=mix(vec3(.04),c,metal);vec3 spec=f0*ab.x+ab.y;
 vec3 mirror=seen(reflect(-eye,n),rough);
 // A spot that gets little light also mirrors little: corners, under counters.
 float room=clamp(dot(l,vec3(.3,.5,.2))*2.6,0.,1.);
 // Brushed metal also scatters the lamps themselves, which the room picture does not hold.
 vec3 sum=c*l*dent*mix(1.,.12+.4*rough,metal)+mirror*spec*mix(.35,1.,room);
 #ifdef COAT
 if(vFeel.w>0.){float f=.04+.96*pow(1.-nv,5.);sum=mix(sum,seen(reflect(-eye,normalize(vUp)),.05)*mix(.35,1.,room),f*.6);}
 #endif
 sum*=bright;
 gl_FragColor=vec4(sum,1.);
 float g=1.-exp(-haze*haze*vFog*vFog);gl_FragColor.rgb=mix(gl_FragColor.rgb,hazeColor,g);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`;
// From a room a pane mirrors that room. From outside it mirrors the Commons, out of the pictures light.js holds.
const pane=`
precision highp float;
in vec3 vWorld;flat in vec3 vX,vZ;uniform vec2 mirrorOn;
`+mirrorCode+`
in vec3 vAt,vUp;flat in vec3 vEye;in vec2 vTile;in vec3 vLight;in vec2 vPlace;flat in vec4 vPaint;flat in vec4 vFeel;in float vFog;
uniform mediump sampler2DArray around;flat in vec3 mid,high;flat in vec4 low;uniform float bright;
layout(location=0) out highp vec4 pc_fragColor;
#define gl_FragColor pc_fragColor
void main(){
 vec3 n=normalize(vUp),eye=normalize(vEye-vAt);if(dot(n,eye)<0.)n=-n;
 vec3 r=reflect(-eye,n);vec3 a=(high-vAt)/r,b=(low.xyz-vAt)/r,c=max(a,b);float d=max(.05,min(min(c.x,c.y),c.z));
 vec3 q=normalize(vAt+r*d-mid),m=low.w>-.5?textureLod(around,vec3(atan(q.x,-q.z)/6.2831853+.5,.5-asin(clamp(q.y,-1.,1.))/3.1415927,low.w),1.).rgb*12.*bright:mirrorOn.y>.5&&max(abs(vWorld.x),abs(vWorld.z))<36.?mirrorCommons(vWorld,normalize(r.x*vX+vec3(0.,r.y,0.)+r.z*vZ),0.):vec3(.42,.52,.66);
 float f=.04+.96*pow(1.-clamp(dot(n,eye),0.,1.),5.);
 gl_FragColor=vec4(min(m,vec3(3.)),min(1.,f*1.6));
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
}`;
async function open(url){
 const r=await fetch(url);if(!r.ok)throw Error(url+' '+r.status);
 const b=await r.arrayBuffer();
 // A server may already have unpacked the file on the way.
 const h=new Uint8Array(b,0,2);if(h[0]!==31||h[1]!==139)return b;
 return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
}
const surfaces=new Map();
let loader;
function picture(url,color,repeat,level){
 const t=(loader||=new T.TextureLoader()).load(url,()=>picture.done?.());
 t.colorSpace=color?T.SRGBColorSpace:T.NoColorSpace;t.wrapS=t.wrapT=repeat?T.RepeatWrapping:T.ClampToEdgeWrapping;t.anisotropy=repeat?level:1;return t
}
export async function openRooms(name,{version='',anisotropy=4,changed}={}){
 picture.done=changed;
 const v=version&&'?v='+version,b=await open('./rooms/'+name+'.bin'+v),size=new DataView(b).getUint32(0,true);
 const head=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,size))),base=4+size,P=head.palette;
 const paint=P.map(p=>new T.Vector4(p[0],p[1],p[2],p[3])),feel=P.map(p=>new T.Vector4(p[4],p[5],p[6],p[7]));
 const light=picture('./rooms/'+name+'-light.jpg'+v,true,false);light.generateMipmaps=false;light.minFilter=T.LinearFilter;
 // What each room looks like in a shiny surface: one texture, a layer to a room.
 const names=Object.keys(head.probes),W=512,H=256,ends=k=>({value:names.map(z=>new T.Vector3(...head.probes[z][k]))}),mids=ends(0),lows=ends(1),highs=ends(2);
 const views=new T.DataArrayTexture(new Uint8Array(W*H*4*names.length),W,H,names.length);
 Object.assign(views,{colorSpace:T.SRGBColorSpace,magFilter:T.LinearFilter,minFilter:T.LinearMipmapLinearFilter,wrapS:T.RepeatWrapping,generateMipmaps:true});
 const pen=Object.assign(document.createElement('canvas'),{width:W,height:H}).getContext('2d',{willReadFrequently:true});
 Promise.all(names.map((z,i)=>new Promise(done=>{const im=new Image();im.onerror=done;im.onload=()=>{pen.drawImage(im,0,0,W,H);views.image.data.set(pen.getImageData(0,0,W,H).data,i*W*H*4);done()};im.src='./rooms/'+name+'-'+z+'.jpg'+v}))).then(()=>{views.needsUpdate=true;changed?.()});
 // A wall stands between two rooms and was built with one of them. Each of its sides mirrors the room it faces:
 // the smallest one that holds a point just in front of it.
 const bulk=i=>{const [,l,h]=head.probes[names[i]];return (h[0]-l[0])*(h[1]-l[1])*(h[2]-l[2])},small=names.map((z,i)=>i).sort((a,b)=>bulk(a)-bulk(b));
 const holds=(i,q)=>{const [,l,h]=head.probes[names[i]];return q.every((c,k)=>c>l[k]-.02&&c<h[k]+.02)};
 function faces(pos,turn,index,own){
  for(let i=3;i<pos.length;i+=4)pos[i]=own;
  for(let i=0;i<index.length;i+=3){
   const q=[0,1,2].map(k=>{let s=0;for(let j=0;j<3;j++)s+=pos[index[i+j]*4+k]/1500+turn[index[i+j]*4+k]*.08/381;return s});
   if(holds(own,q))continue;const other=small.find(k=>holds(k,q));
   if(other!==undefined)for(let j=0;j<3;j++)pos[index[i+j]*4+3]=other
  }
 }
 const pieces=head.groups.map(g=>{
  const [p,n,u,l,x]=g.at,geo=new T.BufferGeometry(),z=/^lift/.test(g.zone)||g.zone==='door'?'shop':g.zone==='sky'?'lecture':g.zone;
  const at=(array,items)=>new T.BufferAttribute(array,items,false);
  const pos=at(new Int16Array(b,base+p,g.points*4),4);geo.setAttribute('position',pos);geo.setAttribute('spot',pos);
  geo.setAttribute('turn',at(new Int8Array(b,base+n,g.points*4),4));geo.setAttribute('tile',at(new Int16Array(b,base+u,g.points*2),2));
  geo.setAttribute('light',g.kind==='arch'?at(new Uint16Array(b,base+l,g.points*2),2):at(new Uint8Array(b,base+l,g.points*4),4));
  geo.setIndex(new T.BufferAttribute(g.points<65536?new Uint16Array(b,base+x,g.index):new Uint32Array(b,base+x,g.index),1));
  faces(pos.array,geo.attributes.turn.array,geo.index.array,names.indexOf(z));
  const box=new T.Box3();for(let i=0;i<g.points;i++)box.expandByPoint(new T.Vector3(pos.array[i*4]/500,pos.array[i*4+1]/500,pos.array[i*4+2]/500));
  geo.boundingBox=box;geo.boundingSphere=box.getBoundingSphere(new T.Sphere());
  const defines={COLORS:P.length,ROOMS:names.length,REACH:head.range.toFixed(1)},uniforms={paint:{value:paint},feel:{value:feel},around:{value:views},mids,lows,highs,bright:openRooms.bright,haze:openRooms.haze,hazeColor:openRooms.hazeColor};
  if(g.kind==='arch'){defines.PICTURE=1;uniforms.lightMap={value:light}}else if(!g.tex)defines.COAT=1;
  if(g.tex){
   if(!surfaces.has(g.tex))surfaces.set(g.tex,[picture('./mats/in/'+g.tex+'.jpg'+v,true,true,anisotropy),picture('./mats/in/'+g.tex+'-hr.jpg'+v,false,true,anisotropy)]);
   defines.SURFACE=1;[uniforms.surface,uniforms.relief]=surfaces.get(g.tex).map(value=>({value}))}
  const glass=g.kind==='glass';if(glass){defines.PANE=1;uniforms.uMirror={value:mirrors.value};uniforms.mirrorOn={value:lit.value?.isVector2?lit.value:new T.Vector2()}}
  const m=new T.ShaderMaterial({glslVersion:T.GLSL3,defines,uniforms,vertexShader:vertex.replaceAll('+lift',''),fragmentShader:glass?pane:fragment,side:glass||g.zone==='sky'?T.DoubleSide:T.FrontSide,transparent:glass,depthWrite:!glass});
  m.name='Room '+g.zone+' '+(g.tex||g.kind);
  return {...g,geo,m}
 });
 return {name,pieces,
  // One more copy of the same rooms. Shapes, light and pictures are shared.
  put(parent){
   const lifts=[],zones={};
   for(const g of pieces){
    const o=new T.Mesh(g.geo,g.m);o.name=g.m.name;o.position.y=.012;o.userData.room=g.zone;
    const l=/^lift(\d)/.exec(g.zone);
    if(l)(lifts[+l[1]]||=[]).push(o);else (zones[g.zone]||=[]).push([o,g.kind]);
    if(!l)parent.add(o)
   }
   return {lifts,zones}
  }}
}
// The rooms are half as bright as they were baked, against the light outdoors: from the Commons they look like rooms
// behind glass, and from inside the day outside is bright. The eyes open wider in them to match (ROOMS in campus.js).
openRooms.bright={value:.56};openRooms.haze={value:.0019};openRooms.hazeColor={value:new T.Color(0xb8c6d4)};
