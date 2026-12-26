import {kit} from './plaza-kit.js?v=3982b14a';
// The bench along the back wall of a bay, built to the sizes Rousseau Metal publishes for its technician stations
// (R cabinet brochure and automotive catalog, read 2026-12-25): three cabinets 48 in wide and 27 in deep with a
// 30 in housing on a recessed 4 in base, drawer fronts of 3, 3, 4, 4, 6 and 6 in (the 26 in inside a 30 in housing)
// each with a full-width handle, a 1 3/4 in stainless top with a no. 4 brushed finish, 36 in to the top. Over it
// three flipper-door cabinets 48 x 14 x 21 in on the wall, a light under them, and 20 in of perforated panel
// between (holes an inch apart). Red fronts and charcoal housings are two of their standard colours.
// Not in the papers, so drawn as such cabinets look: the shape of the handle, the width of the frame round the
// drawers (1 in), how far the base is set back (2 in) and the gap between fronts (1/8 in). No name and no lock.
const IN=.0254,L=(...v)=>v.map(x=>x*IN);
export function rearBench(T,{red,charcoal,black,label,steel,panel,light}){
 const K=kit(T);
 // A flat front with its edges broken by a sixteenth of an inch, standing out from the frame.
 function front(w,h,deep=.022,e=.0018){
   const P=[],I=[],a=w/2,b=h/2,put=(...v)=>{P.push(...v);return P.length/3-1},quad=(p,q,r,s)=>{const i=[p,q,r,s].map(v=>put(...v));I.push(i[0],i[1],i[2],i[0],i[2],i[3])};
   const o=[[-a,-b],[a,-b],[a,b],[-a,b]],n=[[-a+e,-b+e],[a-e,-b+e],[a-e,b-e],[-a+e,b-e]];
   quad(...n.map(([x,y])=>[x,y,deep]));
   for(let i=0;i<4;i++){const j=(i+1)%4;quad([...o[i],deep-e],[...o[j],deep-e],[...n[j],deep],[...n[i],deep]);quad([...o[i],0],[...o[j],0],[...o[j],deep-e],[...o[i],deep-e])}
   const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setIndex(I);g.computeVertexNormals();return g
 }
 // The handle: a sloping strip for the label, a round nose, and a hollow behind it for the fingers.
 const nose=Array.from({length:6},(_,i)=>{const a=.75-i*.52;return [.0165+.0035*Math.cos(a),-.0165+.0035*Math.sin(a)]}),profile=[[0,0],[.0035,-.0008],...nose,[.0135,-.0145],[.0085,-.0105],[.0045,-.0125],[.0035,-.022],[.0022,-.0265],[0,-.0265]];
 function handle(w){
   const P=[],I=[],n=profile.length,put=(x,[z,y])=>{P.push(x,y,z);return P.length/3-1};
   for(let i=0;i<n-1;i++){const a=put(-w/2,profile[i]),b=put(w/2,profile[i]),c=put(w/2,profile[i+1]),d=put(-w/2,profile[i+1]);I.push(a,d,c,a,c,b)}
   for(const s of [-1,1]){const c=put(s*w/2,[.004,-.012]);for(let i=0;i<n-1;i++){const a=put(s*w/2,profile[i]),b=put(s*w/2,profile[i+1]);s<0?I.push(c,b,a):I.push(c,a,b)}}
   const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setIndex(I);return K.smooth(g,.75)
 }
 const strip=(w,h)=>{const g=new T.PlaneGeometry(w,h);return g};
 const W=48*IN,gap=.125*IN,wide=W-2*IN,grip=handle(wide-gap),tag=strip(wide-.03,.0145),fronts=new Map([3,4,6].map(h=>[h,front(wide-gap,h*IN-gap)]));
 const back=.012,deep=27*IN;
 for(let c=-1;c<=1;c++){
   const x=c*W,z=back+deep/2,base=4*IN;
   K.add(black,K.soft(W-.004,base,deep-2*IN,.002,1),[x,base/2,z-IN]);
   K.add(charcoal,K.soft(W-.0016,30*IN,deep,.0024,1),[x,base+15*IN,z]);
   let y=base+28*IN;
   for(const h of [3,3,4,4,6,6]){const at=back+deep;K.add(red,fronts.get(h),[x,y-h*IN/2,at]);K.add(black,grip,[x,y-gap/2-.0015,at+.022]);K.add(label,tag,[x,y-gap/2-.0098,at+.022+.0104],[-.79,0,0]);y-=h*IN}
   // Overhead: the housing, a lift-up door and its full-width handle along the bottom edge.
   const up=56*IN,tall=21*IN,far_=14*IN;
   K.add(charcoal,K.soft(W-.0016,tall,far_,.0024,1),[x,up+tall/2,back+far_/2]);
   K.add(red,front(W-.75*IN,tall-1.2*IN,.02,.0025),[x,up+tall/2+.1*IN,back+far_]);
   K.add(black,grip,[x,up+1.55*IN,back+far_+.02]);
 }
 const all=3*W;
 K.add(steel,K.soft(all+.012,1.75*IN,deep+1.1*IN,.004,2),[0,(34+.875)*IN,back+(deep+1.1*IN)/2]);
 // The panel between, in a folded frame.
 K.add(panel,(()=>{const g=new T.PlaneGeometry(all-.02,20*IN-.02);const u=g.attributes.uv;for(let i=0;i<u.count;i++)u.setXY(i,u.getX(i)*(all-.02)/IN,u.getY(i)*(20*IN-.02)/IN);return g})(),[0,45.75*IN,back+.03]);
 for(const y of [36,55.6])K.add(charcoal,K.soft(all,.7*IN,.036,.0015,1),[0,y*IN,back+.018]);
 for(const x of [-1.5,-.5,.5,1.5])K.add(charcoal,K.soft(.8*IN,20*IN,.036,.0015,1),[x*W*(Math.abs(x)>1?.9945:1),45.8*IN,back+.018]);
 K.add(charcoal,K.soft(all-.12,.02,.05,.002,1),[0,56*IN-.01,back+.24]);K.add(light,K.soft(all-.18,.004,.03,.001,1),[0,56*IN-.0215,back+.24]);
 const set=[];K.done(null,(p,g,m)=>{set.push([g,m]);return new T.Mesh(g,m)});return set
}
