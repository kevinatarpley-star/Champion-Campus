// A stair and a glass elevator at the Commons corner of each classroom building.
// Two straight runs lie side by side, so every spot on the stair has one height and a
// visitor can walk it. Coordinates are in the hall's own space, like academy.js.
export function buildStairs(api,academy){
 const {T,scene,box,cyl,mat,mesh,label,block}=api;
 const pi=Math.PI,F=8.25,HALF=F/2,STEPS=24,GO=.29,RUN=STEPS*GO,pitch=Math.atan(HALF/RUN),LEN=Math.hypot(RUN,HALF);
 // Lane A climbs away from the Commons to the half landing. Lane B climbs back to the classroom floor.
 const A0=27.8,A1=29.4,B0=26.0,B1=27.6,Z0=-35.4,Z1=Z0-RUN,TOP=-33.0,DOOR=[-34.8,-33.15];
 const CAB=[26.3,-31.8];
 const navy=mat(0x0b1f3b,.36,.45),steel=mat(0x0d1116,.46,.5),chrome=mat(0xbdc6c9,.26,.78),red=mat(0x800000,.36,.3);
 const tread=api.stonework(0xb4b3ae),soffit=mat(0x1a2029,.6,.3),deck=api.stonework(0x9b9a95);
 const warm=new T.MeshBasicMaterial({color:0xffdcae});warm.name='LED warm stair';
 const glass=new T.MeshStandardMaterial({color:0x9cc3d6,opacity:.2,transparent:true,roughness:.08,metalness:.3,side:T.DoubleSide,depthWrite:false});
 glass.name='Glass stair';
 const towers=[null];
 for(let i=1;i<4;i++){
   const hall=academy[i],root=new T.Group();root.name='Stair '+'ABCD'[i];root.rotation.y=hall.angle;root.userData.dynamic=true;scene.add(root);
   const run=(x,z,rise,up)=>{
     // Treads and closed risers.
     for(let k=0;k<STEPS;k++){
       const y=rise+HALF*(k+1)/STEPS,tz=z+up*GO*(k+.5);
       box(root,x,y-.025,tz,1.56,.05,GO+.02,tread);box(root,x,y-HALF/STEPS/2-.02,tz-up*GO/2,1.56,HALF/STEPS,.02,soffit)
     }
     const mid=z+up*RUN/2,tilt=-up*pitch;
     for(const s of [-1,1]){
       const side=x+s*.8;
       const stringer=box(root,side,rise+HALF/2-.1,mid,.06,.34,LEN+.3,navy);stringer.rotation.x=tilt;
       const pane=box(root,side,rise+HALF/2+.52,mid,.014,.78,LEN,glass);pane.rotation.x=tilt;
       const rail=box(root,side,rise+HALF/2+.98,mid,.05,.05,LEN+.1,chrome);rail.rotation.x=tilt;
       for(let k=0;k<=STEPS;k+=4)box(root,side,rise+HALF*k/STEPS+.5,z+up*GO*k,.04,1.0,.04,steel)
     }
     for(const s of [-1,1])box(root,x+s*.72,rise+HALF/2-.3,mid,.05,.02,LEN,warm).rotation.x=tilt
   };
   run((A0+A1)/2,Z0,0,-1);run((B0+B1)/2,Z1,HALF,1);
   // Guard: a glass pane under a rail, on posts.
   const guard=(x0,z0,x1,z1,y)=>{
     const along=Math.abs(x1-x0)>Math.abs(z1-z0),l=Math.hypot(x1-x0,z1-z0),cx=(x0+x1)/2,cz=(z0+z1)/2;
     box(root,cx,y+.52,cz,along?l:.014,.78,along?.014:l,glass);box(root,cx,y+.98,cz,along?l:.05,.05,along?.05:l,chrome);
     for(const t of [0,1])box(root,x0+(x1-x0)*t,y+.5,z0+(z1-z0)*t,.04,1.0,.04,steel)
   };
   // Half landing.
   box(root,(B0+A1)/2,HALF-.1,Z1-.8,A1-B0,.2,1.6,deck);box(root,(B0+A1)/2,HALF-.22,Z1-.8,A1-B0-.3,.02,1.3,warm);
   guard(B0,Z1-1.6,A1,Z1-1.6,HALF);guard(B0,Z1-1.6,B0,Z1,HALF);guard(A1,Z1-1.6,A1,Z1,HALF);
   // Top landing, from the gallery door to the elevator.
   box(root,(23.6+B1)/2,F-.1,(Z0+TOP)/2,B1-23.6,.2,TOP-Z0,deck);box(root,(23.6+B1)/2,F-.22,(Z0+TOP)/2,B1-23.9,.02,TOP-Z0-.3,warm);
   guard(23.7,Z0,B0,Z0,F);guard(B1,Z0,B1,TOP,F);guard(23.7,TOP,25,TOP,F);
   // A steel portal marks the door cut into the gallery's end glass.
   for(const z of DOOR)box(root,23.6,F+1.2,z,.16,2.4,.1,steel);box(root,23.6,F+2.45,(DOOR[0]+DOOR[1])/2,.16,.12,DOOR[1]-DOOR[0]+.1,steel);
   box(root,23.62,F+2.62,(DOOR[0]+DOOR[1])/2,.04,.12,.9,warm);
   // Columns carry the landings and the roof.
   for(const [x,z,solid] of [[A1+.06,Z1-1.6,1],[B0-.06,Z1-1.6,1],[A1+.06,Z0+.1],[B1+.06,Z0+.1],[24.95,Z0+.1]]){cyl(root,x,6.05,z,.085,.085,12.1,steel,12);if(solid)block(root,x,z,.3,.3)}
   box(root,(24.9+A1)/2+.15,12.16,(Z1-1.6+TOP)/2,A1-24.6,.16,TOP-Z1+2.1,navy);box(root,(24.9+A1)/2+.15,12.25,(Z1-1.6+TOP)/2,A1-24.5,.05,TOP-Z1+2.2,red);box(root,(24.9+A1)/2+.15,12.285,(Z1-1.6+TOP)/2,A1-24.8,.02,TOP-Z1+1.9,mat(0xc4cacf,.5,.25));
   box(root,(B0+A1)/2,12.05,(Z0+Z1)/2,.7,.03,RUN,warm);
   // Louvres screen the outer side and give the tower its face.
   for(let z=Z1-1.5;z<Z0;z+=.34)box(root,A1+.16,6.3,z,.05,11.5,.2,navy);
   box(root,A1+.16,.3,(Z0+Z1-1.6)/2,.08,.5,RUN+1.7,navy);block(root,A1+.2,(Z0+Z1-1.6)/2,.2,RUN+1.7);
   // Elevator shaft: steel corners, glass sides, a door to the Commons below and to the landing above.
   const [cx,cz]=CAB,w=2.6,d=2.4,top=12.4;
   for(const sx of [-1,1])for(const sz of [-1,1])box(root,cx+sx*(w/2-.07),top/2,cz+sz*(d/2-.07),.14,top,.14,steel);
   for(const y of [2.55,5.4,F-.1,10.75,top-.07]){box(root,cx,y,cz+d/2-.07,w,.14,.14,steel);box(root,cx,y,cz-d/2+.07,w,.14,.14,steel);for(const sx of [-1,1])box(root,cx+sx*(w/2-.07),y,cz,.14,.14,d,steel)}
   for(const sx of [-1,1])box(root,cx+sx*(w/2-.03),top/2,cz,.016,top-.2,d-.28,glass);
   box(root,cx,(2.55+top)/2,cz+d/2-.03,w-.28,top-2.55,.016,glass);box(root,cx,(F-.2)/2,cz-d/2+.03,w-.28,F-.2,.016,glass);box(root,cx,(10.75+top)/2,cz-d/2+.03,w-.28,top-10.75,.016,glass);
   box(root,cx,top+.12,cz,w+.3,.24,d+.3,navy);box(root,cx,top+.02,cz,w+.4,.05,d+.4,red);box(root,cx,top+.55,cz,1.2,.62,1.2,steel);
   for(const [y,z] of [[1.25,cz+d/2+.02],[F+1.25,cz-d/2-.02]])box(root,cx+w/2-.07,y,z,.08,.14,.03,warm);
   label(root,'ELEVATOR',cx,2.78,cz+d/2+.01,1.5,.17);
   block(root,cx-w/2+.07,cz,.14,d);block(root,cx+w/2-.07,cz,.14,d);block(root,cx,cz-d/2+.07,w,.14);
   // The cab is the only moving part.
   const cab=new T.Group();cab.name='Elevator cab';cab.position.set(cx,0,cz);cab.userData.dynamic=true;root.add(cab);
   box(cab,0,.05,0,w-.34,.1,d-.34,soffit);box(cab,0,2.5,0,w-.34,.1,d-.34,soffit);box(cab,0,2.44,0,1.5,.02,1.3,warm);
   for(const sx of [-1,1]){box(cab,sx*(w/2-.2),1.28,0,.02,2.36,d-.4,glass);box(cab,sx*(w/2-.24),1.0,0,.04,.04,d-.6,chrome)}
   for(const sx of [-1,1])for(const sz of [-1,1])box(cab,sx*(w/2-.2),1.28,sz*(d/2-.2),.05,2.36,.05,chrome);
   towers.push({root,cab,hall})
 }
 // Height of the stair under a point, or null away from it.
 function local(x,z){
   for(let i=1;i<4;i++){const [a,b]=academy[i].local(x,z);if(a>22.9&&a<29.6&&b>Z1-1.8&&b<-29.2)return [i,a,b]}
   return null
 }
 function surface(x,z){
   const p=local(x,z);if(!p)return null;const [,a,b]=p;
   if(a>=A0&&a<=A1&&b>=Z1&&b<=Z0)return HALF*(Z0-b)/RUN;
   if(a>=B0&&a<=A1&&b>=Z1-1.6&&b<Z1)return HALF;
   if(a>=B0&&a<=B1&&b>=Z1&&b<=Z0)return HALF+HALF*(b-Z1)/RUN;
   if(a>=23.2&&a<=B1&&b>Z0&&b<=TOP)return a<23.9&&(b<DOOR[0]||b>DOOR[1])?null:F;
   return null
 }
 // On the classroom floor, the doorway and the landing beyond it may be stepped onto.
 function threshold(i,x,z){const [a,b]=academy[i].local(x,z);return a>23.2&&a<=B1&&b>=DOOR[0]&&b<=DOOR[1]}
 // Which side of the glass line a visitor at landing height is on: the hall number inside, 0 outside.
 function inside(x,z){const p=local(x,z);return p&&p[1]<23.6&&p[2]>=DOOR[0]&&p[2]<=DOOR[1]?p[0]:0}
 function outside(i,x,z){const [a]=academy[i].local(x,z);return a>=23.6}
 // Where a visitor can call the elevator: {i, up} at the ground door or on the top landing.
 function call(x,z,floor){
   const p=local(x,z);if(!p)return null;const [i,a,b]=p;
   if(floor<.4&&Math.abs(a-CAB[0])<1.15&&b>-32.75&&b<-29.2)return {i,up:true};
   if(Math.abs(floor-F)<.1&&a>=24.6&&a<=B1&&b>Z0&&b<=TOP)return {i,up:false};
   return null
 }
 // Points in walk coordinates for the ride: wait, cab and exit.
 function path(i,up){
   const w=academy[i].world;
   return {start:w(CAB[0],up?-30.2:TOP-.9),cab:w(...CAB),end:w(CAB[0],up?TOP-.9:-30.0),from:up?0:F,to:up?F:0,cab3:towers[i].cab,angle:academy[i].angle}
 }
 const foot=i=>academy[i].world((A0+A1)/2,Z0+2.2);
 return {surface,threshold,inside,outside,call,path,foot,towers,F,on:(x,z)=>local(x,z)}
}
