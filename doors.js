// Each hall shares two batches for four moving overhead doors. The renderer
// updates only the panel matrices of doors that are travelling. Units in metres.
const rise=4.72, radius=.62, bend=radius*Math.PI/2, travel=rise+bend, panel=.686;
function rail(s){
 if(s<=rise)return [s,-33.69];
 const a=Math.min((s-rise)/radius,Math.PI/2);
 return [rise+radius*Math.sin(a),-33.69-radius*(1-Math.cos(a))-Math.max(0,s-travel)]
}

export function doorShop({T,texture,staticDoors=false}){
 // One repeating white insulated panel: shallow grooves, a dark joint, steel hinges.
 const map=texture(1024,128,(c,w,h)=>{
   c.fillStyle='#dcdbd6';c.fillRect(0,0,w,h);
   for(let y=32;y<h-8;y+=32){c.fillStyle='#a9a8a3';c.fillRect(0,y,w,2);c.fillStyle='#f3f2ee';c.fillRect(0,y+2,w,1)}
   c.fillStyle='#8d8c88';c.fillRect(0,0,w,2);c.fillRect(0,h-2,w,2);
   for(const x of [28,340,684,996]){c.fillStyle='#9ba0a3';c.fillRect(x-10,0,20,13);c.fillRect(x-10,h-13,20,13);c.fillStyle='#61666a';c.fillRect(x-1,5,3,3);c.fillRect(x-1,h-8,3,3)}
 });
 const steel=new T.MeshStandardMaterial({map,color:0xe4e0da,roughness:.5,metalness:.05});
 // Inside, the halls are lit by their own baked light (rooms.js) and not the walk's; a little light of their own keeps the doors white there.
 steel.emissive=new T.Color(0xffffff);steel.emissiveMap=map;steel.emissiveIntensity=.3;
 steel.name='Overhead door';
 const glass=new T.MeshStandardMaterial({color:0x779caa,roughness:.14,opacity:.32,transparent:true,depthWrite:false,metalness:.26});
 glass.name='Overhead door glass';
 const cube=new T.BoxGeometry();
 const axis=new T.Vector3(1,0,0),rot=new T.Quaternion(),delta=new T.Vector3(),scale=new T.Vector3(),matrix=new T.Matrix4();
 return function hall(parent,angle){
   function batch(count,m){
     if(staticDoors)return (i,mat)=>{const mesh=new T.Mesh(cube,m);mat.decompose(mesh.position,mesh.quaternion,mesh.scale);parent.add(mesh)};
     const group=new T.InstancedMesh(cube,m,count);
     group.userData.liveInstances=true;
     group.receiveShadow=true;group.castShadow=m===steel;
     group.instanceMatrix.setUsage(T.DynamicDrawUsage);
     // Fixed sweep includes closed, opening and fully raised positions.
     group.boundingSphere=new T.Sphere(new T.Vector3(0,2.35,-36.15),24.5);
     parent.add(group);
     return (i,mat)=>{group.setMatrixAt(i,mat);group.instanceMatrix.needsUpdate=true}
   }
   const metal=batch(4*21,steel),windowPane=batch(8,glass);
   const co=Math.cos(angle),si=Math.sin(angle);
   return (bay,x,open=true)=>{
     let slide=open?travel:0;
     function pose(){
       let slot=21*bay;
       for(let k=0;k<7;k++){
         const [y,z]=rail(slide+k*panel),[top,back]=rail(slide+(k+1)*panel);
         const height=Math.hypot(top-y,back-z);
         rot.setFromAxisAngle(axis,Math.atan2(back-z,top-y));
         function part(dx,dy,w,h,d,window=false){
           delta.set(dx,dy,0).applyQuaternion(rot);
           delta.x+=x;delta.y+=(y+top)/2;delta.z+=(z+back)/2;
           matrix.compose(delta,rot,scale.set(w,h,d));
           if(window)windowPane(2*bay+k-2,matrix);else metal(slot++,matrix)
         }
         if(k!==2&&k!==3)part(0,0,4.96,height-.006,.092);
         else{
           const bar=height*.18;
           for(const side of [-1,1])part(0,side*(height-bar)/2,4.96,bar-.002,.092);
           for(let i=0;i<=5;i++)part((i-2.5)*.974,0,.09,height-2*bar,.092);
           part(0,0,4.9,height-2*bar,.018,true)
         }
       }
     }
     pose();
     return {
       open,
       get clearance(){return rail(slide)[0]},
       near(a,b,pad=2.5){return Math.abs(a*co-b*si-x)<2.64&&Math.abs(a*si+b*co+33.69)<pad},
       step(dt,visitor){
         // A visitor in the threshold reverses the close, including in reduced motion.
         if(!this.open&&visitor&&this.near(visitor.x,visitor.z,.42))this.open=true;
         const to=this.open?travel:0;
         if(slide===to)return false;
         slide+=Math.sign(to-slide)*Math.min(Math.abs(to-slide),dt*1.68);
         pose();return true
       }
     }
   }
 }
}
