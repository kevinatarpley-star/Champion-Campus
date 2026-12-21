// Each hall shares two batches for eight moving overhead doors. The renderer
// updates only the panel matrices of doors that are travelling. Units in metres.
const rise=4.09, radius=.58, bend=radius*Math.PI/2, travel=rise+bend, panel=.648;
function rail(s){
 if(s<=rise)return [s,-33.59];
 const a=Math.min((s-rise)/radius,Math.PI/2);
 return [rise+radius*Math.sin(a),-33.59-radius*(1-Math.cos(a))-Math.max(0,s-travel)]
}

export function doorShop({T,texture,staticDoors=false}){
 // One repeating zinc panel with rolled seams, ribs and reveal shadows.
 const map=texture(1024,128,(c,w,h)=>{
   const gradient=c.createLinearGradient(0,0,0,h);
   for(const [t,color] of [[0,'#111921'],[.018,'#aab7bf'],[.057,'#506575'],[.09,'#3c5260'],[.92,'#233847'],[.95,'#16212c'],[.985,'#35454d'],[1,'#060d14']])gradient.addColorStop(t,color);
   c.fillStyle=gradient;c.fillRect(0,0,w,h);
   for(let y=25;y<119;y+=14){
     c.fillStyle='#0a141a60';c.fillRect(0,y,w,2);c.fillStyle='#bfced943';c.fillRect(0,y+2,w,1)
   }
   for(const x of [8,208,410,614,816,1016]){
     c.fillStyle='#13202c88';c.fillRect(x-4,0,11,h);c.fillStyle='#586875';c.fillRect(x-4,0,8,h);
     c.fillStyle='#9eaeb7';c.fillRect(x-4,0,1,h);
     for(const y of [7,119]){c.fillStyle='#202f36';c.fillRect(x-2,y,5,4);c.fillStyle='#ccd4d5';c.fillRect(x-2,y,4,2)}
   }
 });
 const steel=new T.MeshStandardMaterial({map,roughness:.44,metalness:.48});
 const glass=new T.MeshStandardMaterial({color:0x779caa,roughness:.14,opacity:.32,transparent:true,depthWrite:false,metalness:.26});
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
   const metal=batch(8*14,steel),windowPane=batch(8,glass);
   const co=Math.cos(angle),si=Math.sin(angle);
   return (bay,x)=>{
     let slide=travel;
     function pose(){
       let slot=14*bay;
       for(let k=0;k<7;k++){
         const [y,z]=rail(slide+k*panel),[top,back]=rail(slide+(k+1)*panel);
         const height=Math.hypot(top-y,back-z);
         rot.setFromAxisAngle(axis,Math.atan2(back-z,top-y));
         function part(dx,dy,w,h,d,window=false){
           delta.set(dx,dy,0).applyQuaternion(rot);
           delta.x+=x;delta.y+=(y+top)/2;delta.z+=(z+back)/2;
           matrix.compose(delta,rot,scale.set(w,h,d));
           if(window)windowPane(bay,matrix);else metal(slot++,matrix)
         }
         if(k!==2)part(0,0,5.09,height-.006,.092);
         else{
           const bar=height*.18;
           for(const side of [-1,1])part(0,side*(height-bar)/2,5.09,bar-.002,.092);
           for(let i=0;i<=5;i++)part(i-2.5,0,.09,height-2*bar,.092);
           part(0,0,5.0,height-2*bar,.018,true)
         }
       }
     }
     pose();
     return {
       open:true,
       get clearance(){return rail(slide)[0]},
       near(a,b,pad=2.5){return Math.abs(a*co-b*si-x)<2.64&&Math.abs(a*si+b*co+33.59)<pad},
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
