// South deck of the Commons. The performance platform faces the pool and lounge.
export function buildPavilion(api){
 const {T,mat,scene,box,cyl,shadow,mesh,label,block,texture,prop,stamp,plate}=api,pi=Math.PI;
 const p=new T.Group();p.name='Pool terrace';p.userData.dynamic=true;scene.add(p);
 const navy=api.clad(mat(0x0c1923,.42,.53)),brass=mat(0xcaa56a,.24,1),steel=mat(0xc7d2dc,.18,.82),dark=mat(0x151a20,.77);
 const ivory=mat(0xc4bfb3,.86),white=new T.MeshBasicMaterial({color:0xfff7e9}),red=mat(0xab142a,.42);
 const edge=new T.MeshBasicMaterial({color:0xe9c48e}),off=mat(0x1b1e22,.5,.3),lens=mat(0x2b2f33,.18,.6),waterline=mat(0x1d2c30,.6),{walnut:wood,deck}=api.salonFinishes;
 function rail(a,b,r,m){
   const v=new T.Vector3(...b).sub(new T.Vector3(...a));
   const o=cyl(p,(a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2,r,r,v.length(),m,10);
   o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),v.normalize())
 }
 // The basin is lined with glass mosaic, 25 mm to a tile, each a shade of its own. The water is clear:
 // lightWater() below follows every line of sight down through it to the floor or a wall.
 const mosaic=texture(512,512,(c,w,h)=>{
   c.fillStyle='#93a7ab';c.fillRect(0,0,w,h);let s=71;const r=()=>((s=(Math.imul(s,1664525)+1013904223)>>>0)/4294967296);
   for(let j=0;j<20;j++)for(let i=0;i<20;i++){
     const u=w/20,v=r(),d=r()<.16?.72:1,x=i*u+1.1,y=j*u+1.1,q=u-2.2;
     c.fillStyle='rgb('+[34+40*v,118+40*v,158+36*v].map(k=>Math.round(k*d)).join(',')+')';c.fillRect(x,y,q,q);
     c.fillStyle='rgba(255,255,255,.16)';c.fillRect(x,y,q,1.6);c.fillRect(x,y,1.6,q);c.fillStyle='rgba(0,30,50,.14)';c.fillRect(x,y+q-1.6,q,1.6)
   }
 });
 mosaic.wrapS=mosaic.wrapT=T.RepeatWrapping;
 const water=new T.MeshStandardMaterial({map:mosaic,color:0x8fc4cf,roughness:.08,metalness:0});water.name='Pool water';
 const surface=new T.PlaneGeometry(12.98,6.56,88,46),pts=surface.attributes.position;
 for(let i=0;i<pts.count;i++){const x=pts.getX(i),z=pts.getY(i);pts.setZ(i,.012*Math.sin(6*x+2.5*Math.sin(5*z))+.008*Math.sin(13*z+3*x))}
 surface.computeVertexNormals();
 mesh(p,surface,water,0,.218,21.52).rotation.x=-pi/2;
 block(p,0,21.52,13.65,7.21);
 box(p,0,.052,21.52,22,.094,8.46,dark);
 for(let j=0;j<90;j++)box(p,-10.89+.245*j,.105,21.52,.238,.025,8.46,deck);
 for(const d of [-1,1]){
   for(let j=-8;j<=8;j++)box(p,j*.803,.213,21.52+d*3.472,.796,.241,.4,ivory);
   for(let j=-4;j<=4;j++)box(p,d*6.683,.213,21.52+j*.728,.394,.241,.723,ivory);
   box(p,0,.2,21.52+d*3.272,13,.05,.012,waterline);
   box(p,d*6.482,.2,21.52,.012,.05,6.55,waterline);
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
   // A table with chairs in the sun and planted timber troughs along the outer edge of the deck.
   for(const [z,a] of [[19.7,.35],[23.3,-.6]]){prop(p,'terrace-set',d*8.75,.118,z,a+d*.4,1);block(p,d*8.75,z,1.2,1.6);shadow(p,d*8.75,z,2.1,2.4,.45,.121)}
   for(const z of [18.3,21.5,24.7]){prop(p,'planter',d*10.55,.118,z,pi/2,1);block(p,d*10.55,z,.6,1.4);for(const k of [-.36,0,.36])prop(p,'bush',d*10.55,.38,z+k,k*7+z,.29+.04*Math.abs(k))}
 }
 // Stage proscenium, flanking stairs, ribbed acoustic panels and suspended sound arrays.
 const z=28.54;
 box(p,0,.418,z,14.08,.832,4.993,navy);
 for(let j=0;j<56;j++)box(p,-6.875+j*.25,.857,z,.242,.047,4.975,deck);
 box(p,0,.753,26.024,14.047,.043,.055,edge);
 box(p,0,.24,26.024,14.047,.043,.055,off);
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
     if(j%4===0)box(p,x,3.215,29.978,.021,4.842,.049,off)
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
 for(let j=-3;j<=3;j++)box(p,0,6.287,z+.821*j,14.784,.041,.045,off);
 rail([-6.23,5.975,26.707],[6.23,5.975,26.707],.057,steel);
 for(let i=-4;i<=4;i++){
   const x=i*1.112;
   cyl(p,x,5.748,26.697,.154,.184,.421,navy,16).rotation.x=-.42;
   // By day two of the nine stage lamps are on.
   cyl(p,x,5.535,26.794,.131,.13,.027,Math.abs(i)===2?edge:lens,16).rotation.x=-.42
 }
 // The stage screen shows Kev's own logo and his own line, on the navy of his logo file.
 const screen=stamp(texture(1536,640,(c,w,h)=>{
   const g=c.createRadialGradient(400,h/2,40,400,h/2,1150);g.addColorStop(0,'#0d1d38');g.addColorStop(.55,'#071226');g.addColorStop(1,'#040912');c.fillStyle=g;c.fillRect(0,0,w,h);
   c.fillStyle='#f1f2f4';c.font='bold 118px Georgia,"Times New Roman",serif';c.fillText('Raise',760,300,680);c.fillText('the Standard',760,430,690);
   c.fillStyle='#a40e22';c.fillRect(764,478,300,7)
 }),400,320,566);
 box(p,0,3.367,30.033,9.213,4.057,.139,mat(0x06080c,.37));
 // An outdoor LED wall in daylight: bright enough to read, not brighter than the sunlit stone. Close up, its modules show.
 mesh(p,new T.PlaneGeometry(9.052,3.812),new T.MeshBasicMaterial({map:screen,color:0xb4b4b4}),0,3.367,29.941,pi);
 for(let i=1;i<8;i++)box(p,-4.526+i*1.1315,3.367,29.935,.006,3.812,.004,off);for(let j=1;j<4;j++)box(p,0,1.461+j*.953,29.935,9.052,.006,.004,off);
 box(p,-2.93,1.385,28.196,.654,1.01,.523,navy);
 block(p,-2.93,28.196,.846,.695);
 box(p,-2.93,1.928,28.196,.875,.108,.58,wood).rotation.x=.105;
 plate(p,-2.93,1.44,27.927,.6,pi);
 rail([-3.16,1.958,28.251],[-3.089,2.313,28.36],.014,steel);
 rail([-3.089,2.313,28.36],[-3.032,2.374,28.551],.026,dark);
 for(const d of [-1,1]){box(p,d*6.612,3.055,30.104,.041,4.49,.05,off)}
 return {water,screen}
}

// Water with depth, drawn on the one flat surface of the pool. Every line of sight is bent at the
// rippled surface and followed to the tiled floor or a wall 1.35 m down. The sun draws its net of
// light there, the water takes the red out with every metre, and the surface mirrors the sky and
// the stage screen, faintly from above and strongly at a flat angle. No second scene pass.
export function lightWater({water,screen},time,sun=[-40,46,-24]){
 const finish=water.onBeforeCompile,l=Math.hypot(...sun);
 water.customProgramCacheKey=()=>'pool-depth-2';
 water.onBeforeCompile=function(shader,renderer){
   finish.call(this,shader,renderer);
   shader.uniforms.cuScreen={value:screen};shader.uniforms.cuTime=time;shader.uniforms.cuSun={value:sun.map(v=>v/l)};
   shader.fragmentShader=`uniform sampler2D cuScreen;uniform float cuTime;uniform float cuSun[3];
   float net(vec2 p,float t){float a=0.;for(int i=0;i<4;i++){p=mat2(.8,-.6,.6,.8)*p*1.31+vec2(1.7,9.2);p+=.46*vec2(sin(p.y*1.7+t*.9),cos(p.x*1.5-t*.8));a+=1.-abs(sin(p.x)*cos(p.y*.93+.7));}return a*.25;}
   `+shader.fragmentShader.replace('#include <opaque_fragment>',`
     {vec3 at=cameraPosition-(vec4(vViewPosition,0.)*viewMatrix).xyz,look=normalize(at-cameraPosition),sunward=vec3(cuSun[0],cuSun[1],cuSun[2]);
     float far=length(at-cameraPosition),calm=1./(1.+far*.05);vec2 slope=vec2(0.),q=at.xz;
     for(int i=0;i<7;i++){float k=float(i),a=k*2.399+.6,f=2.1*pow(1.52,k);vec2 d=vec2(cos(a),sin(a));slope+=d*cos(dot(q,d)*f+cuTime*sqrt(f)*1.25+k*1.7+.8*sin(q.x*.7+q.y*.5+k))*.034*pow(.86,k);}
     vec3 up=normalize(vec3(-slope.x*calm,1.,-slope.y*calm)),down=refract(look,up,.7502);
     vec3 lo=vec3(-6.49,-1.13,18.24),hi=vec3(6.49,.218,24.8),reach=(mix(lo,hi,step(0.,down))-at)/down;
     float way=min(reach.x,min(reach.y,reach.z));vec3 hit=at+down*way;
     bool floorHit=way>=reach.y-1e-4;vec2 face=floorHit?hit.xz:(way>=reach.x-1e-4?hit.zy:hit.xy);
     vec3 tile=texture2D(map,face*2.).rgb;float depth=.218-hit.y;
     vec2 shine=hit.xz+sunward.xz/sunward.y*depth*.75;float web=pow(net(shine*1.55,cuTime*.8),8.)*1.5;
     float edge=min(min(hit.x-lo.x,hi.x-hit.x),min(hit.z-lo.z,hi.z-hit.z)),shade=floorHit?smoothstep(-.1,.55,edge)*.35+.65:.62+.3*(1.-depth/1.35);
     vec3 under=tile*(shade*(.6+web*(floorHit?1.:.5)))*exp(-vec3(.8,.17,.1)*(way+depth*.5));
     float facing=max(0.,-dot(look,up)),mirror=.02+.98*pow(1.-facing,5.);vec3 ray=reflect(look,up);ray.y=abs(ray.y);
     vec3 above=mix(vec3(.78,.88,.97),vec3(.20,.42,.80),pow(ray.y,.55));
     // Low in the mirror stand the halls round the Commons: navy block, glass and white doors, not open sky.
     float row=sin(atan(ray.x,ray.z)*48.)*.5+.5;above=mix(mix(vec3(.07,.09,.12),vec3(.22,.25,.28),step(.8,row)*step(ray.y,.07)),above,smoothstep(.13,.3,ray.y));
     vec2 wallHit=at.xy+ray.xy*((29.941-at.z)/max(.01,ray.z)),onWall=(wallHit-vec2(0.,3.367))/vec2(-9.052,3.812)+.5;
     if(ray.z>.01){if(all(lessThan(abs(onWall-.5),vec2(.5))))above=texture2D(cuScreen,clamp(onWall,0.,1.)).rgb;else if(abs(wallHit.x)<7.6&&wallHit.y<6.7)above=vec3(.055,.045,.04);}
     outgoingLight=mix(under,above,mirror)+vec3(1.,.95,.85)*pow(max(0.,dot(reflect(look,up),sunward)),1400.)*9.;}
     #include <opaque_fragment>`);
 };
}
