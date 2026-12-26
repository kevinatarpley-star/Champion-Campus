// Shapes with soft edges for the stations of the Commons. Everything made of one material is gathered into one
// mesh, so a finished thing of many parts costs one draw call for each material.
export function kit(T){
 const bins=new Map(),m4=new T.Matrix4(),q=new T.Quaternion(),e=new T.Euler();
 // Edges sharper than `angle` stay sharp, everything rounder is shaded smooth.
 function smooth(geo,angle=.62){
   const g=geo.index?geo.toNonIndexed():geo,p=g.attributes.position,n=p.count,face=[],near=new Map(),out=new Float32Array(n*3),a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3(),limit=Math.cos(angle);
   for(let i=0;i<n;i+=3){
     a.fromBufferAttribute(p,i);b.fromBufferAttribute(p,i+1);c.fromBufferAttribute(p,i+2);const f=b.sub(a).cross(c.sub(a)),size=f.length();face.push(size>1e-14?[f.x/size,f.y/size,f.z/size,size]:[0,0,0,0]);
     for(let k=0;k<3;k++){const key=Math.round(p.getX(i+k)*2e4)+','+Math.round(p.getY(i+k)*2e4)+','+Math.round(p.getZ(i+k)*2e4);if(!near.has(key))near.set(key,[]);near.get(key).push(i/3,i+k)}
   }
   for(const list of near.values())for(let i=0;i<list.length;i+=2){
     const f=face[list[i]];let x=0,y=0,z=0;for(let j=0;j<list.length;j+=2){const h=face[list[j]];if(f[0]*h[0]+f[1]*h[1]+f[2]*h[2]>=limit||h===f){x+=h[0]*h[3];y+=h[1]*h[3];z+=h[2]*h[3]}}
     const l=Math.hypot(x,y,z)||1,at=list[i+1]*3;out[at]=x/l;out[at+1]=y/l;out[at+2]=z/l
   }
   g.setAttribute('normal',new T.BufferAttribute(out,3));return g
 }
 // A box with rounded edges and corners.
 function soft(w,h,d,r=.02,n=Math.min(w,h,d)<.05?1:2){
   r=Math.min(r,w/2,h/2,d/2);const k=2*n+1,g=new T.BoxGeometry(1,1,1,k,k,k),p=g.attributes.position,s=g.attributes.normal,inner=[w/2-r,h/2-r,d/2-r];
   for(let i=0;i<p.count;i++){
     const v=[p.getX(i),p.getY(i),p.getZ(i)],face=[s.getX(i),s.getY(i),s.getZ(i)],c=[],o=[];
     for(let a=0;a<3;a++){const t=Math.round((v[a]+.5)*k),low=t<=n;c[a]=low?-inner[a]:inner[a];o[a]=face[a]?face[a]:low?-Math.tan((n-t)/n*Math.PI/4):Math.tan((t-n-1)/n*Math.PI/4)}
     const l=Math.hypot(...o);p.setXYZ(i,c[0]+o[0]/l*r,c[1]+o[1]/l*r,c[2]+o[2]/l*r);s.setXYZ(i,o[0]/l,o[1]/l,o[2]/l)
   }
   return g
 }
 // A flat outline (metres, x right and y up) given a thickness and rounded edges. It is centred on z.
 function plate(points,depth,round=.004,{holes=[],steps=3,curve=16}={}){
   const s=points instanceof T.Shape?points:new T.Shape(points.map(([x,y])=>new T.Vector2(x,y)));s.holes.push(...holes);round=Math.min(round,depth/2-1e-5);
   const g=new T.ExtrudeGeometry(s,{depth:depth-2*round,bevelEnabled:round>0,bevelThickness:round,bevelSize:round,bevelOffset:-round,bevelSegments:steps,curveSegments:curve});g.translate(0,0,-(depth-2*round)/2);return smooth(g)
 }
 // A rounded rectangle as an outline or as a hole.
 function panel(w,h,r,x=0,y=0,Kind=T.Shape){const s=new Kind(),a=x-w/2,b=y-h/2;r=Math.min(r,w/2,h/2);s.moveTo(a+r,b);s.lineTo(a+w-r,b);s.absarc(a+w-r,b+r,r,-Math.PI/2,0);s.lineTo(a+w,b+h-r);s.absarc(a+w-r,b+h-r,r,0,Math.PI/2);s.lineTo(a+r,b+h);s.absarc(a+r,b+h-r,r,Math.PI/2,Math.PI);s.lineTo(a,b+r);s.absarc(a+r,b+r,r,Math.PI,Math.PI*1.5);return s}
 // Turned round the y axis from an outline of [radius, height].
 const turned=(points,n=32)=>smooth(new T.LatheGeometry(points.map(([r,y])=>new T.Vector2(r,y)),n));
 const pipe=(points,r=.012,n=8,steps=points.length*5,closed=false)=>new T.TubeGeometry(points.length>2?new T.CatmullRomCurve3(points.map(p=>new T.Vector3(...p)),closed,'centripetal'):new T.LineCurve3(...points.map(p=>new T.Vector3(...p))),points.length>2?steps:1,r,n,closed);
 const rod=(r,h,n=20,r2=r)=>smooth(new T.CylinderGeometry(r2,r,h,n));
 function add(material,geo,at=[0,0,0],turn=[0,0,0],size=1){
   const g=geo.clone();g.applyMatrix4(m4.compose(new T.Vector3(...at),q.setFromEuler(e.set(...turn)),new T.Vector3(...(Array.isArray(size)?size:[size,size,size]))));
   if(!bins.has(material))bins.set(material,[]);bins.get(material).push(g)
 }
 // Sets everything down under `parent`, one mesh for each material.
 function done(parent,mesh){
   for(const [material,list] of bins){
     let v=0,t=0;for(const g of list){v+=g.attributes.position.count;t+=g.index?g.index.count:g.attributes.position.count}
     const P=new Float32Array(v*3),N=new Float32Array(v*3),U=new Float32Array(v*2),I=v>65535?new Uint32Array(t):new Uint16Array(t);let at=0,k=0;
     for(const g of list){
       const n=g.attributes.position.count;P.set(g.attributes.position.array.subarray(0,n*3),at*3);N.set(g.attributes.normal.array.subarray(0,n*3),at*3);if(g.attributes.uv)U.set(g.attributes.uv.array.subarray(0,n*2),at*2);
       if(g.index)for(let i=0;i<g.index.count;i++)I[k++]=g.index.getX(i)+at;else for(let i=0;i<n;i++)I[k++]=at+i;at+=n
     }
     const out=new T.BufferGeometry();out.setAttribute('position',new T.BufferAttribute(P,3));out.setAttribute('normal',new T.BufferAttribute(N,3));out.setAttribute('uv',new T.BufferAttribute(U,2));out.setIndex(new T.BufferAttribute(I,1));mesh(parent,out,material,0,0,0)
   }
   bins.clear()
 }
 return {soft,plate,panel,turned,pipe,rod,smooth,add,done}
}
