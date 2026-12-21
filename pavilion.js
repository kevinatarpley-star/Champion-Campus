// South deck of the Commons. The performance platform faces the pool and lounge.
export function buildPavilion(api){
 const {T,mat,scene,box,cyl,shadow,mesh,label,block,texture}=api,pi=Math.PI;
 const p=new T.Group();p.name='Pool terrace';p.userData.dynamic=true;scene.add(p);
 const navy=mat(0x0c1923,.42,.53),brass=mat(0xad8149,.29,.73),steel=mat(0xc7d2dc,.18,.82),dark=mat(0x151a20,.77);
 const ivory=mat(0xe0ddce,.72),white=new T.MeshBasicMaterial({color:0xfff7e9}),red=mat(0xab142a,.42);
 const edge=new T.MeshBasicMaterial({color:0xffd697}),blue=new T.MeshBasicMaterial({color:0x78e9f8}),wood=api.salonFinishes.walnut;
 function rail(a,b,r,m){
   const v=new T.Vector3(...b).sub(new T.Vector3(...a));
   const o=cyl(p,(a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2,r,r,v.length(),m,10);
   o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),v.normalize())
 }
 // A smoothly rippled surface. Vary the depth tint, tile joints, caustic lines
 // and hot spots below the edge strip. Offset normals catch the moving viewer.
 const poolMap=texture(1024,512,(c,w,h)=>{
   const data=c.createImageData(w,h);
   for(let j=0;j<h;j++)for(let i=0;i<w;i++){
     const k=(i+j*w)*4,x=i+1.58*Math.sin(j*.126+i*.055)+1.48*Math.sin(i*.069-j*.084),z=j+1.81*Math.sin(x*.075+j*.08);
     const u=x*.071,v=z*.095;
     const ripple=Math.cos(u+Math.sin(v*1.61))+.83*Math.cos(1.33*v+Math.sin(u))+.71*Math.cos(2.74*u-v);
     const bright=48*Math.exp(-Math.abs(ripple)*5.4)+24*Math.exp(-Math.abs(Math.sin(u*.83+v*.77)+.7*Math.cos(1.7*v))*7);
     const grout=(x%11<1||z%11<1)?-11:0;
     const side=Math.min(i,w-i,j,h-j);
     const shade=Math.min(1,side/14);
     const halo=69*Math.exp(-side/36)*(.7+.3*Math.cos(.093*x));
     data.data[k]=9+bright+halo;data.data[k+1]=(122+bright+halo+grout+12*ripple)*shade;data.data[k+2]=(147+bright+halo+grout+9*ripple)*shade;data.data[k+3]=255
   }
   c.putImageData(data,0,0)
 });
 const water=new T.MeshStandardMaterial({map:poolMap,roughness:.159,metalness:.24,emissive:0x04333c,emissiveIntensity:.34});water.name='Pool water';
 const surface=new T.PlaneGeometry(12.98,6.56,88,46),pts=surface.attributes.position;
 for(let i=0;i<pts.count;i++){const x=pts.getX(i),z=pts.getY(i);pts.setZ(i,.012*Math.sin(6*x+2.5*Math.sin(5*z))+.008*Math.sin(13*z+3*x))}
 surface.computeVertexNormals();
 mesh(p,surface,water,0,.218,21.52).rotation.x=-pi/2;
 block(p,0,21.52,13.65,7.21);
 box(p,0,.052,21.52,22,.094,8.46,dark);
 for(let j=0;j<90;j++)box(p,-10.89+.245*j,.105,21.52,.238,.025,8.46,wood);
 for(const d of [-1,1]){
   for(let j=-8;j<=8;j++)box(p,j*.803,.213,21.52+d*3.472,.796,.241,.4,ivory);
   for(let j=-4;j<=4;j++)box(p,d*6.683,.213,21.52+j*.728,.394,.241,.723,ivory);
   box(p,0,.262,21.52+d*3.267,13,.018,.016,blue);
   box(p,d*6.477,.262,21.52,.016,.018,6.55,blue);
   for(const dx of [-.312,.312]){
     const x=5.198*d+dx;
     let last=[x,.332,18.087];
     for(let j=0;j<=10;j++){
       const a=j*pi/10,next=[x,.679+.365*Math.sin(a),18.46-.365*Math.cos(a)];
       rail(last,next,.031,steel);last=next
     }
     rail(last,[x,.165,18.825],.031,steel);cyl(p,x,.352,18.087,.069,.079,.04,steel)
   }
   rail([5.198*d-.308,.438,18.823],[5.198*d+.308,.438,18.823],.032,steel);
   for(let j=-1;j<=1;j++){
     const x=d*9.28,z=21.54+j*2.426;block(p,x,z,2.24,.876);
     shadow(p,x,z,3.54,1.778,.68,.121);
     box(p,x,.314,z,2.104,.115,.836,navy);
     for(const sign of [-1,1])box(p,x+.835*sign,.246,z,.091,.227,.731,brass);
     box(p,x-d*.388,.45,z,1.32,.173,.862,ivory);
     box(p,x+d*.642,.676,z,.975,.164,.862,ivory).rotation.z=d*.56;
     box(p,x+d*.854,.885,z,.229,.148,.76,navy).rotation.z=d*.56;
     box(p,x-d*.617,.543,z,.358,.037,.855,red);
     if(j!==1){cyl(p,x,.285,z+1.193,.072,.202,.378,navy,12);cyl(p,x,.49,z+1.193,.32,.32,.048,ivory,24);block(p,x,z+1.193,.61,.61)}
   }
 }
 // Stage proscenium, flanking stairs, ribbed acoustic panels and suspended sound arrays.
 const z=28.54;
 box(p,0,.418,z,14.08,.832,4.993,navy);
 for(let j=0;j<56;j++)box(p,-6.875+j*.25,.857,z,.242,.047,4.975,wood);
 box(p,0,.753,26.024,14.047,.043,.055,edge);
 box(p,0,.24,26.024,14.047,.043,.055,brass);
 for(const d of [-1,1]){
   for(let j=0;j<4;j++){
     const x=d*(7.215+.346*j),y=.701-j*.174;
     box(p,x,y/2,z,.349,y,3.918,navy);
     box(p,x,y,z,.355,.028,3.946,wood);box(p,x+d*.18,y-.031,z,.019,.021,3.871,edge)
   }
   box(p,6.6*d,3.313,30.595,.611,6.621,.64,navy);
   for(let j=0;j<11;j++){
     const x=d*(4.579+j*.185);
     box(p,x,3.225,30.175,.115,4.923,.321,wood,d*.42);
     if(j%4===0)box(p,x,3.215,29.978,.021,4.842,.049,edge)
   }
   for(let j=0;j<5;j++){
     box(p,6.115*d,5.77-j*.339,26.694,.692,.318,.472,dark).rotation.x=.08*j;
     for(const dx of [-.158,.158])cyl(p,6.115*d+dx,5.77-j*.339,26.438,.116,.116,.018,navy,16).rotation.x=pi/2
   }
   box(p,4.739*d,1.036,26.7,.826,.339,.461,dark).rotation.x=.24;
   block(p,d*4.739,26.7,.9,.56);
   for(let j=0;j<3;j++)rail([d*(5.955+j*.34),6.341,30.455],[d*(5.955+j*.34),6.341,26.61],.034,steel);
 }
 box(p,0,3.38,30.559,13.027,6.06,.49,navy);block(p,0,30.367,14.079,1.243);
 box(p,0,6.52,28.58,15.21,.427,6.143,navy);
 for(let j=-3;j<=3;j++)box(p,0,6.287,z+.821*j,14.784,.041,.045,j%2?edge:brass);
 rail([-6.23,5.975,26.707],[6.23,5.975,26.707],.057,steel);
 for(let i=-4;i<=4;i++){
   const x=i*1.112;
   cyl(p,x,5.748,26.697,.154,.184,.421,navy,16).rotation.x=-.42;
   cyl(p,x,5.535,26.794,.131,.13,.027,i%2?white:edge,16).rotation.x=-.42
 }
 const screen=texture(1536,640,(c,w,h)=>{
   const g=c.createLinearGradient(0,0,w,h);g.addColorStop(0,'#07101b');g.addColorStop(.68,'#153149');g.addColorStop(1,'#070d19');c.fillStyle=g;c.fillRect(0,0,w,h);
   for(let i=0;i<3;i++){c.beginPath();let x=1025+i*126;c.moveTo(x,730);c.lineTo(x+322,-20);c.lineTo(x+428,-20);c.lineTo(x+106,730);c.fillStyle=['#8f1328','#bc1931','#e12736'][i];c.fill()}
   c.fillStyle='#fff';c.font='italic bold 156px Arial,sans-serif';c.fillText('CHAMPION',102,327,907);
   c.font='bold 52px Arial,sans-serif';c.fillText('U  N  I  V  E  R  S  I  T  Y',119,415,847);
   for(let j=0;j<640;j+=4){c.fillStyle='#00000027';c.fillRect(0,j,w,1)}
 });
 box(p,0,3.367,30.033,9.213,4.057,.139,mat(0x06080c,.37));
 mesh(p,new T.PlaneGeometry(9.052,3.812),new T.MeshBasicMaterial({map:screen}),0,3.367,29.941,pi);
 box(p,-2.93,1.385,28.196,.654,1.01,.523,navy);
 block(p,-2.93,28.196,.846,.695);
 box(p,-2.93,1.928,28.196,.875,.108,.58,wood).rotation.x=.105;
 label(p,'CU',-2.93,1.522,27.927,.366,.231,pi);
 rail([-3.16,1.958,28.251],[-3.089,2.313,28.36],.014,steel);
 rail([-3.089,2.313,28.36],[-3.032,2.374,28.551],.026,dark);
 for(const d of [-1,1]){box(p,d*6.612,3.055,30.104,.041,4.49,.05,white)}
 return {water,screen}
}

// Project the real LED wall into the pool along the viewer's reflected ray.
// Only the water draws this shader. No mirror camera or second scene pass.
export function lightWater({water,screen},time){
 const finish=water.onBeforeCompile;
 water.customProgramCacheKey=()=>'terrace-ripples-1';
 water.onBeforeCompile=function(shader,renderer){
   finish.call(this,shader,renderer);
   shader.uniforms.cuScreen={value:screen};
   shader.uniforms.cuTime=time;
   shader.fragmentShader='uniform sampler2D cuScreen;uniform float cuTime;\n'+
    shader.fragmentShader.replace('#include <normal_fragment_maps>',`
     #include <normal_fragment_maps>
     vec2 waveXY=vMapUv*vec2(12.98,6.56);
     float crest=sin(waveXY.y*15.7+cuTime*1.74+sin(waveXY.x*3.8));
     float swell=cos(11.2*waveXY.x-4.6*waveXY.y+cuTime*1.26);
     normal=normalize(normal+mat3(viewMatrix)*vec3(.038*swell,0.,.066*crest));
    `).replace('#include <opaque_fragment>',`
     vec3 incident=-normalize(vViewPosition);
     vec3 ray=inverseTransformDirection(reflect(incident,normal),viewMatrix);
     vec3 hit=cameraPosition-(vec4(vViewPosition,0.)*viewMatrix).xyz;
     vec2 wallHit=hit.xy+ray.xy*((29.941-hit.z)/max(.01,ray.z));
     vec2 uvWall=(wallHit-vec2(0.,3.367))/vec2(-9.052,3.812)+.5;
     vec3 screenPixel=texture2D(cuScreen,clamp(uvWall,0.,1.)).rgb;
     if(ray.z>.01 && all(lessThan(abs(uvWall-.5),vec2(.5)))){
       float gloss=pow(1.-clamp(dot(normal,-incident),0.,1.),4.);
       outgoingLight=mix(outgoingLight,screenPixel,.11+.51*gloss);
     }
     #include <opaque_fragment>`);
 };
}
