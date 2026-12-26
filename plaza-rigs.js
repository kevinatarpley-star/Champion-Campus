// Racing simulators, as real ones are built: a frame of slotted 40 x 80 mm aluminium bars, a bucket seat, a
// 300 mm wheel on its motor, three pedals and three 32 inch 16:9 screens (708.4 x 398.5 mm of picture each).
// The driver faces -z. The screens show Champion Circuit from the front row of the grid, traced by
// render/pano.py (the pose `circuit`). Nothing on them is a reading or a lap time.
import {kit} from './plaza-kit.js?v=3982b14a';
export function racingRigs(api,parent,{at=[-2.8,0,2.8],y:Y=.23,z:Z=.45}={}){
 const {T,mat,mesh,picture}=api,pi=Math.PI,k=kit(T),{soft,plate,panel,turned,pipe,rod,smooth,add}=k;
 const bar=mat(0xa7acb0,.36,.8),steel=mat(0xb4babd,.3,.85),black=mat(0x0d0f12,.5,.12),shell=mat(0x7d1420,.16,.2),suede=mat(0x26292e,.96,0),insert=mat(0x64101b,.95,0),rubber=mat(0x15171a,.86,0),carbon=mat(0x1a1d21,.32,.3),red=mat(0x8e1220,.4,.15),blue=mat(0x1d4f8a,.4,.15),pale=mat(0xd8d6cf,.5,.05),dark=mat(0x23272c,.62,.35);
 // A slotted bar: 40 mm wide, 40 or 80 mm tall, a T slot in the middle of every 40 mm of face.
 function slotted(length,tall=80){
   const h=tall/2,w=20,pts=[],slot=(cx,cy,ax,ay)=>{const nx=ay,ny=-ax;for(const [t,i] of [[-4.1,0],[-4.1,4.5],[-10,4.5],[-5.5,11],[5.5,11],[10,4.5],[4.1,4.5],[4.1,0]])pts.push([cx+ax*t-nx*i,cy+ay*t-ny*i])};
   const c=2.2,rows=tall===80?[-20,20]:[0];
   pts.push([w-c,-h],[w,-h+c]);for(const y of rows)slot(w,y,0,1);pts.push([w,h-c],[w-c,h]);slot(0,h,-1,0);pts.push([-w+c,h],[-w,h-c]);for(const y of rows.slice().reverse())slot(-w,y,0,-1);pts.push([-w,-h+c],[-w+c,-h]);slot(0,-h,1,0);
   const g=new T.ExtrudeGeometry(new T.Shape(pts.map(([x,y])=>new T.Vector2(x/1000,y/1000))),{depth:length,bevelEnabled:false});g.translate(0,0,-length/2);return smooth(g,.4)
 }
 const along=[0,0,0],across=[0,pi/2,0],upright=[pi/2,0,0];
 // ---- Frame: two rails, cross bars, wheel posts, pedal deck, screen stand.
 for(const s of [-1,1]){
   add(bar,slotted(1.35),[s*.27,.075,-.05],along);for(const z of [-.66,.56])add(rubber,rod(.022,.035,16),[s*.27,.0175,z]);
   add(bar,slotted(.62),[s*.27,.425,-.27],upright);add(steel,plate([[0,0],[.16,0],[.16,.045],[.045,.16],[0,.16]],.006,.0015),[s*.27+s*.024,.12,-.23],[0,-pi/2,0]);for(const [a,b] of [[.025,.03],[.025,.11],[.11,.025]])add(steel,rod(.0065,.008,6),[s*.27+s*.030,.12+b,-.23+a],[0,0,pi/2]);
   add(bar,slotted(1.18),[s*.27,.70,-1.10],upright);add(bar,slotted(.42,40),[s*.27,.095,-.90],along)
 }
 for(const z of [-.62,.20,.55])add(bar,slotted(.50),[0,.075,z],across);add(bar,slotted(.50,40),[0,.715,-.27],across);add(bar,slotted(.50),[0,1.24,-1.10],across);add(bar,slotted(1.05,40),[0,.09,-1.10],across);
 add(bar,slotted(.50),[0,.24,-.70],across);
 // ---- Seat: one shell bent from a side view, a width and a side bolster for each step along it.
 const seat=[[-.29,.300,.225,.050],[-.24,.292,.235,.075],[-.12,.262,.240,.105],[.02,.236,.238,.130],[.115,.236,.232,.145],[.175,.272,.226,.145],[.215,.350,.226,.135],[.250,.470,.240,.135],[.288,.610,.262,.140],[.322,.735,.282,.125],[.350,.845,.262,.095],[.372,.940,.205,.080],[.388,1.020,.165,.070],[.398,1.085,.135,.040],[.402,1.115,.100,.010]];
 const line=new T.CatmullRomCurve3(seat.map(([z,y])=>new T.Vector3(0,y,z)),false,'centripetal'),NV=46,NU=26;
 const step=(v,c)=>{const f=v*(seat.length-1),i=Math.min(seat.length-2,Math.floor(f)),t=f-i,q=t*t*(3-2*t);return seat[i][c]*(1-q)+seat[i+1][c]*q};
 function skin(u,v,out){
   const c=line.getPoint(v),t=line.getTangent(v),n=[0,t.z,-t.y];if(n[1]*1+n[2]*-.6<0){n[1]*=-1;n[2]*=-1}
   const half=step(v,2),lift=step(v,3)*Math.pow(Math.abs(u),3.1)+out;return [half*(u+.10*Math.sign(u)*Math.pow(Math.abs(u),3)*(1-Math.abs(u)*.9)),c.y+n[1]*lift,c.z+n[2]*lift]
 }
 function sheet(fn,nu,nv,flip){const P=[],I=[];for(let j=0;j<=nv;j++)for(let i=0;i<=nu;i++)P.push(...fn(i/nu,j/nv));for(let j=0;j<nv;j++)for(let i=0;i<nu;i++){const a=j*(nu+1)+i,b=a+1,c=a+nu+1,d=c+1;flip?I.push(a,c,b,b,c,d):I.push(a,b,c,b,d,c)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setIndex(I);g.computeVertexNormals();return g}
 add(suede,sheet((a,b)=>skin(a*2-1,b,.012),NU,NV,true));add(shell,sheet((a,b)=>skin((a*2-1)*1.012,b,-.012),NU,NV,false));
 const edge=[];for(let i=0;i<=30;i++)edge.push(skin(-1,i/30,0));for(let i=1;i<8;i++)edge.push(skin(-1+i/4,1,0));for(let i=30;i>=0;i--)edge.push(skin(1,i/30,0));for(let i=1;i<8;i++)edge.push(skin(1-i/4,0,0));add(shell,pipe(edge,.0125,8,150,true));
 // Loose pads: cushion, small of the back, shoulders and head, each stuffed and a little proud.
 for(const [v0,v1,w,m] of [[.035,.285,.70,suede],[.41,.575,.66,insert],[.595,.735,.66,insert],[.80,.905,.62,suede]])add(m,sheet((a,b)=>{const u=a*2-1,q=b*2-1,puff=.030*Math.pow(Math.max(0,1-Math.pow(Math.abs(u),5)),.5)*Math.pow(Math.max(0,1-Math.pow(Math.abs(q),5)),.5);return skin(u*w,v0+(v1-v0)*b,.011+puff)},16,14,true));
 for(const s of [-1,1]){const p=skin(s*.52,.77,.014);add(black,soft(.075,.026,.02,.01),p,[-.25,0,0]);add(steel,plate([[-.17,0],[.17,0],[.17,.10],[.13,.17],[-.11,.13],[-.17,.10]],.005,.0015),[s*.215,.115,.02],[0,pi/2,0])}
 // Belts: two over the shoulders, two round the hips, and the buckle.
 for(const s of [-1,1]){const pts=[];for(let i=0;i<=9;i++)pts.push(skin(s*(.36-.10*i/9),.755-.40*i/9,.050));const c=new T.CatmullRomCurve3(pts.map(p=>new T.Vector3(...p)));add(red,sheet((a,b)=>{const p=c.getPoint(b);return [p.x+(a-.5)*.050,p.y,p.z-.001]},2,22,true));const hip=[skin(s*.92,.30,.03),skin(s*.62,.315,.055),skin(s*.20,.335,.062)],h=new T.CatmullRomCurve3(hip.map(p=>new T.Vector3(...p)));add(red,sheet((a,b)=>{const p=h.getPoint(b);return [p.x,p.y+(a-.5)*.045,p.z+(a-.5)*.022]},2,12,s<0))}
 const buckle=skin(0,.345,.072);add(steel,turned([[0,.010],[.026,.010],[.031,.004],[.031,-.010],[0,-.010]],24),buckle,[-1.0,0,0]);
 // ---- Wheel, 300 mm across, on its hub and the motor behind it.
 const tilt=.30,wy=.845,wz=-.27,hub=(x,y,z)=>[x,wy+y*Math.cos(tilt)+z*Math.sin(tilt),wz-y*Math.sin(tilt)+z*Math.cos(tilt)],lean=[-tilt,0,0];
 add(carbon,soft(.17,.15,.24,.014,2),hub(0,0,-.17),lean);for(let i=0;i<9;i++)add(black,soft(.176,.004,.20,.0015,1),hub(0,-.056+i*.014,-.17),lean);add(steel,rod(.026,.075,24),hub(0,0,-.022),[pi/2-tilt,0,0]);add(steel,plate([[-.13,-.05],[.13,-.05],[.13,.03],[-.13,.03]],.008,.002),[0,.742,-.40],[pi/2,0,0]);
 const rim=[];for(let i=0;i<64;i++){const a=i/64*2*pi,r=.1345;rim.push(hub(Math.sin(a)*r,Math.cos(a)*r,.045))}add(suede,pipe(rim,.0155,12,96,true));const mark=[];for(let i=-3;i<=3;i++)mark.push(hub(Math.sin(i*.028)*.1345,Math.cos(i*.028)*.1345,.045));add(red,pipe(mark,.0159,12,8));
 const spoke=new T.Shape();spoke.moveTo(-.128,.030);spoke.quadraticCurveTo(-.07,.040,-.055,.052);spoke.lineTo(.055,.052);spoke.quadraticCurveTo(.07,.040,.128,.030);spoke.lineTo(.128,-.004);spoke.quadraticCurveTo(.06,-.02,.040,-.055);spoke.lineTo(.020,-.128);spoke.lineTo(-.020,-.128);spoke.lineTo(-.040,-.055);spoke.quadraticCurveTo(-.06,-.02,-.128,-.004);spoke.closePath();add(carbon,plate(spoke,.006,.002),hub(0,0,.030),lean);
 add(black,soft(.115,.085,.022,.009,2),hub(0,.004,.042),lean);[[-.040,.028,red],[-.040,.002,blue],[-.040,-.024,pale],[.040,.028,pale],[.040,.002,red],[.040,-.024,blue]].forEach(([x,y,m])=>add(m,rod(.0062,.010,14),hub(x,y,.056),[pi/2-tilt,0,0]));for(const x of [-.014,.014]){add(dark,rod(.0085,.016,18),hub(x,-.024,.058),[pi/2-tilt,0,0]);add(pale,soft(.0016,.007,.001,.0003,1),hub(x,-.021,.0665),lean)}add(dark,soft(.052,.026,.004,.002,1),hub(0,.016,.054),lean);
 for(const s of [-1,1])add(carbon,plate([[0,-.03],[.075,-.045],[.080,.045],[0,.03]],.0025,.0008),hub(s>0?.045:-.045,0,.012),[-tilt,s>0?0:pi,0]);
 // ---- Pedals on their plate, the heel rest, the cables that run from all of it to the computer.
 const deck=.42;add(black,plate(panel(.42,.30,.012),.006,.002),[0,.265,-.79],[-pi/2+deck,0,0]);add(rubber,soft(.42,.05,.02,.006),[0,.215,-.64],[deck,0,0]);
 for(const [x,w,h] of [[-.125,.062,.082],[.01,.075,.078],[.135,.052,.150]]){add(steel,soft(.020,.21,.014,.004),[x,.375,-.835],[-.22,0,0]);add(steel,plate(panel(w,h,.008,0,0),.005,.0016,{holes:[-1,0,1].flatMap(i=>[-1,1].map(j=>panel(.012,.012,.006,i*w*.29,j*h*.24,T.Path)))}),[x,h>.1?.415:.455,-.795],[-.36,0,0]);add(dark,soft(.05,.05,.12,.008),[x,.29,-.86],[deck*.6,0,0]);add(steel,rod(.012,.10,12),[x,.335,-.875],[1.1,0,0])}
 for(const pts of [[[0,.33,-.92],[.10,.15,-.98],[.24,.05,-1.0],[.52,.03,-.92]],[[0,wy-.08,-.55],[.06,.55,-.72],[.20,.20,-.95],[.50,.05,-.95]],[[0,1.18,-1.16],[.18,.80,-1.17],[.30,.25,-1.14],[.54,.06,-1.0]]])add(black,pipe(pts,.0045,6));
 // The computer beside the frame, glass on the side the visitor sees.
 add(black,soft(.215,.45,.43,.012),[.62,.225,-.92]);const see=new T.MeshStandardMaterial({color:0x10161a,roughness:.08,metalness:.5});see.name='Van glass';add(see,plate(panel(.38,.40,.01),.004,.001),[.7295,.235,-.92],[0,pi/2,0]);for(let i=0;i<3;i++)add(dark,turned([[.054,.004],[.060,.004],[.060,-.004],[.054,-.004]],26),[.62,.09+i*.135,-.7035],[pi/2,0,0]);
 // ---- Three screens, each turned to face the driver's eyes.
 const eyeZ=.10,far=.92,sw=.7084,sh=.3985,frame=.008,turn=2*Math.atan((sw/2+frame)/far),cy=1.20,centre=[[0,0],[-1,turn],[1,-turn]].map(([s,r])=>[s===0?0:s*Math.sin(turn)*far,cy,eyeZ-Math.cos(s*turn)*far,r]);
 const pictureMap=picture('circuit.webp',1920,360,(c,w,h)=>{c.fillStyle='#0b0f14';c.fillRect(0,0,w,h)}),shown=new T.MeshBasicMaterial({map:pictureMap,toneMapped:false});shown.name='Screen';
 const panes=centre.map(([x,y,z,r],i)=>{
   const c=Math.cos(r),s=Math.sin(r),put=(dx,dy,dz)=>[x+dx*c+dz*s,y+dy,z-dx*s+dz*c],face=[0,r,0];
   add(black,soft(sw+2*frame,sh+2*frame,.016,.006,2),put(0,0,-.010),face);add(black,soft(sw*.72,sh*.66,.045,.018,2),put(0,-.01,-.036),face);add(steel,plate(panel(.12,.12,.006),.004,.001),put(0,0,-.062),face);
   const g=new T.PlaneGeometry(sw,sh),u=g.attributes.uv;for(let j=0;j<u.count;j++)u.setX(j,(u.getX(j)+[1,0,2][i])/3);g.rotateY(r);g.translate(...put(0,0,-.0015));return g
 });
 add(bar,slotted(.20,40),[0,1.21,-.96],along);for(const s of [-1,1]){const [x,,z,r]=centre[s<0?1:2];add(bar,slotted(.60,40),[s*.44,1.21,-1.02],[0,pi/2+s*.42,0]);add(steel,plate(panel(.13,.10,.008),.006,.0015),[s*.27,1.21,-1.078],[0,0,0])}
 const pane=new T.BufferGeometry(),P=[],N=[],U=[],I=[];for(const g of panes){const o=P.length/3;P.push(...g.attributes.position.array);N.push(...g.attributes.normal.array);U.push(...g.attributes.uv.array);I.push(...[...g.index.array].map(i=>i+o))}
 pane.setAttribute('position',new T.Float32BufferAttribute(P,3));pane.setAttribute('normal',new T.Float32BufferAttribute(N,3));pane.setAttribute('uv',new T.Float32BufferAttribute(U,2));pane.setIndex(I);
 // Three alike: every material is drawn once for all of them.
 const made=[],hold=new T.Group();k.done(hold,(p,g,m)=>made.push([g,m]));made.push([pane,shown]);
 const all=new T.Group();all.name='Racing rigs';all.userData.dynamic=true;parent.add(all);
 for(const x of at){const g=new T.Group();g.name='Racing rig';g.position.set(x,Y,Z);all.add(g);for(const [geo,m] of made)mesh(g,geo,m,0,0,0)}
 return all
}
