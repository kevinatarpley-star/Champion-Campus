// Classroom floors stacked above the west, south and east training halls.
// Local +Z points toward the Commons, as in garages.js. Units are metres.
// Index 0 is the headquarters floor that already sits on Garage A.
export const subjects=['Shop Owner Training','DVI Training','Service Advisor Training','Tools'];
export function buildAcademy(api){
 const {T,scene,box,cyl,mesh,mat,label,texture,prop,shadow}=api;
 const F=8.25,H=4.2,pi=Math.PI,result=[null];
 const steel=mat(0x0d1116,.46,.5),charcoal=mat(0x161c23,.62,.2),band=api.clad(mat(0x0b1622,.42,.34)),red=mat(0x800000,.36,.3);
 const enamel=mat(0xc8141f,.27,.3),chrome=mat(0xbdc6c9,.26,.78),rubber=mat(0x14181b,.82),seat=mat(0x1b2026,.7),inox=mat(0xaeb7bd,.28,.8);
 const lamp=new T.MeshBasicMaterial({color:0xffd9a3});lamp.name='LED warm pendant';
 const glass=new T.MeshStandardMaterial({color:0x8fb4c6,opacity:.2,transparent:true,roughness:.1,metalness:.3,side:T.DoubleSide,depthWrite:false});
 glass.name='Glass academy';
 const plane=new T.PlaneGeometry();
 const pane=(p,x,y,z,w,h,a=0)=>{const o=mesh(p,plane,glass,x,y,z,a);o.scale.set(w,h,1);return o};
 let seed=7741;
 const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
 function noise(c,w,h,strength){
   const raw=c.getImageData(0,0,w,h),p=raw.data;
   for(let i=0;i<p.length;i+=4){const a=(rand()-.5)*strength;p[i]+=a;p[i+1]+=a;p[i+2]+=a}
   c.putImageData(raw,0,0)
 }
 // Polished concrete with soft trowel clouds and saw-cut joints.
 const slab=texture(512,512,(c,w,h)=>{
   c.fillStyle='#7c8084';c.fillRect(0,0,w,h);
   for(let i=0;i<70;i++){
     const x=rand()*w,y=rand()*h,r=30+rand()*120,g=c.createRadialGradient(x,y,0,x,y,r);
     g.addColorStop(0,rand()<.5?'rgba(255,255,255,.05)':'rgba(0,0,0,.06)');g.addColorStop(1,'rgba(0,0,0,0)');
     c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r)
   }
   noise(c,w,h,11);
   c.fillStyle='rgba(20,24,28,.55)';c.fillRect(0,0,w,2);c.fillRect(0,0,2,h)
 });
 slab.wrapS=slab.wrapT=T.RepeatWrapping;slab.repeat.set(12,5);
 const concrete=new T.MeshStandardMaterial({map:slab,color:0xa9aeb2,roughness:.3,metalness:.06});
 concrete.name='Classroom floor';api.slabs?.(concrete,{size:3.92,tint:[.345,.338,.322],shine:.42});
 // Painted block in the charcoal navy of the reference rooms.
 const courses=texture(1024,512,(c,w,h)=>{
   c.fillStyle='#070d1a';c.fillRect(0,0,w,h);
   for(let j=0;j<8;j++)for(let i=-1;i<8;i++){
     const x=128*i+64*(j%2),y=64*j,n=Math.round(rand()*6);
     c.fillStyle='rgb('+(16+n)+','+(33+n)+','+(64+n)+')';c.fillRect(x+1,y+1,126,62);
     c.fillStyle='rgba(180,196,210,.10)';c.fillRect(x+2,y+2,124,1);
     c.fillStyle='rgba(0,0,0,.4)';c.fillRect(x+1,y+61,126,2)
   }
   noise(c,w,h,9)
 });
 courses.wrapS=courses.wrapT=T.RepeatWrapping;
 const tiles=new Map();
 function masonry(u,v){
   const key=u.toFixed(2)+':'+v.toFixed(2);
   if(!tiles.has(key)){
     const map=courses.clone();map.repeat.set(u,v);map.needsUpdate=true;
     const m=new T.MeshStandardMaterial({map,roughness:.82,metalness:.03});m.name='Block wall academy';tiles.set(key,m)
   }
   return tiles.get(key)
 }
 const walnut=api.salonFinishes?.walnut||mat(0x4a3323,.5,.08);
 // A pendant close to dark masonry leaves a soft cone of warm light on it.
 const pool=new T.MeshBasicMaterial({color:0xffdcba,transparent:true,opacity:.13,depthWrite:false,blending:T.AdditiveBlending,map:texture(128,160,(c,w,h)=>{
   c.fillStyle='#000';c.fillRect(0,0,w,h);
   c.translate(w/2,h*.2);c.scale(1,1.9);
   const g=c.createRadialGradient(0,0,0,0,0,w*.5);
   for(const [r,a] of [[0,.95],[.2,.62],[.45,.28],[.75,.08],[1,0]])g.addColorStop(r,'rgba(255,255,255,'+a+')');
   c.fillStyle=g;c.fillRect(-w,-h,2*w,2*h)
 })});
 pool.name='Painted light pool';
 function wash(p,x,z){
   const o=mesh(p,plane,pool,x,2.0,z);o.scale.set(3.4,3.9,1);o.renderOrder=2;
   pendant(p,x,z+.62)
 }
 function screen(title,room){
   return new T.MeshBasicMaterial({map:texture(768,312,(c,w,h)=>{
     const g=c.createLinearGradient(0,0,w,h);g.addColorStop(0,'#060d16');g.addColorStop(1,'#12283c');c.fillStyle=g;c.fillRect(0,0,w,h);
     c.fillStyle='#800000';c.fillRect(44,52,8,208);
     c.fillStyle='#b9c4cc';c.font='600 21px Arial, sans-serif';c.fillText('C H A M P I O N    U N I V E R S I T Y',72,74);
     c.fillStyle='#fff';c.font='bold 58px Arial, sans-serif';c.fillText(title.toUpperCase(),70,160,650);
     c.fillStyle='#e7c49a';c.font='600 27px Arial, sans-serif';c.fillText('CLASSROOM '+room,72,224);
     c.fillStyle='#ffffff22';c.fillRect(72,246,624,2)
   })})
 }
 function pendant(p,x,z){
   box(p,x,H-.55,z,.02,1.1,.02,steel);
   cyl(p,x,3.0,z,.07,.34,.24,steel,24);
   cyl(p,x,2.875,z,.3,.3,.012,lamp,20)
 }
 function bench(p,x,z){
   box(p,x,.45,z,3.6,.86,.6,charcoal);
   box(p,x,.905,z,3.7,.05,.66,inox);
   for(const dx of [-1.2,0,1.2])for(let k=0;k<4;k++)box(p,x+dx,.2+k*.18,z+.306,1.0,.02,.03,chrome)
 }
 // Tool chests and a rack of tires stood here as simple shapes: gone under Kev's rule of 2026-12-25.
 for(let i=1;i<4;i++){
   const title=subjects[i],name=title.toUpperCase(),angle=i*pi/2,co=Math.cos(angle),si=Math.sin(angle);
   const root=new T.Group();root.name='Academy '+'ABCD'[i];root.rotation.y=angle;root.userData.dynamic=true;scene.add(root);
   const obstacles=[];
   const block=(x,z,w,d)=>obstacles.push([x-w/2-.23,z-d/2-.23,x+w/2+.23,z+d/2+.23]);
   // Floor plate, roof and a tall sign band that reads across the campus.
   box(root,0,F-.37,-43,49.6,.66,21.4,band);
   box(root,0,F-.03,-32.29,49.62,.05,.04,red);
   box(root,0,F+H+.45,-43,49.6,.9,21.4,band);
   box(root,0,F+H+1.4,-32.45,49.6,1.0,.3,band);box(root,0,F+H+1.4,-53.55,49.6,1.0,.3,band);
   for(const d of [-1,1])box(root,d*24.65,F+H+1.4,-43,.3,1.0,21.4,band);
   const wide=Math.min(40,name.length*.72);
   label(root,name,0,F+H+.95,-32.28,wide,1.15);
   box(root,0,F+H+.2,-32.28,wide+1.4,.07,.03,red);
   for(const d of [-1,1])label(root,name,d*24.82,F+H+.95,-43,Math.min(19.4,name.length*.6),.95,d*pi/2);
   for(const x of [-12,11])box(root,x,F+H+1.5,-46,3.2,1.2,1.6,steel);
   // The subject also lies flat on the roof so it reads in the aerial view, which looks north. The south building is
   // the one that would stand on its head there.
   label(root,name,0,F+H+.98,-39.4,Math.min(42,name.length*1.62),2.6).rotation.set(-pi/2,0,i===2?pi:0);
   const p=new T.Group();root.add(p);p.position.y=F;
   box(p,0,-.03,-42.8,47.8,.06,19.9,concrete);
   box(p,0,H-.03,-42.8,47.8,.08,19.9,mat(0x343a40,.82,.02));
   for(let k=-5;k<=5;k++)box(p,k*4.2,H-.12,-42.8,.14,.24,19.6,steel);
   // Black-framed glass on the Commons side and both ends. The rear wall is solid.
   for(let k=-12;k<=12;k++){
     box(p,2*k,H/2,-32.9,.09,H,.14,steel);
     if(k<12)pane(p,2*k+1,H/2,-32.9,1.91,H)
   }
   for(const y of [.06,1.05,3.1,H-.06])box(p,0,y,-32.9,48,.09,.12,steel);
   for(const d of [-1,1]){
     for(let j=0;j<=10;j++){
       box(p,d*23.6,H/2,-33-1.96*j,.14,H,.09,steel);
       // The first bay on the stair side is the doorway to the landing, with glass above it.
       if(j===0&&d>0)pane(p,23.6,(2.5+H)/2,-33.98,1.87,H-2.5,pi/2);
       else if(j<10)pane(p,d*23.6,H/2,-33.98-1.96*j,1.87,H,pi/2)
     }
     for(const y of [.06,1.05,3.1,H-.06]){
       if(d>0&&y<2.5)box(p,23.6,y,-43.78,.12,.09,17.64,steel);
       else box(p,d*23.6,y,-42.8,.12,.09,19.6,steel)
     }
   }
   box(p,0,H/2,-52.75,47.6,H,.3,masonry(47.6/3.2,H/1.6));
   // Shadows are drawn from the far side of a thing. With this core in the wall no thread of sun shows along its foot.
   box(p,0,H/2,-52.825,47.5,H,.12,charcoal);
   // Three glass-front classrooms with a gallery along the Commons side.
   for(const x of [-7.8,7.8]){
     box(p,x,H/2,-46.3,.3,H,12.6,masonry(12.6/3.2,H/1.6));block(x,-46.3,.3,12.6)
   }
   const rooms=[[-23.5,-7.95],[-7.65,7.65],[7.95,23.5]];
   rooms.forEach(([x0,x1],r)=>{
     const cx=(x0+x1)/2;
     for(const [a,b] of [[x0,cx-1.05],[cx+1.05,x1]]){
       pane(p,(a+b)/2,1.45,-40,b-a,2.9);block((a+b)/2,-40,b-a,.12);
       box(p,(a+b)/2,.05,-40,b-a,.1,.1,steel);
       const n=Math.max(1,Math.round((b-a)/1.9));
       for(let k=0;k<=n;k++)box(p,a+(b-a)*k/n,1.45,-40,.08,2.9,.1,steel)
     }
     pane(p,cx,2.9+(H-2.9)/2,-40,x1-x0,H-2.9);
     box(p,cx,2.9,-40,x1-x0,.1,.12,steel);
     label(p,'CLASSROOM '+(r+1),cx,3.13,-39.92,1.75,.17);
     box(p,cx,2.2,-52.56,6.7,2.9,.1,steel);
     const display=mesh(p,plane,screen(title,r+1),cx,2.2,-52.5);display.scale.set(6.4,2.6,1);
     for(const z of [-48.6,-45.8,-43])for(const d of [-1,1]){
       const x=cx+d*3.3;
       box(p,x,.74,z,4.6,.05,.8,walnut);
       for(const e of [-1,1])box(p,x+e*2.1,.36,z,.06,.72,.7,steel);
       box(p,x,.62,z-.3,4.2,.12,.03,steel);
       for(const e of [-1.65,-.55,.55,1.65])prop(p,'school-chair',x+e,0,z+.66+.05*Math.sin(x*7+e*5+z),.12*Math.sin(x*3+e*11+z*5),.94,'c'+i);
       pendant(p,x,z);block(x,z+.35,4.7,1.7);
       // The lamp hangs over the desk, so the floor is darkest under it, at the foot of its two sides and under the chairs.
       shadow(p,x,z+.05,5.7,2.1,1.25,.010,true);for(const e of [-1,1])shadow(p,x+e*2.1,z,.62,1.3,1.4,.012,true);
       for(const e of [-1.65,-.55,.55,1.65])shadow(p,x+e,z+.70,1.10,1.10,1.35,.014)
     }
     prop(p,'plant-tall',cx+5.9,0,-51.6,r*2,1.3,'c'+i);block(cx+5.9,-51.6,.6,.6);shadow(p,cx+5.9,-51.6,1.2,1.2,1.35,.012);
     bench(p,cx-5.2,-51.7);block(cx-5.2,-51.7,3.7,.66);shadow(p,cx-5.2,-51.55,4.6,1.5,1.4,.012,true);
     wash(p,cx+5.9,-52.59);wash(p,cx-5.2,-52.59);
     // Gallery seating faces the Commons.
     prop(p,'sofa',cx,0,-35.35,pi,1.1,'c'+i);prop(p,'side-table',cx+1.42,0,-35.3,.15,.62,'c'+i);prop(p,'plant-low',cx-1.5,0,-35.3,r,1,'c'+i);block(cx,-35.3,3.6,.9);
     shadow(p,cx,-35.4,3.7,1.9,1.5,.012);shadow(p,cx+1.42,-35.3,.95,.95,1.35,.013);shadow(p,cx-1.5,-35.3,.95,.95,1.35,.013);
     pendant(p,cx,-36.6)
   });
   prop(p,'cabinet',20.4,0,-39.45,pi,1,'c'+i);block(20.4,-39.45,2.5,.6);shadow(p,20.4,-39.45,3.1,1.2,1.4,.012,true);prop(p,'plant-low',21.1,.68,-39.45,1,.8,'c'+i);
   prop(p,'plant-tall',-20.9,0,-38.9,.7,1.35,'c'+i);block(-20.9,-38.9,.6,.6);shadow(p,-20.9,-38.9,1.2,1.2,1.35,.012);
   result[i]={
     floor:F,angle,title,obstacles,
     local:(x,z)=>[x*co-z*si,x*si+z*co],
     world:(x,z)=>[x*co+z*si,z*co-x*si],
     walkable(x,z){
       const a=x*co-z*si,b=x*si+z*co;
       if(Math.abs(a)>23.2||b< -52.3||b> -33.25)return false;
       return !obstacles.some(([l,n,r,t])=>a>l&&a<r&&b>n&&b<t)
     },
     // Room 0 is the gallery in front of the middle classroom.
     stop(room){const cx=room?(room-2)*15.72:0;return this.world(cx,room?-41.6:-37.4)},
     room(x,z){const a=x*co-z*si,b=x*si+z*co;return b> -40?0:a< -7.8?1:a<7.8?2:3}
   }
 }
 return result
}
