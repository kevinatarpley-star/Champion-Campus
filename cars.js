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
  const surfaces = {
    alloy: standard({metalness: .68, roughness: .23}),
    cabin: standard({roughness: .79}),
    window: standard({metalness: .38, roughness: .12}),
    lamp: new T.MeshBasicMaterial({vertexColors: true, side:T.DoubleSide})
  };
  const silver=0xdfebf0, dark=0x141b21, white=0xf5ede0, glass=0x345364;
  const sine=Math.sin, cosine=Math.cos, tau=2*Math.PI;
  const clamp = x => Math.min(1,Math.max(0,x));
  const mix = (a,b,u) => a+(b-a)*u;
  const lerp = (a,b,u) => a.map((v,i) => mix(v,b[i],u));
  const add = (p,d,t) => p.map((v,i)=>v+d[i]*t);
  function makeShape(variant) {
    const fin = variant===1, spyder = variant===2, truck = variant===3, fast = variant===0;
    const mesh = {};
    // An indexed parametric patch keeps curved body panels smooth while
    // preserving sharp breaks between sheet metal, glass and brightwork.
    function grid(surface, color, rows) {
      let b=mesh[surface]??={positions:[],indices:[],colors:[]};
      let n=rows[0].length, base=b.positions.length/3;
      const c=colorOf(color);
      for(let j=0;j<rows.length;j++) for(let i=0;i<n;i++) {
        b.positions.push(...rows[j][i]); b.colors.push(c.r,c.g,c.b);
        if(i&&j) {
          const k=base+j*n+i;
          b.indices.push(k-n-1,k-n,k,k-n-1,k,k-1);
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
    function turned(m,c,origin,axis,profile,n=12) {
      const a=(axis+1)%3,b=(axis+2)%3;
      grid(m,c,profile.map(([t,r])=>ramp(n,u=>{
        const p=origin.slice();
        p[axis]+=t; p[a]+=r*cosine(u*tau);p[b]+=r*sine(u*tau); return p;
      })));
    }
    function trim(a,b,r=.013,m='alloy',c=silver) {
      const delta=new T.Vector3(...b).sub(new T.Vector3(...a)).normalize();
      const u=new T.Vector3(0,Math.abs(delta.y)>.98?0:1,Math.abs(delta.y)>.98?1:0).cross(delta).normalize();
      const v=delta.clone().cross(u);
      const vecU=u.toArray(),vecV=v.toArray();
      grid(m,c,[a,b].map(point=>ramp(5,t=>add(add(point,vecU,r*cosine(t*tau)),vecV,r*sine(t*tau)))));
    }
    function outline(points,r,m,c) {
      for (let i=1;i<points.length;i++) trim(points[i-1],points[i],r,m,c);
    }
    const half = [2.275,2.34,2.095,2.355][variant];
    const halfWidth = [.945,.966,.883,.956][variant];
    const radius = [.348,.357,.337,.379][variant];
    const rear = [-1.354,-1.407,-1.272,-1.405][variant];
    const front = [1.359,1.401,1.286,1.458][variant];
    const waist= [ .876,.944,.797,1.005 ][variant];
    const belt = z => waist + (fin?.16:fast?.065:truck?.01:.026)*clamp((-z-.5)/(half-.50)) +
       (spyder?.08:.034)*Math.exp(-(((z-front)*1.65)**2)) - (spyder?.12:truck?.038:.075)*clamp((z-front)/(half-front))**2;
    const width = z => halfWidth*(1-(spyder?.225:truck?.085:.065)*clamp((Math.abs(z)-1.53)/(half-1.53))**2
       - (spyder?.11:.022)*Math.exp(-((z*1.46)**2)));
    const wells = radius+.059;
    const zs = [-half,-half+.095,-.71,-.33,.13,.52,half-.10,half];
    for(const cz of [rear,front]) {
      zs.push(cz-wells-.024,cz+wells+.024);
      for(let i=0;i<=12;i++) zs.push(cz-wells*cosine(i*Math.PI/12));
    }
    zs.sort((a,b)=>a-b);
    const hood = (z,x) => belt(z)+.048+.025*(1-Math.abs(x)/width(z))-
       (spyder?.077:truck?.008:fin?.065:.026)*Math.exp(-(((z-front)*1.70)**2))*(1-clamp(Math.abs(x)/width(z))) -
       (fin?.145:.015)*clamp((-z-.5)/(half-.50))*(1-clamp(Math.abs(x)/(width(z)*.9))**4);
    for(const side of [-1,1]){
      const panel=zs.map(z=>{
        let w=side*width(z), top=belt(z);
        const dist=Math.min(Math.abs(z-rear),Math.abs(z-front));
        const low=dist<=wells+.0001 ? radius+Math.sqrt(Math.max(0,wells*wells-dist*dist)) : .224;
        return [[w*.87,low,z],[w*.996,low,z],[w*1.007,mix(low,top,.60),z],[w,top,z],
          [w*.959,top+.04,z],[w*.87,hood(z,w*.87),z],[w*.51,hood(z,w*.51),z],[0,hood(z,0),z]];
      });
      grid('paint',0xffffff,panel.map(p=>p.slice(1,4)));
      grid('paint',0xffffff,panel.map(p=>p.slice(3)));
      grid('cabin',dark,panel.map(p=>p.slice(0,2)));
      for(const z of [rear,front]){
        const lip=ramp(12,t=>[side*(width(z-wells*cosine(t*Math.PI))+.005),
          radius+wells*sine(t*Math.PI),z-wells*cosine(t*Math.PI)]);
        grid(fin?'alloy':'paint',fin?silver:0xffffff,lip.map(([x,y,zz],i)=>
          [[x,y,zz],[x+side*.015,y+.023*sine(i*Math.PI/12),zz-.023*cosine(i*Math.PI/12)]]));
      }
      const lo=rear+wells+.026,hi=front-wells-.026;
      box('alloy',silver,side*(halfWidth-.01),.246,(lo+hi)/2,.025,.034,hi-lo);
      if(fin||truck) {
        grid('alloy',silver,zs.map(z=>[ [side*width(z)*1.010,belt(z)-.076,z],[side*width(z)*1.010,belt(z)-.041,z] ]));
      }
      // Door handle, key barrel and shut lines
      const latch = truck?-.63:spyder?-.61:-.84;
      box('alloy',silver,side*(width(latch)+.026),belt(latch)-.111,latch,.044,.034,.17);
      for(const z of [latch-.15,.65]) {
        if (z < lo) continue;
        trim([side*(width(z)+.006),.286,z],[side*(width(z)+.006),belt(z),z],.005,'cabin',dark);
      }
      const mx=width(.51);
      trim([side*mx*.91,waist+.04,.51],[side*(mx+.077),waist+.162,.493],.014);
      turned('alloy',silver,[side*(mx+.087),waist+.162,.493],2,[[-.021,0],[-.021,.079],[.011,.074],[.052,.012]],9);
      // Tires with sidewall crowns, spun chrome rims, dark inset and lug covers
      for(const cz of [rear,front]) {
        const wx=side*(halfWidth-.114), center=[wx,radius,cz];
        const tire=radius;
        turned('cabin',0x171c20,center,0,[[-.112,.196],[-.108,tire-.036],[-.082,tire],[.082,tire],[.108,tire-.036],[.112,.196]],18);
        const prof=(points)=>points.map(([x,r])=>[x*side,r]);
        if(fin||truck) turned('cabin',0xeee7d4,center,0,prof([[.114,.202],[.113,.288]]),18);
        turned('alloy',silver,center,0,prof([[.103,.21],[.119,.213],[.121,.193],[.101,.177]]),18);
        turned('cabin',dark,center,0,prof([[.098,.181],[.098,0]]),16);
        if(!fin&&!truck) {
          for(let i=0;i<5;i++){
            const spoke=(angle,r) => [wx+side*.115, radius+r*cosine(angle),cz+r*sine(angle)];
            let ang=i*tau/5;
            quad('alloy',silver,spoke(ang-.42,.052),spoke(ang-.155,.186),spoke(ang+.155,.186),spoke(ang+.42,.052));
          }
        }
        turned('alloy',silver,center,0,prof([[.104,fin||truck?.179:.079],[.138,fin||truck?.114:.056],[.145,0]]),12);
        turned('alloy',0x5a646d,center,0,prof([[-.106,.202],[-.106,0]]),12);
      }
    }
    box('cabin',0x151a1c,0,.262,0,halfWidth*1.51,.09,half*1.94);
    for(const dir of [-1,1]){
      const z=half*dir,w=width(z), top=belt(z);
      grid('paint',0xffffff,[-1,-.96,-.87,-.51,0,.51,.87,.96,1].map(p=>
        [[w*p,.228,z],[w*p,Math.abs(p)===1?top:hood(z,w*p),z]]));
      // Wraparound chrome bumpers, badges, license plates and lenses
      box('alloy',silver,0,.42,z+dir*.051,1.95*w,.102,.133);
      box('cabin',dark,0,.42,z+dir*.123,1.77*w,.016,.009);
      box('alloy',silver,0,.375,z+dir*.137,.362,.165,.022);
      box('cabin',0x14202a,0,.375,z+dir*.152,.33,.14,.01);
      for (let side of [-1,1]) {
        const x=w*side;
        box('alloy',silver,x*.922,.42,z-dir*.105,.079,.091,.305);
        if (dir<0) {
          if(fin||spyder) {
            for(let i=0;i<2;i++) {
              const org=[x*(.825-i*.22),fin?.77:.632,z];
              turned('alloy',silver,org,2,[[-.031,.088],[0,.096]],12);
              turned('lamp',0xb31b22,org,2,[[-.063,0],[-.039,.071],[-.031,.088]],12);
            }
          } else {
            for (let i=0;i<(fast?3:1);i++){
              const center=x*(.819-.142*i);
              box('alloy',silver,center,.675,z-.024,.105,.206,.051);
              box('lamp',0xcb1f23,center,.675,z-.052,.084,.187,.021);
            }
          }
          turned('alloy',silver,[side*.55,.211,z],2,[[-.114,.056],[.118,.056]],9);
          turned('cabin',dark,[side*.55,.211,z],2,[[-.117,0],[-.117,.049]],9);
        } else {
          const org=[side*w*.803,truck?.794:fin?.738:.636,z];
          const r=spyder?.106:.125;
          turned('alloy',silver,org,2,[[0,r+.022],[.055,r+.022],[.06,r]],16);
          turned('lamp',0xfff4d5,org,2,[[.056,r],[.091,0]],16);
          box('lamp',0xef9930,side*w*.827,.51,z+.02,.138,.038,.044);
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
      trim([-.408,.868,-half-.009],[0,.729,-half-.014],.018);
      trim([.408,.868,-half-.009],[0,.729,-half-.014],.018);
    }
    if(fast || spyder) {
      turned('alloy',silver,[0,.685,-half-.011],2,[[-.028,0],[-.028,.085],[.011,.084]],14);
      turned('cabin',dark,[0,.685,-half-.011],2,[[-.031,0],[-.031,.068]],14);
    }
    if(fast) {
      for(const side of [-1,1]) {
        const x=side*.31;
        box('paint',0xffffff,x,.963,1.241,.186,.077,.446);
        box('cabin',dark,x,.977,1.465,.165,.029,.014);
      }
    }
    const grilleW=width(half)*1.203;
    const grilleH=truck?.732:fin?.68:.639;
    box('alloy',silver,0,grilleH,half+.011,grilleW+.048,truck?.367:.261,.036);
    box('cabin',0x11151a,0,grilleH,half+.033,grilleW,truck?.329:.229,.029);
    for(let i=-2;i<=2;i++) box('alloy',fast?0x727e88:silver,0,grilleH+i*(truck?.071:.047),half+.052,grilleW,truck?.024:.011,.011);
    turned('alloy',silver,[0,grilleH,half+.05],2,[[.012,0],[.012,.058],[0,.058]],12);
    turned('lamp',0x8c111c,[0,grilleH,half+.05],2,[[.014,0],[.014,.039]],10);
    if(fast||spyder){
      for(let side of [-1,1]){
        // Twin stripes hug the faceted hood rather than crossing through it.
        const bands=zs.filter(z=>z>.57);
        grid('cabin',white,bands.map(z=>[.025,.183].map(u=>
          [u*side,mix(hood(z,0),hood(z,width(z)*.51),u/(width(z)*.51))+.006,z])));
      }
    }
    // Sculpted cabin, with a wraparound screen and bright metal seam work.
    const base=waist+.057, roof=truck?1.71:fin?1.467:fast?1.364:1.291;
    const nose=truck?.87:spyder?.54:.788;
    const aTop=truck?.568:spyder?.276:fin?.322:.213;
    const cTop=truck?-.79:fin?-.899:-.745;
    const tail=truck?-.826:fin?-1.38:-1.746;
    const topW=truck?.762:fin?.718:.659, btmW=spyder?.66:truck?.805:.814;
    const corners=side=>[
      [side*btmW,base-.02,nose],[side*topW,roof-.039,aTop],
      [side*topW,roof-.039,cTop],[side*btmW,belt(tail)+.051,tail]
    ];
    const windowPanel=(a,b,c,d,curve) => {
      grid('window',glass,ramp(3,v=>ramp(8,u=>{
        const p=lerp(lerp(a,b,u),lerp(d,c,u),v);
        p[2]+=curve*sine(u*Math.PI);
        return p;
      })));
      for(const [x,y] of [[a,b],[c,d]]) outline(ramp(6,u=>add(lerp(x,y,u),[0,0,1],curve*sine(u*Math.PI))),.014);
    };
    const left=corners(-1),right=corners(1);
    windowPanel(left[0],right[0],right[1],left[1],.062);
    for(const s of [-1,1]){
      const [a,b,c,d]=corners(s);
      trim(a,b,spyder?.019:.032);
      if(spyder){
        // Deep upholstery, low buckets, wind deflector, dashboard and wheel
        box('cabin',0x29242a,0,base+.009,-.127,1.344,.075,1.441);
        const leather=0x884d2f;
        box('cabin',leather,s*.336,base+.071,-.285,.553,.121,.57);
        let back=[[s*.336-.26,base+.04,-.501],[s*.336+.26,base+.04,-.501],
          [s*.336+.227,base+.312,-.612],[s*.336-.227,base+.312,-.612]];
        quad('cabin',leather,...back);
        outline(back,.025,'cabin',leather);
        trim([s*.336-.131,base+.335,-.604],[s*.336+.131,base+.335,-.604],.071,'cabin',leather);
      } else {
        const rearSeat = lerp(d,a,fast?.315:.15);
        quad('window',glass,a,b,c,rearSeat);
        quad('paint',0xffffff,c,d,rearSeat,lerp(c,rearSeat,.384));
        outline([a,rearSeat,c,b],.015);
        trim(c,d,.033,'paint',0xffffff);
        trim(lerp(b,c,.671),lerp(a,rearSeat,.64),.019,'alloy',silver);
      }
    }
    if(spyder) {
      box('cabin',0x222c33,0,base+.062,.372,1.34,.131,.307);
      const hub=[.316,base+.197,.187];
      turned('cabin',dark,hub,2,[[-.015,.148],[.015,.148],[.015,.123],[-.015,.123],[-.015,.148]],16);
      for(let i=0;i<3;i++) trim(hub,[hub[0]+.14*cosine(i*tau/3),hub[1]+.14*sine(i*tau/3),hub[2]],.011);
    } else {
      windowPanel(left[3],right[3],right[2],left[2],truck?-.012:-.036);
      const roofColor=fin?0xf3e5cf:0xffffff, roofMat=fin?'cabin':'paint';
      const roofPoint=(t,u)=>[(2*u-1)*(topW+.02),
        roof-.026+.063*sine(Math.PI*u)+.03*sine(Math.PI*t),mix(cTop-.055,aTop+.075,t)];
      grid(roofMat,roofColor,ramp(6,t=>ramp(10,u=>roofPoint(t,u))));
      for(const edge of [0,1]){
        const z=edge?aTop:cTop,curve=edge?.062:truck?-.012:-.036;
        grid(roofMat,roofColor,ramp(10,u=>[roofPoint(edge,u),
          [(2*u-1)*topW,roof-.042,z+curve*sine(u*Math.PI)]]));
      }
      for(const u of [0,1]){
        grid(roofMat,roofColor,ramp(6,t=>[roofPoint(t,u),
          [(2*u-1)*topW,roof-.041,mix(cTop,aTop,t)]]));
      }
      for (const side of [-1,1]) {
        const x=(topW+.016)*side;
        trim([x,roof-.028,cTop-.038],[x,roof-.028,aTop+.068],.024);
      }
    }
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
      geo.setIndex(b.indices); geo.computeVertexNormals();geo.computeBoundingSphere();
      return {material,geo};
    });
  }
  return function car(parent,x,y,z,rotationY=0,variant=0,color=0xa91221){
    const style=((Math.trunc(variant)%4)+4)%4;
    if(!shapes.has(style)) shapes.set(style,makeShape(style));
    if(!finishes.has(color)) finishes.set(color,standard({color,metalness:.32,roughness:.205}));
    const group=new T.Group();
    group.name=['Fastback','Finned coupe','Roadster','Stepside pickup'][style];
    group.position.set(x,y,z);group.rotation.y=rotationY;
    for(const {material,geo} of shapes.get(style)){
      const mesh=new T.Mesh(geo,material==='paint'?finishes.get(color):surfaces[material]);
      mesh.castShadow=material!=='lamp';mesh.receiveShadow=true;group.add(mesh);
    }
    parent.add(group);
    return group;
  };
}
