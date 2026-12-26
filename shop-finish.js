// CC0 source materials, converted to grayscale for painted surfaces:
// Garage Floor — Jenelle van Heerden, https://polyhaven.com/a/garage_floor
// Concrete Block Wall — Charlotte Baglioni, https://polyhaven.com/a/concrete_block_wall
// Retain the generated surfaces until the corresponding local images decode.
export function shopFinish({T, scene}, onUpdate = () => {}) {
  if (typeof document === 'undefined' || !document.createElementNS) return;
  const floors = new Set(), walls = new Map();
  scene.traverse(o => {
    const m = o.material;
    if (m?.name === 'Shop floor') floors.add(m);
    if (m?.name === 'Champion cinderblock' && !walls.has(m)) {
      walls.set(m, [m.map.repeat.x * 1.6, m.map.repeat.y]);
    }
  });
  if (!floors.size && !walls.size) return;
  // Each slab has its own original 0..1 box UV. The shared AO map stays fixed
  // across the full 48 m × 20 m hall while the surface textures repeat.
  const floorAO = hallOcclusion(T);
  const wallAO = wallOcclusion(T);
  for (const m of floors) {
    m.aoMap = floorAO;
    m.aoMapIntensity = .92;
    m.needsUpdate = true;
  }
  for (const m of walls.keys()) {
    m.aoMap = wallAO;
    m.aoMapIntensity = .89;
    m.needsUpdate = true;
  }
  const loader = new T.TextureLoader();
  // Three shares the uploaded image between clones with different UV transforms.
  function tile(source,u,v){
    const map = source.clone();
    map.wrapS = map.wrapT = T.RepeatWrapping;
    map.repeat.set(u,v);
    map.anisotropy = 4;
    map.needsUpdate = true;
    return map;
  }
  function load(name,albedo,apply) {
    return new Promise(resolve => {
      loader.load('./mats/' + name + '.jpg', tex => {
        tex.colorSpace = albedo ? T.SRGBColorSpace : T.NoColorSpace;
        apply(tex);
        resolve(true);
        onUpdate();
      }, undefined, () => resolve(false));
    });
  }
  return Promise.all([
    load('garage-floor',true,tex => {
      for (const m of floors) {
        m.map?.dispose();
        m.map = tile(tex,20,20/2.4);
        m.color.setHex(0xd2d6d9);
        m.metalness = .04;
        m.needsUpdate = true;
      }
    }),
    load('floor-rough',false,tex => {
      for (const m of floors) {
        m.roughnessMap = tile(tex,20,20/2.4);
        m.roughness = .7;
        m.needsUpdate = true;
      }
    }),
    load('painted-block',true,tex => {
      for (const [m,[u,v]] of walls) {
        const original = m.map;
        m.map = tile(tex,u,v);
        if (m.bumpMap === original) m.bumpMap = m.map;
        original.dispose();
        // Navy, not royal blue. The film curve in campus.js deepens colour, so the paint itself is quieter.
        m.color.setHex(0x24375c);
        m.roughness = .75;
        m.metalness = .025;
        m.needsUpdate = true;
      }
    }),
    load('block-height',false,tex => {
      for (const [m,[u,v]] of walls) {
        m.bumpMap = tile(tex,u,v);
        m.bumpScale = .018;
        m.needsUpdate = true;
      }
    })
  ]);
}

function unlitMap(T,width,height,draw) {
  const c = document.createElement('canvas');
  c.width = width;
  c.height = height;
  draw(c.getContext('2d'));
  const map = new T.CanvasTexture(c);
  map.channel = 0;
  map.colorSpace = T.NoColorSpace;
  map.anisotropy = 4;
  return map;
}

function hallOcclusion(T) {
  return unlitMap(T, 960, 400, c => {
    // Top of the image is the back wall. Coordinates below are in garage meters.
    c.scale(20,20);
    c.translate(24,53);
    function shade(axis,stops) {
      const g = c.createLinearGradient(...axis);
      for (const [t,color] of stops) g.addColorStop(t,color);
      c.fillStyle = g;
      c.fillRect(-24,-53,48,20);
    }
    shade([0,-53,0,-33], [
      [0,'#383838'],[.06,'#787878'],[.125,'#bebebe'],[.25,'#eaeaea'],
      [.4,'#d6d6d6'],[.615,'#e5e5e5'],[.78,'#c9c9c9'],[1,'#ffffff']
    ]);
    shade([-24,0,24,0],[
      [0,'#000000cf'],[.014,'#00000044'],[.045,'#00000011'],[.104,'#00000000'],
      [.896,'#00000000'],[.955,'#00000011'],[.986,'#00000044'],[1,'#000000cf']
    ]);
    function spot(x,z,rx,rz,strength,bright=false) {
      c.save();
      c.translate(x,z);c.scale(rx,rz);
      const g = c.createRadialGradient(0,0,0,0,0,1);
      const base = bright ? '255,255,255' : '0,0,0';
      for (const [r,v] of [[0,1],[.29,.89],[.6,.32],[1,0]]) {
        g.addColorStop(r,'rgba('+base+','+strength*v+')');
      }
      c.fillStyle = g;
      c.fillRect(-1,-1,2,2);
      c.restore();
    }
    for (let j=0;j<8;j++) {
      const x = -21 + 6*j;
      spot(x,-50.95,4.1,1.35,.91);
      spot(x,-33.8,3.49,6.44,.75,true);
      spot(x,-44.6,2.91,2.8,.36,true);
      for (const d of [-1,1]) {
        spot(x+d*1.598,-40.5,1.43,1.98,.4);
        spot(x+d*1.598,-40.5,.58,.66,.83);
      }
      spot(x-3,-33.59,1.02,2.17,.85);
      spot(x-3,-34.446,.59,.93,.62);
    }
    // Saw cuts between lanes; the narrow exposed edge catches a little light.
    c.fillStyle = '#0000006b';
    for (let x=-18;x<=18;x+=6) c.fillRect(x-.025,-53,.05,20);
    for (let z=-48;z<=-38;z+=5) c.fillRect(-24,z-.025,48,.05);
    c.fillStyle = '#ffffff51';
    for (let x=-18;x<=18;x+=6) c.fillRect(x+.025,-53,.05,20);
  });
}

function wallOcclusion(T) {
  return unlitMap(T, 4, 128, c => {
    const g = c.createLinearGradient(0,0,0,128);
    for (const [t,col] of [[0,'#5f5f5f'],[.065,'#c0c0c0'],[.19,'#fcfcfc'],
      [.8,'#ffffff'],[.93,'#dadada'],[.98,'#888888'],[1,'#343434']]) g.addColorStop(t,col);
    c.fillStyle = g;c.fillRect(0,0,4,128);
  });
}
