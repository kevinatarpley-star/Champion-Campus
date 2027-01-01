// A walkable high-bay teaching workshop. It complements the four radial service halls.
// The service road meets the open west-facing vehicle entrance at x=193, z=155.
// The reference is the Champion University workshop comparison concept; individual
// vehicles and diagnostic tools are deliberately omitted until verified source models exist.
export function buildReferenceWorkshop(api) {
  const {T,scene,box,cyl,mat,label,block,plate}=api;
  const root=new T.Group();
  root.name='Reference automotive workshop';
  root.userData.dynamic=true;
  scene.add(root);

  const x0=193,x1=244,z0=119,z1=184,mid=(x0+x1)/2;
  const floor=api.stonework?.(0xa0a3a3)||mat(0xa0a3a3,.79,.03);
  const metal=mat(0x343e44,.54,.62);
  const beam=mat(0x4d2427,.51,.45);
  const roof=mat(0xa9b0b2,.7,.29);
  const pale=mat(0xc2c6c4,.79,.05);
  const navy=api.clad?.(mat(0x10243b,.73,.06))||mat(0x10243b,.73,.06);
  const frame=mat(0x192731,.48,.43);
  const glass=new T.MeshPhysicalMaterial({color:0xb9d1db,roughness:.19,metalness:0,
    transparent:true,opacity:.27,depthWrite:false,side:T.DoubleSide});
  const liftBlue=mat(0x123d76,.43,.36),yellow=mat(0xe0ad10,.57,.21);
  const red=mat(0xa31927,.37,.31),redTrim=mat(0x5c121a,.5,.4);
  const rubber=mat(0x16191c,.89,.05);
  const lamp=new T.MeshBasicMaterial({color:0xfff3dc,toneMapped:false});
  const white=mat(0xe5e8e6,.77,.08);

  // Concrete foundation with formed joints and yellow bay boundaries.
  box(root,mid,-.045,(z0+z1)/2,x1-x0,.09,z1-z0,floor);
  const joint=mat(0x686d70,.95,.02);
  for(let z=z0+8;z<z1;z+=8)box(root,mid,.004,z,x1-x0,.008,.024,joint);
  for(const x of [205,217,229,241])box(root,x,.004,(z0+z1)/2,.024,.008,z1-z0,joint);

  // Steel-frame construction: real depth to columns, wall panels and purlins.
  for(const z of [119,132,145,158,171,184]) {
    for(const x of [193.4,243.6]){
      box(root,x,5.22,z,.39,10.44,.46,beam);
      box(root,x,.16,z,.72,.32,.72,metal);
      block(root,x,z,.72,.72);
    }
    box(root,mid,10.28,z,51,.38,.38,beam);
    for(const x of [199,211,223,235])box(root,x,10.55,z,.24,.34,.38,metal);
  }
  for(const x of [195.2,209,222,241.8])box(root,x,10.73,(z0+z1)/2,.2,.21,z1-z0,metal);
  // The central glazed roof band gives convincing daylight rather than a dark box.
  for(let z=z0+3;z<z1;z+=6){
    box(root,201,10.76,z,16,.18,5.9,roof);
    box(root,232.5,10.76,z,23,.18,5.9,roof);
    box(root,215,10.77,z,12,.035,5.9,glass);
    for(const x of [209,221])box(root,x,10.79,z,.12,.08,5.9,frame);
  }
  for(const x of [195,242])box(root,x,9.4,(z0+z1)/2,.16,.2,65,beam);

  // Navy lower wainscot, light upper cladding, and usable west vehicle portals.
  box(root,243.85,2.15,(z0+z1)/2,.23,4.3,65,navy);
  box(root,243.85,7.34,(z0+z1)/2,.22,6.08,65,pale);
  block(root,243.85,(z0+z1)/2,.25,65);
  for(const z of [129,143,157,171]){
    box(root,243.65,4.28,z,.09,.12,11.7,white);
    box(root,243.7,7.25,z,.11,2.15,11.1,glass);
    for(const k of [-4,0,4])box(root,243.55,7.25,z+k,.13,2.3,.085,frame);
  }
  // North and south gables, with high glazed strips above the painted block.
  for(const z of [119.2,183.8]){
    box(root,mid,2.28,z,51,4.56,.22,navy);
    box(root,mid,6.75,z,51,4.38,.22,pale);
    for(let x=x0+3;x<x1-2;x+=6){
      box(root,x,8.55,z+(z<150?-.14:.14),4.9,2.45,.075,glass);
      for(const k of [-2.5,2.5])box(root,x+k,8.55,z,.1,2.65,.16,frame);
    }
    box(root,mid,4.58,z,51,.13,.3,redTrim);
    block(root,mid,z,51,.25);
  }
  // Open, framed service doors face the access road; bay 3 remains clear for walking.
  for(let i=0;i<5;i++){
    const z=125.5+i*13;
    box(root,193.15,4.3,z,.32,8.6,.37,frame);
    block(root,193.15,z,.35,.5);
  }
  box(root,193.2,8.84,151.5,.32,2.8,65,navy);
  for(const z of [132,145,158,171]){
    // Wide doors are rolled upward, with the track, rollers and header visible.
    box(root,193.02,8.05,z,.23,.22,10.9,metal);
    for(const side of [-1,1])box(root,192.94,4.15,z+side*5.4,.22,8.3,.19,frame);
    for(let k=0;k<3;k++)box(root,193.22,8.55+k*.15,z,.18,.075,10.5,roof);
  }
  label(root,'CHAMPION UNIVERSITY',192.88,9.62,151.5,21.5,1.05,-Math.PI/2);
  box(root,192.86,8.93,151.5,.08,.08,21.7,redTrim);
  plate(root,192.75,9.5,128,1.5,-Math.PI/2);
  label(root,'AUTOMOTIVE TRAINING WORKSHOP',192.7,7.55,155.5,17,.85,-Math.PI/2);

  // Two banks of full-scale teaching bays. No fictional vehicles are placed on lifts.
  function lift(cx,cz){
    for(const s of [-1,1]){
      const x=cx+s*1.72;
      box(root,x,2.13,cz,.4,4.26,.48,liftBlue);
      box(root,x,.1,cz,.76,.2,.82,metal);
      box(root,x,4.3,cz,.67,.34,.66,frame);
      box(root,x+s*.045,1.36,cz+.3,.2,.42,.43,metal);
      // Yellow articulated arms remain lowered and clear of the central walking aisle.
      for(const d of [-1,1]){
        box(root,x-s*.53,.24,cz+d*.83,1.05,.16,.18,yellow);
        box(root,x-s*1.03,.26,cz+d*1.13,.27,.11,.58,yellow);
        cyl(root,x-s*1.17,.38,cz+d*1.42,.18,.18,.16,rubber,20);
      }
      block(root,x,cz,.58,.67);
    }
    box(root,cx,4.47,cz,3.95,.19,.36,liftBlue);
    for(const s of [-1,1]){
      box(root,cx+s*4.15,.035,cz,1.2,.012,8.7,yellow);
      box(root,cx+s*4.15,.035,cz+4.3,.6,.012,.1,white);
    }
  }
  for(const x of [207,228])for(const z of [136,153,170])lift(x,z);

  // Familiar red steel storage, with drawer divisions, pulls and castor frames.
  for(const z of [127.5,142,156.5,171]){
    const x=240.4;
    box(root,x,.92,z,2.4,1.66,4.6,red);
    box(root,x,1.79,z,2.55,.1,4.75,metal);
    for(let n=0;n<5;n++){
      box(root,x-1.218,.42+n*.28,z,.035,.032,4.35,redTrim);
      box(root,x-1.24,.44+n*.28,z,.042,.045,.7,white);
    }
    for(const s of [-1,1])for(const d of [-1,1])
      cyl(root,x+s*.99,.1,z+d*1.94,.12,.12,.18,rubber,12);
    block(root,x,z,2.4,4.6);
  }
  // Workbenches and wall storage are kept uncluttered until real tools are sourced.
  for(const z of [130,174]){
    box(root,238.2,2.47,z,.18,1.14,5.6,metal);
    box(root,238.4,3.03,z,.34,.11,5.7,pale);
  }

  // Steel HVAC main, hangers, longitudinal linear lights and subtle local illumination.
  box(root,216.4,8.65,151.5,1.04,.92,52,roof);
  for(let z=128;z<180;z+=7){
    box(root,216.4,9.42,z,.08,1.5,.08,metal);
    box(root,216.4,8.65,z,1.08,.07,.08,frame);
  }
  for(const x of [202,234])for(const z of [130,145,160,175]){
    box(root,x,9.1,z,.22,.12,7.2,frame);
    box(root,x,9.01,z,.19,.04,6.9,lamp);
    for(const dz of [-3.35,3.35])box(root,x,9.45,z+dz,.04,.72,.06,metal);
  }
  for(const z of [135,153,171]){
    const light=new T.PointLight(0xfff0db,32,24,2);
    light.position.set(mid,8.8,z);
    light.castShadow=false;root.add(light);
  }
  return {root,inside:(x,z)=>x>193&&x<244&&z>119&&z<184,
    view:[215,125,Math.PI,.04],outside:[184,155,-Math.PI/2,.04]};
}
