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
        m.roughness = .46;
        m.needsUpdate = true;
      }
    }),
    blockWalls({T, scene}, onUpdate)
  ]);
}

// Painted concrete block, 1.3 mm to a dot: red and green hold the lean of the surface, blue its tone. It is worked
// out from real sizes by render/bake-surfaces.py. Close to the wall every pore and joint is there. Called once for the
// halls and again when the rest of the campus stands: every painted block wall gets the same paint.
let paint = null;
export function blockWalls({T, scene}, onUpdate = () => {}) {
  if (typeof document === 'undefined' || !document.createElementNS) return Promise.resolve();
  const walls = new Set();
  scene.traverse(o => {
    const m = o.material;
    if (/^(Champion cinderblock|Block wall)/.test(m?.name || '') && !m.userData.painted) {m.userData.painted = true;walls.add(m)}
  });
  paint ||= new Promise(resolve => new T.TextureLoader().load('./mats/block-paint.webp', resolve, undefined, () => resolve(null)));
  return paint.then(tex => {
    if (!tex) return;
    for (const m of walls) {
      const map = tex.clone();
      map.wrapS = map.wrapT = T.RepeatWrapping;map.repeat.set(m.map.repeat.x * 1.6, m.map.repeat.y);map.anisotropy = 8;map.needsUpdate = true;
      m.map = map;m.bumpMap = null;
      // Navy, not royal blue: the paint of the rooms on the ground floor (render/interiors/kit.py).
      m.color.setHex(0x202f4c);m.roughness = .52;m.metalness = 0;
      // reflections.js may have given the material its own steps already: they stay.
      const prior = Object.hasOwn(m,'onBeforeCompile') ? m.onBeforeCompile : null, tag = prior ? m.customProgramCacheKey() : '';
      m.customProgramCacheKey = () => 'painted block ' + tag;
      m.onBeforeCompile = (s,r) => {blockPaint(s);prior?.call(m,s,r)};
      m.needsUpdate = true;
    }
    onUpdate();
  });
}
// Reads the picture as relief and tone. The lean is turned into the wall's own directions from how the picture runs
// across the screen, so one picture serves every wall whichever way it faces.
function blockPaint(s) {
  s.fragmentShader = s.fragmentShader
    .replace('#include <map_fragment>','vec3 paint=texture2D(map,vMapUv).rgb;diffuseColor.rgb*=paint.b*1.28;')
    .replace('#include <roughnessmap_fragment>','vec2 paintLean=paint.rg*2.-1.;float roughnessFactor=clamp(roughness+(.78-paint.b)*1.6+length(paintLean)*1.3,.2,1.);')
    .replace('#include <normal_fragment_maps>',`{
      vec3 px=dFdx(-vViewPosition),py=dFdy(-vViewPosition),c0=cross(py,normal),c1=cross(normal,px);vec2 ux=dFdx(vMapUv),uy=dFdy(vMapUv);
      vec3 t=c0*ux.x+c1*uy.x,b=c0*ux.y+c1*uy.y;float k=inversesqrt(max(dot(t,t),dot(b,b)));vec2 lean=(paint.rg*2.-1.)*.85;
      normal=normalize(t*k*lean.x+b*k*lean.y+normal*sqrt(max(1.-dot(lean,lean),.05)));
    }`);
}
