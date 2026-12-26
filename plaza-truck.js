// The food truck: a walk-in van body on a truck chassis, as food trucks are really built.
// Published sizes, in inches: Morgan Olson Ford F59 FOUNDATION food truck, 14 ft body (maker's sheet, read
// 2026-12-25): wheelbase 158, overall length 285, skin to skin 96, overall height 120 to 124, inside height
// 85, rear overhang 84 with its 12 in grated bumper, wheel box 44 long, rear bumper 18 to 22 off the ground,
// twin 19 in rear doors, bulkhead 171 ahead of the rear. Wheels: Accuride 50180, 19.5 x 6.75, eight 25 mm
// holes on 275 mm, bore 221 mm, four hand holes, offset 5.5. Tires 225/70R19.5: 810 mm tall, 226 mm wide.
// The sheet gives no shape for the nose, the glass and the lamps. Those are drawn as such vans look.
// x runs to the front bumper, +z is the curb side, where a food truck serves.
import {kit} from './plaza-kit.js?v=3982b14a';
export function foodTruck(api,parent,{menu,x:X0=0,z:Z0=0}){
 const {T,mat,mesh,texture,label,plate:logo}=api,pi=Math.PI,k=kit(T),{soft,plate,panel,turned,pipe,rod,smooth,add}=k,inch=.0254;
 const g=new T.Group();g.name='Food truck';g.position.set(X0,0,Z0);parent.add(g);
 // The body, its rails, the wheels and the awning always stand. Everything finer hangs in `fine`, which
 // plaza.js shows to a visitor near by.
 const fine=new T.Group();fine.name='Food truck, fine parts';fine.userData.dynamic=true;g.add(fine);
 const paint=mat(0x0b1f3b,.32,.25),white=mat(0xe6e4dc,.42,.05),steel=mat(0xb4babd,.3,.85),black=mat(0x0c0e11,.55,.1),rubber=mat(0x15171a,.86,0),dark=mat(0x23272c,.62,.35),red=mat(0x8e1220,.4,.15);
 const wheelWhite=mat(0xd9d8d2,.45,.1),bright=mat(0xd4dade,.14,.95),pan=mat(0x9ca3a7,.34,.75);
 const glass=new T.MeshStandardMaterial({color:0x5f686d,roughness:.035,metalness:.78});glass.name='Van glass';
  // The glass of a sealed beam (200 by 142 mm, the size every such lamp has) is pressed in fields of flutes that spread the
 // light. What shows is the silvered bowl behind it, broken into streaks.
 const flutes=(()=>{
   const col=[-101,-66,-27,27,66,101],row=[-72,-27,24,72],wide=[9,6.2,4.1,6.2,9],hash=(i,j)=>((i*7+j*13)%5)/5;
   const t=texture(512,364,(c,w,h)=>{const im=c.createImageData(w,h);for(let q=0;q<h;q++)for(let p=0;p<w;p++){
     const x=(p+.5)/w*200-100,y=71-(q+.5)/h*142,i=col.findIndex((a,n)=>x>=a&&x<col[n+1]),j=row.findIndex((a,n)=>y>=a&&y<row[n+1]),lean=(hash(i,j)-.4)*.5;
     let nx=.42*Math.sin(6.2832*(x+lean*y)/wide[i]),ny=j===2?.24*Math.sin(6.2832*y/7.5):.06*Math.sin(6.2832*y/23);
     const dx=Math.min(x-col[i],col[i+1]-x),dy=Math.min(y-row[j],row[j+1]-y);if(dx<.9)nx=(x-col[i]<1?-1:1)*.55;if(dy<.9)ny=(y-row[j]<1?-1:1)*.55;
     const l=Math.hypot(nx,ny,1),k=(q*w+p)*4;im.data.set([(nx/l*.5+.5)*255,(ny/l*.5+.5)*255,(1/l*.5+.5)*255,255],k)}
     c.putImageData(im,0,0)});t.colorSpace=T.NoColorSpace;return t})();
 const lens=mat(0xe9eef0,.12,.5),amber=mat(0xc8720f,.25,.1),beam=new T.MeshStandardMaterial({color:0xdfe5e8,roughness:.07,metalness:.94,normalMap:flutes}),blinker=new T.MeshStandardMaterial({color:0xd06a08,roughness:.12,metalness:.28,normalMap:flutes});beam.name='Sealed beam';blinker.name='Turn signal';
 const pressed=(w,h,rise)=>{const s=new T.PlaneGeometry(w,h,14,10),p=s.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i)*2/w,y=p.getY(i)*2/h;p.setZ(i,rise*(1-x**4)*(1-y**4));if(Math.abs(x)>.99&&Math.abs(y)>.99){p.setX(i,p.getX(i)*.93);p.setY(i,p.getY(i)*.91)}}s.computeVertexNormals();return s};
 const tail=mat(0x9c0d14,.22,.1),glow=new T.MeshBasicMaterial({color:0xffe2b8});glow.name='LED warm kitchen';
 const L=285*inch,W=96*inch/2,H=122*inch,front=L/2,back=-L/2,bumper=12*inch,rear=back+bumper,rearAxle=back+84*inch,frontAxle=rearAxle+158*inch,R=.405,bulk=rear+171*inch,doorW=.79,doorX=bulk+.10+doorW/2;
 // ---- Body: one side view, rounded over its long edges. The serving window goes through the curb side.
 const winX=-.30,winW=2.44,winH=.96,winY=2.13,low=.60,nose=front-.16,arch=.545,rise=(a,y)=>Math.sqrt(arch*arch-(y-R)**2);
 const s=new T.Shape(),d=rise(0,low);s.moveTo(rear,low);
 s.lineTo(rearAxle-d,low);s.absarc(rearAxle,R,arch,Math.atan2(low-R,-d),Math.atan2(low-R,d),true);
 s.lineTo(frontAxle-d,low);s.absarc(frontAxle,R,arch,Math.atan2(low-R,-d),Math.atan2(low-R,d),true);
 s.lineTo(nose-.03,low);s.lineTo(nose,low+.05);s.lineTo(nose,1.20);s.quadraticCurveTo(nose-.005,1.30,nose-.09,1.36);s.lineTo(nose-.40,1.585);s.lineTo(nose-.46,1.61);
 const glassFoot=[nose-.475,1.63],glassTop=[nose-.80,2.80];s.lineTo(...glassFoot);s.lineTo(...glassTop);s.quadraticCurveTo(nose-.85,H-.045,nose-1.06,H-.012);s.lineTo(rear+.05,H-.012);s.quadraticCurveTo(rear,H-.012,rear,H-.07);s.lineTo(rear,low);
 const hole=panel(winW,winH,.05,winX,winY,T.Path);
 const hull=plate(s,2*W,.05,{holes:[hole],steps:4,curve:14}),p=hull.attributes.position;
 // Seen from above the nose draws in a little.
 for(let i=0;i<p.count;i++){const t=Math.max(0,Math.min(1,(p.getX(i)-(nose-.95))/.95));p.setZ(i,p.getZ(i)*(1-.085*t*t*(3-2*t)))}
 add(paint,smooth(hull,.5));
 const inset=x=>{const t=Math.max(0,Math.min(1,(x-(nose-.95))/.95));return W*(1-.085*t*t*(3-2*t))};
 // Roof skin with its ribs, drip rail and the lower rub rails.
 add(white,soft(nose-1.06-rear,.03,2*W-.17,.012),[(nose-1.06+rear)/2,H-.004,0]);for(let x=rear+.3;x<nose-1.15;x+=.61)add(white,soft(.05,.018,2*W-.2,.008),[x,H+.016,0]);
 for(const q of [-1,1]){
   add(steel,soft(nose-1.02-rear,.026,.022,.009),[(nose-1.02+rear)/2,H-.10,q*(W+.004)]);
   const from=rear+.02,to=nose-1.08;for(const y of [1.02,1.235])add(steel,soft(to-from,.045,.022,.01),[(from+to)/2,y,q*(W+.006)]);
   add(red,soft(to-from,.165,.008,.003),[(from+to)/2,1.128,q*(W+.002)]);
   // Panel joints and rows of rivets every two feet, as on a riveted aluminium body.
   for(let x=rear+.61;x<bulk;x+=.61){if(q>0&&Math.abs(x-winX)<winW/2+.12){add(black,soft(.004,.42,.002,.001,1),[x,1.44,q*(W+.0012)]);continue}add(black,soft(.004,1.64,.002,.001,1),[x,2.09,q*(W+.0012)]);for(let y=1.33;y<2.9;y+=.127)add(paint,rod(.0075,.005,8),[x+.022,y,q*(W+.0025)],[pi/2,0,0])}
   // Rubber lips over the wheels, mud flaps behind them.
   for(const a of [rearAxle,frontAxle]){const lip=[];for(let i=0;i<=16;i++){const t=.36+(pi-.72)*i/16;lip.push([a+Math.cos(t)*(arch+.056),R+Math.sin(t)*(arch+.056),q*(inset(a)-.004)])}add(rubber,pipe(lip,.021,8,28));add(rubber,soft(.012,.46,.5,.005),[a-.60,.40,q*(W-.33)])}
 }
 k.done(g,mesh);
 // ---- Cab: the sliding door with its sash window, the side glass, steps and handles, on both sides.
 for(const q of [-1,1]){
   const z=q*(inset(doorX)+.001);
   for(const [w,h,x,y] of [[doorW,.007,doorX,.70],[doorW,.007,doorX,2.78],[.007,2.08,doorX-doorW/2,1.74],[.007,2.08,doorX+doorW/2,1.74]])add(black,soft(w,h,.004,.001,1),[x,y,z]);
   add(black,plate(panel(.66,.92,.06),.02,.006,{holes:[panel(.58,.84,.04,0,0,T.Path)]}),[doorX,2.21,z+q*.004]);add(glass,plate(panel(.6,.86,.045),.008,.002),[doorX,2.21,z+q*.004]);add(black,soft(.02,.84,.016,.004),[doorX,2.21,z+q*.008]);
   add(steel,pipe([[doorX-.31,1.36,z],[doorX-.31,1.38,z+q*.045],[doorX-.31,1.52,z+q*.045],[doorX-.31,1.54,z]],.010));add(black,soft(.13,.05,.02,.008),[doorX+.29,1.32,z+q*.01]);
   const quarter=[[nose-1.40,1.66],[nose-.53,1.66],[nose-.83,2.70],[nose-1.40,2.70]],zq=q*(inset(nose-.9)+.010);add(black,plate(quarter,.02,.006),[0,0,zq]);
   const shrink=(a,t=.045)=>{const c=a.reduce((m,v)=>[m[0]+v[0]/a.length,m[1]+v[1]/a.length],[0,0]);return a.map(([x,y])=>[x+(c[0]-x)*t*2.6,y+(c[1]-y)*t])};add(glass,plate(shrink(quarter),.012,.003),[0,0,zq+q*.006]);
   add(steel,soft(.62,.035,.26,.01),[doorX,.42,q*(W-.12)]);for(const x of [-.27,.27])add(black,soft(.03,.2,.03,.006),[doorX+x,.51,q*(W-.2)]);for(let i=0;i<9;i++)add(dark,soft(.045,.006,.2,.002,1),[doorX-.26+i*.065,.44,q*(W-.12)]);
   // Dual head mirrors, 7 by 16 in with a round one under it, on a steel arm.
   const mx=nose-.60,mz=q*(W+.25);add(black,pipe([[nose-.72,2.62,q*(inset(nose-.72)-.01)],[mx,2.60,q*(W+.12)],[mx,2.56,mz-q*.05],[mx,1.78,mz-q*.05],[mx,1.74,q*(W+.12)],[nose-.66,1.72,q*(inset(nose-.66)-.01)]],.011,8,40));
   add(black,soft(.07,.43,.20,.03,3),[mx,2.28,mz]);add(bright,plate(panel(.178,.406,.02),.006,.002),[mx-.037,2.28,mz],[0,-pi/2,0]);add(black,turned([[0,.03],[.07,.025],[.102,.005],[.102,-.012],[.09,-.02],[0,-.02]],28),[mx,1.93,mz],[0,0,-pi/2]);add(bright,turned([[0,.014],[.05,.011],[.092,0]],28),[mx-.021,1.93,mz],[0,0,pi/2])
 }
 // ---- Nose: windshield in two halves, wipers, lift-up hood, grille, lamps and bumper.
 const lean=Math.atan2(glassFoot[0]-glassTop[0],glassTop[1]-glassFoot[1]),slant=Math.hypot(glassFoot[0]-glassTop[0],glassTop[1]-glassFoot[1]),gx=(glassFoot[0]+glassTop[0])/2,gy=(glassFoot[1]+glassTop[1])/2;
 const onGlass=(z,up=0,out=0)=>[gx-Math.sin(lean)*up+Math.cos(lean)*out,gy+Math.cos(lean)*up+Math.sin(lean)*out,z];
 const face=(geo)=>{const c=geo.clone();c.rotateY(pi/2);c.rotateZ(lean);return c};
 // The two panes and their gaskets are laid flat and then leaned back together.
 for(const q of [-1,1]){add(black,face(plate(panel(1.10,slant-.03,.09),.022,.008)),onGlass(q*.555,0,.006));add(glass,face(plate(panel(1.02,slant-.11,.07),.012,.003)),onGlass(q*.555,0,.016))}
 for(const q of [-1,1]){const z=q*.50;add(black,rod(.018,.05,12),onGlass(z,-slant/2-.02,.02),[0,0,pi/2+lean]);add(black,pipe([onGlass(z,-slant/2-.02,.045),onGlass(z-q*.10,-slant/2+.30,.05),onGlass(z-q*.19,-slant/2+.56,.034)],.007,6,14));add(rubber,pipe([onGlass(z+q*.02,-slant/2+.26,.03),onGlass(z-q*.33,-slant/2+.77,.03)],.009,6))}
 // Shut lines of the hood and its latches.
 add(black,soft(.005,.004,1.72,.001,1),[nose-.415,1.593,0]);for(const q of [-1,1]){add(black,soft(.36,.004,.006,.001,1),[nose-.24,1.474,q*.87],[0,0,-.628]);add(black,soft(.05,.012,.03,.004),[nose-.05,1.345,q*.6],[0,0,-.7])}
 add(black,plate(panel(1.00,.36,.05),.05,.012),[nose-.004,1.045,0],[0,pi/2,0]);for(let i=0;i<7;i++)add(dark,soft(.034,.022,.94,.009),[nose+.018,.905+i*.047,0]);
 for(const q of [-1,1]){
   // Halogen lamps of the 200 x 142 mm sealed beam size in a dark bezel, the turn lamp beside each.
   add(dark,plate(panel(.42,.25,.05),.045,.014),[nose-.012,1.06,q*.755],[0,pi/2,0]);add(bright,plate(panel(.222,.164,.03),.02,.007),[nose+.012,1.06,q*.70],[0,pi/2,0]);add(beam,pressed(.200,.142,.011),[nose+.033,1.06,q*.70],[0,pi/2,0]);add(amber,plate(panel(.09,.142,.02),.016,.008),[nose+.010,1.06,q*.875],[0,pi/2,0]);add(blinker,pressed(.080,.132,.007),[nose+.027,1.06,q*.875],[0,pi/2,0])
 }
 add(black,soft(.16,.27,2.30,.065,4),[front-.08,.665,0]);add(dark,soft(.02,.05,2.1,.008),[front+.001,.665,0]);
 // Clearance and marker lamps: five amber in front, red behind, one low at each corner.
 for(const z of [-.98,-.17,0,.17,.98])add(amber,soft(.035,.028,.10,.012),[nose-.93,H-.024,z],[0,0,-.25]);for(const z of [-1.08,-.17,0,.17,1.08])add(tail,soft(.02,.028,.10,.009),[rear-.008,H-.075,z]);
 for(const q of [-1,1]){add(amber,soft(.09,.028,.02,.009),[nose-1.12,.93,q*(W+.004)]);add(tail,soft(.09,.028,.02,.009),[rear+.12,.93,q*(W+.004)])}
 // ---- Rear: twin 19 in swing doors, lamps, grated step bumper.
 for(const q of [-1,1]){
   const z=q*19*inch/2;for(const [h,w,y,zz] of [[1.98,.007,1.96,q*.003],[1.98,.007,1.96,q*19*inch],[.007,19*inch,.97,z],[.007,19*inch,2.95,z]])add(black,soft(.004,h,w,.001,1),[rear-.001,y,zz]);
   add(black,plate(panel(.35,.50,.05),.018,.006),[rear-.006,2.36,z],[0,pi/2,0]);add(glass,plate(panel(.29,.44,.035),.01,.003),[rear-.013,2.36,z],[0,pi/2,0]);add(steel,pipe([[rear,1.42,q*.075],[rear-.04,1.44,q*.075],[rear-.04,1.70,q*.075],[rear,1.72,q*.075]],.009));for(const y of [1.12,1.95,2.80])add(steel,soft(.02,.09,.05,.006),[rear-.008,y,q*(19*inch+.02)]);
   for(const [y,m] of [[1.36,tail],[1.22,tail],[1.08,lens]]){add(black,rod(.062,.014,26),[rear-.005,y,q*.93],[0,0,pi/2]);add(m,turned([[0,.018],[.03,.016],[.051,.004],[.051,-.004]],26),[rear-.010,y,q*.93],[0,0,pi/2])}
   add(black,soft(.24,.16,.05,.012),[rear-.12,.49,q*.62])
 }
 add(dark,soft(bumper-.02,.055,2.14,.012),[back+bumper/2,20*inch,0]);for(let i=0;i<17;i++)add(steel,soft(bumper-.06,.006,.014,.002,1),[back+bumper/2,20*inch+.029,-.96+i*.12]);
 // ---- Under the skirt: frame rails, tank and axles, so the van stands on something.
 for(const q of [-1,1])add(black,soft(5.9,.18,.07,.01),[-.1,.62,q*.42]);add(black,soft(2.0,.08,1.9,.02),[-.5,.66,0]);for(const a of [rearAxle,frontAxle])add(black,rod(.06,1.8,14),[a,R,0],[pi/2,0,0]);add(black,turned([[0,.19],[.12,.17],[.19,.06],[.19,-.06],[.12,-.17],[0,-.19]],22),[rearAxle,R,0],[pi/2,0,0]);add(dark,rod(.24,.95,24),[.35,.60,-.80],[0,0,pi/2]);
 // ---- Wheels. Six alike, so each kind is drawn in one call: single in front, two on each side behind.
 const rows=[[.248,-.076],[.262,-.092],[.300,-.108],[.338,-.113],[.372,-.108],[.392,-.099],[.4012,-.090],[.4035,-.060],[.3925,-.0585],[.3925,-.0515],[.4042,-.050],[.4050,-.0225],[.3935,-.021],[.3935,-.014],[.4052,-.0125]];
 const tire=turned([...rows,...rows.slice().reverse().map(([r,z])=>[r,-z])],44);tire.rotateX(pi/2);
 // The rim, then the disc 5.5 in out from its middle with four hand holes, the bore and eight nuts.
 const o=5.5*inch-.0095,rim=turned([[.2625,.0965],[.2625,.0875],[.250,.0845],[.2476,.070],[.236,.052],[.224,.030],[.222,-.030],[.240,-.060],[.2476,-.078],[.2625,-.0875],[.2625,-.0965]],48);rim.rotateX(pi/2);
 const web=new T.Shape();web.absarc(0,0,.196,0,2*pi);const bore=new T.Path();bore.absarc(0,0,.1105,0,2*pi);web.holes.push(bore);for(let i=0;i<4;i++){const h=new T.Path(),a=pi/4+i*pi/2;h.absellipse(Math.cos(a)*.176,Math.sin(a)*.176,.012,.026,0,2*pi,false,a);web.holes.push(h)}
 const disc=smooth(new T.ExtrudeGeometry(web,{depth:.0095,bevelEnabled:false,curveSegments:40}));disc.translate(0,0,o);
 const cone=turned([[.231,.040],[.229,.075],[.214,o-.012],[.195,o+.0095],[.195,o],[.210,o-.020],[.222,.070],[.224,.040]],48);cone.rotateX(pi/2);
 const spots=[];for(const q of [-1,1]){spots.push([frontAxle,q*(W-.23),q,1]);const hub=W-.03-.113-o-.0095;spots.push([rearAxle,q*(hub+o),q,-1],[rearAxle,q*(hub-o),q,1])}
 const nut=smooth(new T.CylinderGeometry(.01905,.01905,.026,6),.3);nut.rotateX(pi/2);const stud=new T.CylinderGeometry(.0105,.0105,.022,12);stud.rotateX(pi/2);
 const cap=turned([[.1085,0],[.1085,.030],[.090,.042],[.088,.075],[.070,.088],[0,.090]],32);cap.rotateX(pi/2);
 for(const [x,z,q,side] of spots){
   const w=new T.Group();w.position.set(x,R,z);w.rotation.y=(q*side>0)?0:pi;g.add(w);mesh(w,tire,rubber,0,0,0);mesh(w,rim,wheelWhite,0,0,0);mesh(w,cone,wheelWhite,0,0,0);mesh(w,disc,wheelWhite,0,0,0);
   if(!(x===rearAxle&&side>0)){const h=new T.Group();h.position.set(x,R,z+q*(side>0?o+.0095:-o));if(q<0)h.rotation.y=pi;g.add(h);mesh(h,cap,side>0?steel:dark,0,0,0);for(let i=0;i<8;i++){const a=(i+.5)*pi/4;mesh(h,nut,steel,Math.cos(a)*.1375,Math.sin(a)*.1375,.013);mesh(h,stud,steel,Math.cos(a)*.1375,Math.sin(a)*.1375,.036)}}
 }
 // ---- The kitchen behind the window. Its far wall stands at arm's length past the middle of the van.
 const x0=winX-winW/2,x1=winX+winW/2,y0=winY-winH/2,y1=winY+winH/2,zi=W-.06,zb=-.42;
 add(pan,soft(winW+.1,winH+.1,.02,.004),[winX,winY,zb]);add(paint,soft(winW+.16,winH+.16,.012,.004),[winX,winY,-W-.004]);add(steel,soft(winW-.02,.02,zi-zb,.004),[winX,y1-.012,(zi+zb)/2]);add(pan,soft(winW-.02,.02,zi-zb,.004),[winX,y0+.004,(zi+zb)/2]);for(const x of [x0+.012,x1-.012])add(pan,soft(.02,winH-.02,zi-zb,.004),[x,winY,(zi+zb)/2]);
 for(let i=1;i<4;i++)add(steel,soft(.012,winH,.012,.003),[x0+i*winW/4,winY,zb+.014]);
 add(steel,plate([[0,0],[.62,0],[.62,.10],[.22,.34],[0,.34]],1.15,.008),[winX+.55,y1-.36,zb+.02],[0,-pi/2,0]);add(glow,soft(.9,.012,.05,.004),[winX+.55,y1-.365,zb+.34]);add(glow,soft(winW-.5,.02,.05,.006),[winX,y1-.032,.72]);
 // Flat top, fryer, burners, shelf, cups, bottles, trays, paper roll and the order tablet.
 add(steel,soft(.92,.20,.62,.012),[winX+.62,y0+.11,zb+.34]);add(black,soft(.86,.016,.5,.006),[winX+.62,y0+.216,zb+.33]);for(let i=0;i<4;i++)add(black,rod(.02,.026,16),[winX+.30+i*.21,y0+.10,zb+.663],[pi/2,0,0]);
 add(steel,soft(.36,.26,.5,.012),[winX-.12,y0+.14,zb+.30]);for(const s2 of [-.085,.085]){add(dark,soft(.14,.02,.34,.006),[winX-.12+s2,y0+.272,zb+.28]);add(steel,pipe([[winX-.12+s2,y0+.30,zb+.44],[winX-.12+s2,y0+.34,zb+.62]],.007))}
 add(steel,soft(1.2,.018,.24,.005),[winX-.62,y0+.58,zb+.14]);
 const cup=turned([[0,0],[.031,0],[.041,.108],[.043,.112],[.041,.115],[0,.115]],18);for(let i=0;i<7;i++)for(let j=0;j<(i%3?2:3);j++)add(i%2?white:red,cup,[winX-1.12+i*.105,y0+.590+j*.030,zb+.14],[0,0,0]);
 for(let i=0;i<4;i++){add(steel,soft(.17,.10,.26,.012),[winX-1.04+i*.185,y0+.066,zb+.30]);add(i%2?mat(0x3f5a26,.8):mat(0x9a3a1f,.75),soft(.15,.02,.24,.008),[winX-1.04+i*.185,y0+.112,zb+.30])}
 const bottle=turned([[0,0],[.028,0],[.030,.006],[.030,.135],[.024,.150],[.012,.158],[.0045,.200],[0,.201]],18);add(red,bottle,[winX+.18,y0+.014,W-.24]);add(mat(0xc99a1c,.45),bottle,[winX+.26,y0+.014,W-.25]);add(white,rod(.055,.12,22),[winX+.42,y0+.075,W-.27]);
 add(black,soft(.24,.17,.012,.006),[winX-.72,y0+.13,W-.24],[-.35,.25,0]);add(black,soft(.12,.012,.10,.005),[winX-.72,y0+.02,W-.28]);for(let i=0;i<5;i++)add(white,soft(.20,.012,.14,.004),[winX-.36,y0+.022+i*.012,W-.25],[0,.05*i,0]);
 // Window frame, sliding panes pushed to the ends, the counter on its brackets.
 add(steel,plate(panel(winW+.09,winH+.09,.07),.03,.008,{holes:[panel(winW-.005,winH-.005,.045,0,0,T.Path)]}),[winX,winY,W+.008]);for(const q of [-1,1]){add(steel,plate(panel(.50,winH-.02,.012),.018,.004,{holes:[panel(.44,winH-.08,.01,0,0,T.Path)]}),[winX+q*(winW/2-.26),winY,W-.03]);}
 add(steel,soft(winW+.12,.036,.40,.014,3),[winX,y0-.045,W+.205]);add(steel,soft(winW+.12,.07,.012,.005),[winX,y0-.075,W+.400]);for(const x of [-1.05,0,1.05])add(steel,plate([[0,0],[.33,0],[.33,-.03],[.03,-.30],[0,-.30]],.018,.004),[winX+x,y0-.066,W+.005],[0,-pi/2,0]);
 // ---- Awning: striped canvas from a roller to a front bar, slack between, with a scalloped edge.
 const stripes=texture(512,256,(c,w,h)=>{const n=10;for(let i=0;i<n;i++){c.fillStyle=i%2?'#d9d4c6':'#7d1420';c.fillRect(Math.round(i*w/n),0,Math.ceil(w/n),h)}for(let y=0;y<h;y+=2){c.fillStyle='rgba(0,0,0,'+(.03+.05*((y*7)%5)/5)+')';c.fillRect(0,y,w,1)}for(let i=0;i<260;i++){c.fillStyle='rgba(40,34,26,.05)';c.beginPath();c.ellipse((i*97)%w,(i*53)%h,6+(i%17),4+(i%9),0,0,7);c.fill()}});
 const canvas=new T.MeshStandardMaterial({map:stripes,roughness:.94,metalness:0,side:T.DoubleSide});canvas.name='Awning canvas';
 const aw=winW+.42,ya=y1+.20,za=W+.06,yb=y1-.10,zb2=W+1.38,nu=40,nv=14,P=[],U=[],I=[];
 for(let j=0;j<=nv+3;j++)for(let i=0;i<=nu;i++){const u=i/nu,v=Math.min(1,j/nv),hang=Math.max(0,j-nv)/3,sag=.055*Math.sin(pi*v)*(1-.25*Math.cos(2*pi*u*2)),scal=hang*(.10+.045*Math.abs(Math.sin(pi*u*10)));P.push(winX+(u-.5)*aw,ya+(yb-ya)*v-sag-scal,za+(zb2-za)*v+.012*hang);U.push(u,1-(v*.86+hang*.14))}
 for(let j=0;j<nv+3;j++)for(let i=0;i<nu;i++){const a=j*(nu+1)+i;I.push(a,a+nu+1,a+1,a+1,a+nu+1,a+nu+2)}
 const cloth=new T.BufferGeometry();cloth.setAttribute('position',new T.Float32BufferAttribute(P,3));cloth.setAttribute('uv',new T.Float32BufferAttribute(U,2));cloth.setIndex(I);cloth.computeVertexNormals();mesh(g,cloth,canvas,0,0,0);
 add(white,rod(.045,aw+.06,20),[winX,ya,za-.01],[0,0,pi/2]);add(white,rod(.022,aw+.02,14),[winX,yb,zb2],[0,0,pi/2]);for(const q of [-1,1]){const x=winX+q*(aw/2-.02);add(steel,pipe([[x,y1-.46,W+.02],[x,yb-.01,zb2]],.013));add(steel,soft(.05,.09,.03,.008),[x,y1-.46,W+.015]);add(steel,soft(.06,.12,.05,.01),[x,ya,W+.02])}
 // Menu board in a frame, beside the window.
 add(black,plate(panel(.70,1.06,.02),.035,.008),[x0-.50,winY-.02,W+.02]);mesh(g,new T.PlaneGeometry(.64,1.0),menu,x0-.50,winY-.02,W+.0395);
 // ---- Roof: exhaust fan over the flat top, vent, rooftop air conditioner of 42 x 28 x 13.5 in.
 add(steel,soft(.56,.12,.56,.01),[winX+.55,H+.07,-.12]);add(steel,turned([[.20,.0],[.31,.02],[.335,.10],[.335,.16],[.30,.18],[.235,.20],[.235,.33],[.20,.40],[.06,.43],[0,.43]],32),[winX+.55,H+.13,-.12]);
 add(white,soft(1.067,.343,.711,.12,4),[winX-1.45,H+.18,0]);for(let i=0;i<8;i++)add(dark,soft(.012,.13,.034,.004,1),[winX-1.985,H+.17,-.24+i*.068]);add(white,turned([[.09,0],[.09,.14],[.13,.15],[.13,.19],[0,.21]],22),[winX+1.45,H+.01,.42]);
 // Lettering on the roof sign, and Kev's logo large on the street side and small on the cab doors.
 for(const x of [-1.0,1.0])add(dark,soft(.05,.24,.05,.01),[winX+x,H+.13,W-.20]);add(paint,soft(2.7,.40,.07,.03,3),[winX,H+.43,W-.20]);add(steel,soft(2.62,.012,.012,.004),[winX,H+.265,W-.155]);k.done(fine,mesh);
 label(g,'FOOD TRUCK',winX,H+.43,W-.161,2.1,.27);
 logo(g,winX+.02,2.09,-W-.014,1.36,pi);logo(g,doorX+.02,1.60,inset(doorX)+.012,.34,0);logo(g,doorX+.02,1.60,-inset(doorX)-.012,.34,pi);
 // Its lamps light it in the walk (light.js).
 api.litSpace?.(g,[winX,winY,(zi+zb)/2],[winW/2+.06,winH/2+.02,(zi-zb)/2+.03]);
 return {group:g,fine}
}
