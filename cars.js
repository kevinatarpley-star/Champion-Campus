import {vehicleSurfaces} from './vehicle-surfaces.js?v=95af61fd';
// Original full-scale study models. All coordinates are metres, nose toward +Z.
// The geometry is built just once per body style and shared by all its finishes.
export function createCarFactory({ T }) {
  const shapes = new Map(), finishes = new Map(), colors = new Map();
  const colorOf = n => {
    if (!colors.has(n)) colors.set(n, new T.Color(n));
    return colors.get(n);
  };
  const standard = opts => new T.MeshStandardMaterial({
    side: T.DoubleSide, vertexColors: true, ...opts
  });
  const atlas=vehicleSurfaces(T);
  const surfaces = {
    alloy: standard({metalness: .90, roughness: .14, envMapIntensity:1.45}),
    cabin: standard({roughness: .79}),
    window: standard({metalness: .42, roughness: .11, transparent:true, opacity:.28, depthWrite:false, envMapIntensity:1.15}),
    lens: standard({map:atlas,metalness:.29,roughness:.185,envMapIntensity:1.15}),
    rubber: standard({map:atlas,roughness:.73,bumpMap:atlas,bumpScale:.011})
  };
  const silver=0xdfebf0, dark=0x141b21, white=0xf5ede0, glass=0x172c36;
  const sine=Math.sin, cosine=Math.cos, tau=2*Math.PI;
  const clamp = x => Math.min(1,Math.max(0,x));
  const mix = (a,b,u) => a+(b-a)*u;
  const lerp = (a,b,u) => a.map((v,i) => mix(v,b[i],u));
  const add = (p,d,t) => p.map((v,i)=>v+d[i]*t);
  function makeShape(variant) {
    const fin = variant===1, spyder = variant===2, truck = variant===3, fast = variant===0;
    const mesh = {};
    let nearOnly=false;
    // An indexed parametric patch keeps curved body panels smooth while
    // preserving sharp breaks between sheet metal, glass and brightwork.
    function grid(surface, color, rows, uv) {
      let b=mesh[surface]??={positions:[],indices:[],farIndices:[],colors:[]};
      let n=rows[0].length, base=b.positions.length/3;
      const c=colorOf(color);
      // Reuse the original vertices, normals, colors and UVs. At distance only
      // change the triangle list. Retain the end rows, roll edges and wheel wells.
      if(!nearOnly){
        const stepX=n>16?3:n>7?2:1,stepY=rows.length>9?2:1;
        for(let y=0;y<rows.length-1;y+=stepY)for(let x=0;x<n-1;x+=stepX){
          const a=base+y*n+x,b=base+Math.min(y+stepY,rows.length-1)*n+x;
          const d=Math.min(stepX,n-1-x);
          bIndex(b,a,d)
        }
        function bIndex(bottom,top,width){
          b.farIndices.push(top,top+width,bottom+width,top,bottom+width,bottom)
        }
      }
      for(let j=0;j<rows.length;j++) for(let i=0;i<n;i++) {
        if(surfaces[surface]?.map){
          const [u,v]=uv?uv(rows[j][i],i,j):[512,967];
          (b.uv??=[]).push(u/1024,1-v/1024)
        }
        b.positions.push(...rows[j][i]); b.colors.push(c.r,c.g,c.b);
        if(i&&j) {
          const k=base+j*n+i;
          // The wheel openings collapse some rows to a common arch.
          // Skip these zero-area faces before uploading shared buffers.
          const same=(a,d)=>a[0]===d[0]&&a[1]===d[1]&&a[2]===d[2];
          if(!same(rows[j-1][i-1],rows[j-1][i])) b.indices.push(k-n-1,k-n,k);
          if(!same(rows[j][i-1],rows[j][i])) b.indices.push(k-n-1,k,k-1);
        }
      }
    }
    const quad=(m,c,a,b,d,e) => grid(m,c,[[a,b],[e,d]]);
    const ramp=(n,f) => Array.from({length:n+1},(_,i)=>f(i/n,i));
    function box(m,c,x,y,z,w,h,d) {
      const a=x-w/2,b=x+w/2,lo=y-h/2,hi=y+h/2,s=z-d/2,t=z+d/2;
      const corners=[[a,lo,s],[b,lo,s],[b,hi,s],[a,hi,s],[a,lo,t],[b,lo,t],[b,hi,t],[a,hi,t]];
      for (const ids of [[0,3,2,1],[4,5,6,7],[0,4,7,3],[1,2,6,5],[3,7,6,2],[0,1,5,4]]) {
        quad(m,c,...ids.map(i=>corners[i]));
      }
    }
    // Cylinder or turned/ring section, axis X, Y or Z.
    function turned(m,c,origin,axis,profile,n=12,uv) {
      const a=(axis+1)%3,b=(axis+2)%3;
      grid(m,c,profile.map(([t,r])=>ramp(n,u=>{
        const p=origin.slice();
        p[axis]+=t; p[a]+=r*cosine(u*tau);p[b]+=r*sine(u*tau); return p;
      })),uv);
    }
    function trim(a,b,r=.013,m='alloy',c=silver) {
      const delta=new T.Vector3(...b).sub(new T.Vector3(...a)).normalize();
      const u=new T.Vector3(0,Math.abs(delta.y)>.98?0:1,Math.abs(delta.y)>.98?1:0).cross(delta).normalize();
      const v=delta.clone().cross(u);
      const vecU=u.toArray(),vecV=v.toArray();
      grid(m,c,[a,b].map(point=>ramp(4,t=>add(add(point,vecU,r*cosine(t*tau)),vecV,r*sine(t*tau)))));
    }
    function outline(points,r,m,c) {
      for (let i=1;i<points.length;i++) trim(points[i-1],points[i],r,m,c);
    }
    const half = [2.275,2.34,2.095,2.355][variant];
    const halfWidth = [.945,.966,.883,.956][variant];
    const radius = [.357,.357,.337,.379][variant];
    const rear = [-1.354,-1.407,-1.272,-1.405][variant];
    const front = [1.359,1.401,1.286,1.458][variant];
    const waist=[.848,.916,.755,1.01][variant];
    const smooth = u=>clamp(u)**2*(3-2*clamp(u));
    const hump = (u,scale)=>Math.exp(-((u/scale)**2));
    const rise = z=>smooth((-z-.46)/(half-.47));
    const tip = z=>clamp((z-front)/(half-front));
    const tailDrop = z=>clamp((-z+rear)/(half+rear));
    const belt = z => waist + (fin?.16:fast?.094:truck?.024:.059)*rise(z)
      + (spyder?.110:fast?.054:.042)*hump(z-front,.625)
      + (spyder?.094:fast?.084:.053)*hump(z-rear,.595)
      - (spyder?.143:truck?.075:.088)*tip(z)**2
      - (fin?.009:fast?.057:.077)*tailDrop(z)**2;
    const width = z => halfWidth*(1-(spyder?.16:truck?.09:.061)*tip(z)**2
      -(spyder?.20:.080)*tailDrop(z)**2-(spyder?.105:fast?.06:.044)*hump(z,.93));
    const wells = radius+.044;
    const zs = [-half,-half+.024,-half+.066,-half+.156,-half+.295,
      -.92,-.812,-.71,-.52,-.33,-.11,.13,.36,.52,.7,.84,.921,half-.31,half-.181,half-.075,half-.025,half];
    for(const cz of [rear,front]){
      for(let i=0;i<=16;i++) zs.push(cz-wells*cosine(i*Math.PI/16));
      zs.push(cz-wells-.019,cz+wells+.019);
    }
    zs.sort((a,b)=>a-b);
    const shoulder = (z,x)=> belt(z)+.036 - (fin?.185:.014)*rise(z)
      - (spyder?.069:.044)*hump(z-front,.58) - (spyder?.085:.042)*hump(z-rear,.6)
      + (spyder?.067:.045)*(1-x*x) + (fast?.034:truck?.05:0)*hump(x,.43);
    const skin=(z,t)=>width(z)*(.868+.154*smooth(t/.52) -.05*smooth((t-.663)/.337)
      - (spyder?.049:.028)*hump(z,.91)*hump(t-.38,.23) + .018*hump(t-.80,.074));
    const axisT=(z,y)=>clamp((y-.202)/(belt(z)-.202));
    const bodyX=(z,y)=>skin(z,axisT(z,y));
    const lower = z=>.204+.038*tailDrop(z)+.044*tip(z);
    const sideCurve = (z,w)=>[
      [w*.977,belt(z)-.014,z],[w*.954,belt(z)+.017,z],
      [w*.92,belt(z)+.038,z],[w*.864,belt(z)+.043,z],
      ...[.745,.624,.52,.395,.266,.14,0].map(u=>[w*u,shoulder(z,u),z])];
    const sidePoints=(z,s)=>{
      const w=s*width(z),top=belt(z),dist=Math.min(Math.abs(z-rear),Math.abs(z-front));
      const low=dist<=wells+.0001 ? radius+Math.sqrt(Math.max(0,wells*wells-dist*dist)) : lower(z);
      const sample=u=>{const y=Math.max(low,mix(.202,top,u));return [s*bodyX(z,y),y,z]};
      const y1=Math.max(low,top-.014);
      return [[w*.707,low,z], [s*bodyX(z,low),low,z], ...[.12,.29,.456,.592,.684,.787,.867,.942].map(sample),
        [w*.977,y1,z], ...sideCurve(z,w).slice(1)];
    };
    for(const side of [-1,1]) {
      const panel=zs.map(z=>sidePoints(z,side));
      // Split the upper skin at the door rails. Preserve full deck panels
      // ahead of the cowl and behind the seats.
      const aft=zs.indexOf(-.71),fore=zs.indexOf(.52);
      for(const strip of [panel.slice(0,aft+1),panel.slice(fore)])
        grid('paint',0xffffff,strip.map(row=>row.slice(1)));
      grid('paint',0xffffff,panel.slice(aft,fore+1).map(row=>row.slice(1,15)));
      grid('cabin',0x0e1013,panel.map(row=>row.slice(0,2)));
      for(const z of [rear,front]){
        const arc=(t,h)=>{
          const u=z-(wells+h)*cosine(t*Math.PI),y=radius+(wells+h)*sine(t*Math.PI);
          return [side*(bodyX(u,y)+.006+.03*hump(h-.015,.019)),y,u];
        }
        grid(fin?'alloy':'paint',fin?silver:0xffffff,ramp(18,t=>[-.006,.009,.02,.042].map(h=>arc(t,h))));
        grid('cabin',0x090d11,ramp(18,t=>[arc(t,-.006),[side*.56,radius+wells*sine(t*Math.PI),z-wells*cosine(t*Math.PI)]]));
      }
      // Following compound surface curves keeps seams grounded on the fenders.
      const line = (z,y,w=.006)=>[side*(bodyX(z,y)+w),y,z];
      const seamZ=fast?-.845:truck?-.782:-.748;
      for(const z of [seamZ,.658]){
        const pp=ramp(9,u=>{
          const y=mix(.267,belt(z)-.008,u);
          return line(z+(z<0?.073:-.041)*(1-u)**4,y,.003);
        });
        outline(pp,.005,'cabin',0x221b1c);
      }
      const start=rear+wells+.03,end=front-wells-.035;
      grid('alloy',silver,ramp(12,u=>{
        const z=mix(start,end,u);
        return [line(z,.238,.009),line(z,.259,.024),line(z,.274,.011)];
      }));
      if(fin||truck||fast) {
        grid('alloy',fast?0x9fa6ac:silver,zs.map(z=>[.104,.093,fast?.089:.075].map(d=>line(z,belt(z)-d,.008))));
      }
      const latch=seamZ+.168,latchY=belt(latch)-.147;
      const knob=line(latch,latchY,.015);
      turned('alloy',silver,knob,2,[[-.087,.005],[-.07,.019],[.059,.017],[.088,.005]],8);
      turned('alloy',silver,line(latch-.094,latchY-.049,.004),0,[[0,.019],[side*.007,.018],[side*.01,0]],8);
      if(fast) {
        // Satin-rocker accent and intake behind the leading edge of the door.
        grid('cabin',0x191c23,ramp(10,t=>{
          const z=mix(start,end,t);return [line(z,.286,.013),line(z,.36,.011)];
        }));
        for(let i=0;i<3;i++) {
          let z=.733+i*.057;
          outline(ramp(4,u=>line(z-.051*u,.524+u*.167,.006)),.013,'cabin',0x181925);
        }
      }
      const mx=width(.478);
      trim([side*mx*.895,waist+.029,.482],[side*(mx+.045),waist+.156,.459],.016);
      turned('alloy',silver,[side*(mx+.055),waist+.157,.459],2,[[-.023,0],[-.024,.068],[-.019,.083],[.011,.081],[.047,.054],[.056,0]],12);
      // Rounded tire shoulder, inset brake disc, bright rolled rim and machined spokes.
      for(const cz of [rear,front]){
        const wx=side*(halfWidth-.121), center=[wx,radius,cz],r=radius;
        const spin=(m,c,profile,n=28)=>turned(m,c,center,0,profile.map(([x,t])=>[x*side,t]),n);
        const sidewall=([,y,z])=>[256-side*(z-cz)*244/r,512-(y-r)*244/r];
        const skin=(profile,uv)=>turned('rubber',0xffffff,center,0,profile.map(([x,h])=>[side*x,h]),32,uv);
        skin([[-.111,.207],[-.121,r-.063],[-.112,r-.021]],sidewall);
        skin([[-.112,r-.021],[-.088,r],[-.044,r],[-.038,r-.006],[-.032,r],
              [.032,r],[.038,r-.006],[.044,r],[.088,r],[.112,r-.021]],
              ([x],i)=>[1+i*1022/32,125+(x-wx)*side*1010]);
        skin([[.112,r-.021],[.121,r-.058],[.122,r-.081],[.118,.215],[.106,.204]],sidewall);
        if(fin||truck)spin('cabin',0xece6da,[[.12,.215],[.124,.265],[.124,.288]],32);
        spin('alloy',silver,[[.101,.213],[.122,.216],[.124,.206],[.121,.195],[.088,.175]]);
        spin('cabin',0x161a20,[[.079,.185],[.079,0]],20);
        spin('alloy',0x93999a,[[.082,.15],[.082,.073],[.09,.072],[.09,0]],24);
        if(!fin&&!truck){
          nearOnly=true;
          spin('cabin',0x303437,[[.083,.135],[.083,.132]],24);
          spin('alloy',0x464a51,[[.084,.093],[.084,.089]],24);
          const hx=wx+.093*side;
          box('cabin',0x8e151c,hx,radius+.041,cz-.12,.032,.122,.052);
          box('alloy',0xb5b5b4,hx+.017*side,radius+.043,cz-.123,.004,.067,.013);
          nearOnly=false;
        }
        if(!fin&&!truck) {
          for(let i=0;i<5;i++){
            const spoke=(angle,r,x) => [wx+side*x, radius+r*cosine(angle),cz+r*sine(angle)];
            let a=i*tau/5;
            grid('alloy',silver,[[.04,.59,.15],[.081,.306,.131],[.146,.122,.108],[.193,.193,.112]].map(([R,A,X])=>
              [-1,-.74,.74,1].map(u=>spoke(a+u*A,R,X-(Math.abs(u)>.9?.013:0)))));
            turned('alloy',silver,spoke(a,.052,.145),0,[[0,.012],[side*.014,.011],[side*.014,0]],6);
          }
        }
        spin('alloy',silver,fin||truck?[[.092,.164],[.123,.159],[.151,.119],[.157,.082],[.166,0]]:
          [[.114,.079],[.148,.071],[.152,.039],[.145,0]],20);
        spin('alloy',0x444953,[[-.108,.213],[-.108,0]],18);
        spin('lens',fast?0x711820:0x303942,[[.169,.032],[.17,0]],14);
      }
    }
    // Serviceable underside, kept within the lift-arm pads at x = ±.758.
    const iron=0x454a4c, steel=0x747877;
    box('cabin',0x212529,0,.267,0,halfWidth*1.41,.101,half*1.831);
    nearOnly=true;
    for (const z of [front,rear]){
      turned('cabin',iron,[0,radius,z],0,[[-.752,.048],[.752,.048]],9);
      box('cabin',iron,0,.212,z-.136,1.215,.087,.121);
      for(const d of [-1,1]){
        trim([d*.461,.224,z-.15],[d*.719,.284,z],.038,'cabin',iron);
        trim([d*.451,.203,z+.174],[d*.722,.285,z],.032,'cabin',iron);
      }
    }
    turned('cabin',iron,[0,.2,0],2,[[rear,.046],[front-.45,.046]],10);
    turned('cabin',iron,[0,.212,rear],2,[[-.136,.053],[-.092,.094],[.048,.099],[.135,.06],[.197,.053]],12);
    box('cabin',0x373d40,0,.193,front,.371,.118,.426);
    turned('alloy',steel,[0,.213,front-.51],2,[[-.17,.054],[-.083,.073],[.19,.1],[.291,.098]],10);
    for(const d of [-1,1]){
      box('cabin',iron,d*.559,.195,.012,.087,.064,3.54);
      for(let i=-4;i<5;i++)box('cabin',0x353a3e,d*.314,.209,.208*i,.387,.023,.034);
      const pipeZ=[[-half+.065,.55,.204],[rear-.25,.395,.184],[rear+.25,.387,.174],[.41,.28,.169],[front,.265,.184]];
      outline(pipeZ.map(([z,x,y])=>[d*x,y,z]),.031,'alloy',steel);
      turned('alloy',0x656769,[d*.357,.182,-.677],2,[[-.271,.032],[-.24,.071],[.16,.071],[.21,.03]],10);
      for(const z of [-.84,-.57])turned('alloy',0x92918f,[d*.357,.182,z],2,[[-.008,.074],[.008,.074]],10);
    }
    nearOnly=false;
    for(const dir of [-1,1]){
      const z=half*dir,w=width(z), top=belt(z);
      const point=sidePoints(z,1).slice(1);
      // Rounded returns of the valances into the flanks.
      const endWall=point.slice(0,10).map(([x,y])=>ramp(14,u=>[
        x*(2*u-1),y,z+dir*.052*sine(u*Math.PI)]));
      grid('paint',0xffffff,endWall);
      for(const side of [-1,1]){
        grid('paint',0xffffff,sideCurve(z,side*w).map(([x,y])=>[
          [x,y,z],[x,top-.014,z+dir*.052*cosine(x/(w*.977)*Math.PI*.5)]]));
      }
      // Bumpers wrap around the front and return under the headlights.
      const bump=(u,h,d)=>[1.029*w*Math.max(-1,Math.min(1,u)),.413+h,
         z+dir*(d-.026*u*u-.247*Math.max(0,(Math.abs(u)-.861)/.22)**2)];
      const across=[-1.106,-1.031,-1,-.964,-.927,-.86,-.73,-.49,-.25,0,.25,.49,.73,.86,.927,.964,1,1.031,1.106];
      grid('alloy',silver,across.map(u=>[[-.072,-.02],[-.063,.105],[-.041,.126],[.038,.134],[.061,.117],[.065,-.01]]
        .map(([h,d])=>bump(u,h,d))));
      grid('cabin',0x12151b,across.map(u=>[bump(u,-.013,.135),bump(u,.012,.136)]));
      box('alloy',silver,0,.357,z+dir*.148,.342,.158,.02);
      const plateZ=z+dir*.161;
      grid('lens',0xffffff,[-1,1].map(j=>[-1,1].map(i=>[dir*i*.159,.357-j*.068,plateZ])),
        (_,i,j)=>[variant*256+2+i*252,778+118*j]);
      for (let side of [-1,1]) {
        const x=w*side;
        if (dir<0) {
          if(fin||spyder) {
            for(let i=0;i<2;i++) {
              const org=[x*(.813-i*.236),fin?.763:.597,z-.049];
              turned('alloy',silver,org,2,[[-.053,.083],[-.033,.097],[.039,.094]],16);
              turned('lens',0xcb1016,org,2,[[-.068,0],[-.055,.068],[-.05,.083]],16);
            }
          } else {
            for (let i=0;i<(fast?3:1);i++){
              const center=x*(.819-.142*i);
              box('alloy',silver,center,.681,z-.037,.106,.198,.062);
              box('lens',0xe1151c,center,.681,z-.077,.081,.173,.027);
            }
          }
          turned('alloy',silver,[side*.55,.207,z],2,[[-.114,.053],[.118,.053]],14);
          turned('cabin',dark,[side*.55,.207,z],2,[[-.117,0],[-.117,.047]],14);
        } else {
          const org=[side*w*.774,truck?.773:fin?.718:spyder?.592:.627,z+.021];
          const r=spyder?.093:.117;
          turned('alloy',silver,org,2,[[-.016,r+.026],[.035,r+.032],[.064,r+.018],[.06,r],[.026,r-.012]],18);
          turned('cabin',0x141619,org,2,[[.057,r],[.06,r*.945]],24);
          turned('lens',0xffffff,org,2,[[.058,r*.947],[.066,r*.83],[.073,r*.59],[.078,r*.32],[.079,0]],28,
            ([px,py])=>[768+(px-org[0])*251/r,512-(py-org[1])*251/r]);
          for(const a of [.5,2.59,4.68]){
            const rim=[org[0]+(r+.009)*cosine(a),org[1]+(r+.009)*sine(a),org[2]+.064];
            turned('cabin',0x2c3337,rim,2,[[0,.005],[.002,0]],6);
          }
          box('lens',0xf28e23,side*w*.767,.507,z+.059,.121,.034,.027);
        }
      }
    }
    // Brightwork specific to each generation, including the flared tail fins.
    if(fin) {
      for (const side of [-1,1]) {
        grid('paint',0xffffff,ramp(8,u=>{
          let z=mix(-half,-.93,u), x=side*width(z), y=belt(z);
          return [[x*.79,y+.042,z],[x*.968,y+.018+.145*(1-u)**2,z],[x,y-.041,z]];
        }));
        outline(ramp(8,u=>{let z=mix(-half,-.93,u);return [side*width(z)*.968,belt(z)+.02+.145*(1-u)**2,z]}),.014);
        quad('alloy',silver,[side*.79*width(-half),belt(-half)+.042,-half],
             [side*width(-half)*.968,belt(-half)+.163,-half],
             [side*width(-half),belt(-half)-.041,-half],[side*.79*width(-half),belt(-half)-.041,-half]);
      }
      trim([-.408,.868,-half-.066],[0,.729,-half-.061],.018);
      trim([.408,.868,-half-.066],[0,.729,-half-.061],.018);
    }
    if(fast || spyder) {
      turned('alloy',silver,[0,.685,-half-.059],2,[[-.028,0],[-.028,.085],[.011,.084]],14);
      turned('cabin',dark,[0,.685,-half-.059],2,[[-.031,0],[-.031,.068]],14);
    }
    if(fast) {
      for(const side of [-1,1]){
        const pts=t=>[.208,.226,.27,.375,.413,.427].map((p,j)=>{
          let z=.844+t*.761,x=side*p;
          return [x,shoulder(z,p/width(z))+(j===0||j===5?0:j===1||j===4?.029:.047)*smooth(t*1.83),z];
        });
        grid('paint',0xffffff,ramp(9,pts));
        grid('cabin',0x12171d,pts(1).map(([x,y,z])=>[[x,y,z],[x,shoulder(z,Math.abs(x)/width(z)),z]]));
      }
    }
    const grilleW=width(half)*(fast?1.22:1.174);
    const grilleH=truck?.728:fin?.68:spyder?.587:.625;
    const grilleHalf=truck?.17:spyder?.093:.122;
    const grillePoint=(u,v,d)=>[u*grilleW*.5*(1-.086*Math.abs(v)**4),
      grilleH+v*grilleHalf*(1-.117*Math.abs(u)**8),half+d-.032*u*u];
    grid('alloy',silver,ramp(14,t=>[-1.09,-.96,0,.96,1.09].map(v=>grillePoint(t*2-1,v,.068))));
    grid('cabin',0x0a0f16,ramp(14,t=>[-.906,0,.906].map(v=>grillePoint((t*2-1)*.959,v,.077))));
    for(let i=-3;i<=3;i++) grid('alloy',fast?0x66717e:silver,ramp(10,t=>[
      grillePoint((t*2-1)*.953,i*.256-.029,.081),grillePoint((t*2-1)*.953,i*.256+.042,.087)]));
    turned('alloy',silver,[0,grilleH,half+.091],2,[[.012,0],[.012,.058],[0,.058]],12);
    turned('lens',0xb82829,[0,grilleH,half+.091],2,[[.014,0],[.014,.039]],10);
    if(fast||spyder) for(let side of [-1,1]){
      const bands=zs.filter(z=>z>(spyder?.48:.7));
      grid('cabin',white,bands.map(z=>[.022,.105,.177].map(u=>
        [u*side,shoulder(z,u/width(z))+.003,z])));
    }
    // Bowed laminated glass, channel trim and separately surfaced pillars.
    const base=waist+.028, roof=truck?1.706:fin?1.452:fast?1.328:1.211;
    const nose=truck?.841:spyder?.511:fast?.786:.719;
    const aTop=truck?.513:spyder?.231:fin?.264:.173;
    const cTop=truck?-.772:fin?-.869:-.741;
    const tail=truck?-.837:fin?-1.389:-1.786;
    const topW=truck?.711:fin?.643:.598, btmW=spyder?.652:truck?.807:.757;
    const screen=(back,v,u)=>{
      const edgeWidth=mix(btmW,topW,v)+.025*sine(v*Math.PI);
      const z=mix(back?tail:nose,back?cTop:aTop,v)+(back?truck?-.029:-.134:.117)*(1-u*u);
      const y0=shoulder(z,Math.abs(u)*edgeWidth/width(z));
      return [u*edgeWidth,mix(y0-.017,roof-.039+.019*(1-u*u),v)+.021*sine(Math.PI*v),z];
    };
    for(const back of (spyder?[false]:[false,true])) {
      grid('window',glass,ramp(6,v=>ramp(12,u=>screen(back,v,2*u-1))));
      for(const v of [0,1])outline(ramp(10,t=>screen(back,v===0?.045:1,t*2-1)),.014);
      for(const s of [-1,1]){
        const edge=ramp(5,t=>screen(back,t,s));
        outline(edge,spyder?.018:back?.041:.034,spyder?'alloy':'paint',spyder?silver:0xffffff);
        outline(edge.map(p=>add(p,[0,0,back?-1:1],spyder?.012:.028)),.009);
      }
    }
    if(!spyder) {
      for(const side of [-1,1]){
        const sideAt=(u,v)=>{
          const a=screen(false,v,side),b=screen(true,v,side);
          const p=lerp(a,b,u);
          p[0]+=side*.039*sine(Math.PI*u);
          p[1]+=.028*sine(Math.PI*u)*v;
          return p;
        };
        const rearLine=v=>truck?.898:fast?.618+.274*v:fin?.782+.154*v:.82;
        grid('window',glass,ramp(5,v=>ramp(8,u=>sideAt(u*rearLine(v),v))));
        grid('paint',0xffffff,ramp(6,v=>ramp(4,u=>sideAt(mix(rearLine(v),1,u),v))));
        outline(ramp(5,v=>sideAt(rearLine(v),v)),.021);
        outline(ramp(6,v=>sideAt(mix(fast?.506:.569,.665,v),v)),.021);
        outline(ramp(8,u=>sideAt(u,.037)),.016);
        outline(ramp(8,u=>sideAt(u,1)),.017);
      }
      const roofColor=fin?0xf3e5cf:0xffffff,roofMat=fin?'cabin':'paint';
      const roofPoint=(t,u)=>{
        const p=lerp(screen(true,1,u),screen(false,1,u),t);
        p[1]+=.031*sine(t*Math.PI)+.064*(1-u**4)*(.32+.68*sine(Math.PI*t));
        p[0]+=u*.039*sine(t*Math.PI);return p;
      };
      grid(roofMat,roofColor,ramp(8,t=>ramp(12,u=>roofPoint(t,u*2-1))));
      for(const back of [false,true])grid(roofMat,roofColor,ramp(12,t=>[
        roofPoint(back?0:1,t*2-1),screen(back,1,t*2-1)]));
    }
    // A recessed floor, closed inner doors and a cowl under the windshield.
    // The front of the car points along +Z. Driver's left is local +X.
    const leather=[0x743722,0x99583b,0x643123,0x483028][variant];
    const pad=[0x211c1b,0x123535,0x241e1b,0x272f32][variant],seat=base-.297;
    box('cabin',0x181818,0,seat-.184,-.095,1.492,.063,1.284);
    box('cabin',0x302628,0,seat+.052,-.706,1.49,.484,.041);
    box('cabin',pad,0,base-.103,.44,1.48,.23,.16);
    // Wrap the crash pad around the front edge and up to the glass.
    const topEdge=(x,z)=>base+.055+.017*(1-(x/.75)**2)+.013*(z-.33)+.052*smooth((z-.425)/.188)*hump(x,.52);
    grid('cabin',pad,ramp(24,u=>{
      const x=(2*u-1)*.746;
      return [[.357,.022],[.33,.022],[.317,.031],[.315,.046],[.323,.052],[.34,.055],[.45,.055],[.523,.055],[Math.min(.626,nose+.026),.055],[Math.max(.556,nose+.06-.06*(x/.75)**2),.055]]
       .map(([z,y])=>[x,topEdge(x,z)+y-.055,z])
    }));
    box('cabin',pad,0,base+.039,.458,1.493,.039,.226);
    box('cabin',0x1b1716,0,seat-.089,.501,1.492,.426,.066);
    box('cabin',pad,0,base-.012,-.69,1.479,.069,.119);
    for(const s of [-1,1]){
      const sx=s*.342;
      box('cabin',pad,s*.71,base-.257,-.1,.064,.54,1.241);
      box('cabin',leather,s*.67,base-.176,-.115,.052,.255,1.099);
      box('alloy',silver,s*.643,base-.068,-.12,.012,.009,1.107);
      box('cabin',leather,sx,seat,-.159,.518,.118,.532);
      // Padded front and back shell with rolled outer edges.
      const back=(u,v)=>[sx+u*(.277-.064*v*v),seat+.037+.504*v-.041*u**6,
        -.371-.172*v+.073*u**4+.021*sine(v*Math.PI)];
      grid('cabin',leather,ramp(9,v=>ramp(14,t=>back(2*t-1,v))));
      grid('cabin',pad,ramp(6,v=>ramp(8,t=>add(back(2*t-1,v),[0,0,-1],.064))));
      for(const u of [-1,1])grid('cabin',leather,ramp(6,v=>[back(u,v),add(back(u,v),[0,0,-1],.064)]));
      grid('cabin',leather,ramp(12,t=>[back(2*t-1,1),add(back(2*t-1,1),[0,0,-1],.064)]));
      nearOnly=true;
      for(const j of [-1,1]){
        outline(ramp(7,v=>back(j*.937,v)),.005,'cabin',0xcb936a);
        turned('cabin',leather,[sx+j*.215,seat+.067,-.134],2,[[-.252,0],[-.219,.055],[.174,.044],[.239,0]],8);
      }
      for(let k=-3;k<=3;k++){
        outline(ramp(5,v=>back(k*.173,.09+.814*v)),.0034,'cabin',0x46241b);
        trim([sx+k*.049,seat+.06,-.326],[sx+k*.049,seat+.06,.088],.0032,'cabin',0x46241b);
      }
      box('cabin',pad,s*.618,base-.206,-.096,.08,.044,.43);
      box('alloy',silver,s*.632,base-.119,.105,.025,.024,.135);
      for(let k=0;k<11;k++){
        const x=s*(.389+k*.02);
        box('cabin',0x060709,x,topEdge(x,.44)+.001,.44,.013,.004,.08);
      }
      for(let j=0;j<34;j++){
        const x=s*(.01+j*.021);
        trim([x,topEdge(x,.345)+.001,.345],[x+s*.011,topEdge(x+s*.011,.345)+.001,.345],.0013,'cabin',0xd3a780)
      }
      for(let j=0;j<6;j++)box('cabin',0x0a0908,s*.664,base-.237+j*.022,-.152,.035,.006,.91);
      nearOnly=false;
    }
    const hub=[.338,base-.074,.055],wood=truck?0x352825:fin?0xeee2ca:0x743219;
    const rim=(u,v)=>[hub[0]+(.177+.014*cosine(v))*cosine(u),
      hub[1]+(.177+.014*cosine(v))*sine(u),hub[2]+.057*sine(u)+.014*sine(v)];
    grid('cabin',wood,ramp(48,u=>ramp(8,v=>rim(u*tau,v*tau))));
    trim(hub,[.338,base-.213,.382],.042,'cabin',pad);
    nearOnly=true;
    const dialY=base-.056;
    // Bright horn ring, column stalk and two grippy pedal faces.
    trim([.343,base-.12,.151],[.57,base-.074,.079],.007);
    trim([.529,base-.082,.092],[.587,base-.072,.074],.014,'cabin',dark);
    for(const x of [.237,.391]){
      trim([x,seat+.079,.384],[x,seat-.057,.283],.012,'cabin',dark);
      box('cabin',dark,x,seat-.057,.274,.083,.092,.019);
      for(let j=0;j<4;j++)box('cabin',0x424041,x,seat-.084+j*.018,.263,.068,.006,.005);
    }
    // Instrument bezels, recessed printed faces, and a pair of small warning lamps.
    const plate=(x,y,z,w,h,u,v,du,dv,tint=0xffffff)=>{
      grid('lens',tint,[-1,1].map(j=>[-1,1].map(i=>[x-i*w*.5,y-j*h*.5,z])),
        (_,i,j)=>[u+du*i,v+dv*j]);
    };
    plate(0,dialY,.356,1.317,.151,672,915,346,55,fin?0xb4e5da:0xffffff);
    for(const [i,x] of [.338,.183,.473,.574,.061].entries()){
      const r=i===0?.069:i===1?.062:.042;
      const org=[x,dialY,.351],m=[62,182,302,422,600][i];
      turned('alloy',silver,org,2,[[.008,r+.006],[-.016,r+.006],[-.021,r+.003],[-.021,r]],28);
      turned('cabin',dark,org,2,[[-.021,r],[-.012,r]],28);
      turned('lens',0xffffff,org,2,[[-.013,r],[-.013,0]],32,([px,py])=>[m-(px-x)*57/r,962-(py-dialY)*57/r]);
    }
    for(const s of [-1,1]){
      box('alloy',silver,0,dialY+s*.077,.349,1.332,.006,.014);
      turned('lens',s>0?0xbf3729:0x488463,[.062+s*.017,dialY-.057,.349],2,[[0,.006],[-.004,0]],10);
    }
    // Analog radio and mechanical controls.
    box('alloy',silver,-.123,dialY,.34,.244,.088,.036);
    box('cabin',dark,-.123,dialY,.32,.234,.079,.011);
    plate(-.123,dialY+.012,.313,.157,.031,673,978,345,42);
    for(let i=-2;i<=2;i++)box('alloy',silver,-.123+i*.028,dialY-.021,.308,.022,.013,.019);
    for(const x of [-.222,-.024]){
      turned('alloy',silver,[x,dialY,.309],2,[[-.021,0],[-.021,.016],[.018,.016]],16);
      turned('cabin',dark,[x,dialY,.309],2,[[-.022,.012],[-.022,0]],16);
    }
    box('cabin',pad,-.433,dialY-.004,.347,.32,.095,.016);
    box('alloy',silver,-.433,dialY+.006,.331,.078,.011,.018);
    for(let i=0;i<3;i++){
      const a=i*tau/3+Math.PI/2;
      const spoke=(dist,w,z)=>[hub[0]+dist*sine(a)+w*cosine(a),hub[1]+dist*cosine(a)-w*sine(a),hub[2]+.057*cosine(a)*dist/.177+z];
      quad('alloy',0xb9bab7,spoke(.023,-.027,.003),spoke(.023,.027,.003),spoke(.172,.014,0),spoke(.172,-.014,0));
      for(let j=0;j<3;j++)turned('cabin',dark,spoke(.073+.031*j,0,-.002),2,[[0,.011-.0015*j],[0,0]],10);
    }
    turned('alloy',silver,hub,2,[[-.018,0],[-.018,.038],[-.011,.047],[.016,.047]],24);
    turned('cabin',0x15181b,hub,2,[[-.021,0],[-.021,.034],[-.019,.036]],22);
    turned('lens',0xa91023,hub,2,[[-.023,0],[-.023,.022]],20);
    for(let i=0;i<3;i++){
      const x=.338+(1-i)*.006;
      quad('lens',0xffffff,[x+.004,hub[1]+.008,.031],[x,hub[1]+.008,.031],[x-.004,hub[1]-.008,.031],[x,hub[1]-.008,.031])
    }
    for(let i=0;i<6;i++)turned('alloy',silver,[.338+.039*sine(i*tau/6),hub[1]+.039*cosine(i*tau/6),.036],2,[[-.002,0],[0,.003]],6);
    box('cabin',pad,0,seat-.042,-.036,.171,.222,.707);
    turned('cabin',dark,[0,seat+.07,.086],1,[[0,.065],[.037,.058],[.086,.023]],12);
    trim([0,seat+.132,.086],[0,seat+.23,.025],.009);
    turned('cabin',0xe4d4b5,[0,seat+.239,.025],1,[[-.028,0],[-.019,.027],[0,.034],[.021,.025],[.028,0]],15);
    if(!spyder){
      trim([0,roof-.037,aTop-.026],[0,roof-.102,aTop+.025],.009,'cabin',pad);
      box('cabin',dark,0,roof-.105,aTop+.024,.218,.062,.023);
      box('alloy',0x596672,0,roof-.105,aTop+.011,.207,.049,.004);
    }
    nearOnly=false;
    if(truck) {
      box('cabin',0x603a28,0,1.091,-1.608,1.472,.055,1.461);
      for(let i=-3;i<=3;i++) box('alloy',silver,.194*i,1.121,-1.602,.012,.012,1.42);
      for(let side of [-1,1]) {
        box('paint',0xffffff,side*.772,1.182,-1.603,.12,.304,1.519);
        box('alloy',silver,side*.772,1.342,-1.603,.145,.018,1.529);
      }
      box('paint',0xffffff,0,1.174,-2.321,1.492,.322,.076);
      box('alloy',silver,0,1.249,-2.372,.266,.051,.021);
    }
    return Object.entries(mesh).map(([material,b])=>{
      const geo=new T.BufferGeometry();
      geo.setAttribute('position',new T.Float32BufferAttribute(b.positions,3));
      geo.setAttribute('color',new T.Float32BufferAttribute(b.colors,3));
      if(b.uv)geo.setAttribute('uv',new T.Float32BufferAttribute(b.uv,2));
      geo.setIndex(b.indices); geo.computeVertexNormals();geo.computeBoundingSphere();
      const far=new T.BufferGeometry();
      for(const [key,attr] of Object.entries(geo.attributes))far.setAttribute(key,attr);
      far.setIndex(b.farIndices);
      far.boundingSphere=geo.boundingSphere.clone();
      geo.userData.distanceMesh=far;
      return {material,geo};
    });
  }
  return function car(parent,x,y,z,rotationY=0,variant=0,color=0xa91221){
    const style=((Math.trunc(variant)%4)+4)%4;
    if(!shapes.has(style)) shapes.set(style,makeShape(style));
    if(!finishes.has(color)) finishes.set(color,new T.MeshPhysicalMaterial({side:T.DoubleSide,vertexColors:true,color,metalness:.43,roughness:.228,clearcoat:.96,clearcoatRoughness:.075,envMapIntensity:1.19}));
    const group=new T.Group();
    group.name=['Fastback','Finned coupe','Roadster','Stepside pickup'][style];
    group.position.set(x,y,z);group.rotation.y=rotationY;
    for(const {material,geo} of shapes.get(style)){
      const mesh=new T.Mesh(geo,material==='paint'?finishes.get(color):surfaces[material]);
      mesh.castShadow=material!=='window';mesh.receiveShadow=true;group.add(mesh);
    }
    parent.add(group);
    return group;
  };
}


// Capture the horizontal placement of static displays and vertical lifts after
// batching. The moving pace car is always shown at full detail on a lap.
export function carDetail({T,scene},paceCar){
  const items=[],matrix=new T.Matrix4();
  scene.updateMatrixWorld(true);
  scene.traverse(o=>{
    const near=o.geometry,far=near?.userData.distanceMesh;
    if(!far)return;
    for(let p=o.parent;p;p=p.parent)if(p===paceCar)return;
    const centers=[];
    for(let i=0;i<(o.isInstancedMesh?o.count:1);i++){
      if(o.isInstancedMesh){
        o.getMatrixAt(i,matrix);matrix.premultiply(o.matrixWorld)
      }else matrix.copy(o.matrixWorld);
      centers.push(matrix.elements[12],matrix.elements[14])
    }
    items.push({o,near,far,centers});
  });
  return function selectDetail({x,y,z}){
    for(const {o,near,far,centers} of items){
      const limit=o.geometry===near?24:21;
      let close=false;
      for(let j=0;j<centers.length;j+=2){
        if((x-centers[j])**2+(z-centers[j+1])**2+y*y < limit*limit){close=true;break}
      }
      o.geometry=close?near:far
    }
  }
}
