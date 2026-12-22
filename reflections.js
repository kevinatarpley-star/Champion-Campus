// Two 360-degree reflection captures from the actual campus geometry. The probes are
// static. The reflected direction and Fresnel response follow the visitor and the car.
export function reflections({T,scene}, onUpdate, workLight={value:0}) {
  if (!document.createElementNS) return;
  const dark=new T.DataTexture(new Uint8Array([0,0,0,255]),1,1);
  dark.needsUpdate=true;
  const hall={value:dark},salon={value:dark};
  const loader=new T.TextureLoader(), pending=[];
  for(const [name,channel] of [['hall',hall],['salon',salon]]){
    pending.push(new Promise(resolve=>{
      loader.load('./mats/'+name+'-probe.jpg',map=>{
        map.colorSpace=T.SRGBColorSpace;map.wrapS=T.RepeatWrapping;
        map.needsUpdate=true;channel.value=map;onUpdate();resolve();
      },undefined,()=>resolve());
    }));
  }
  const seen=new Set();
  scene.traverse(o=>{
    const m=o.material;
    if(!m?.isMeshStandardMaterial||seen.has(m))return;
    seen.add(m);
    const shiny=m.roughness<=.49 || m.name==='Shop floor'||m.metalness>.47;
    // Standard shading and the physical clearcoat lobe remain intact. Reintroduce
    // local highlights even when a small GPU cannot afford a prefiltered sky map.
    const block=m.name==='Champion cinderblock';
    m.customProgramCacheKey=()=>block?'campus-masonry-2':shiny?'campus-finish-3':'campus-matte-3';
    m.onBeforeCompile=shader=>{
      if(shiny)Object.assign(shader.uniforms,{cuHall:hall,cuSalon:salon});
      shader.uniforms.cuWorkLight=workLight;
      shader.fragmentShader='uniform float cuWorkLight;\n'+(shiny?'uniform sampler2D cuHall;uniform sampler2D cuSalon;\n':'')+
        shader.fragmentShader.replace('#include <opaque_fragment>',`
        vec3 roomP = cameraPosition - (vec4(vViewPosition, 0.0) * viewMatrix).xyz;
        vec3 roomN = inverseTransformDirection(normal, viewMatrix);
        vec2 extent = abs(roomP.xz);
        float along = max(extent.x, extent.y);
        float across = min(extent.x, extent.y);
        float roof = smoothstep(32.45,34.9,along) * (1.0-smoothstep(52.5,53.1,along))
                   * (1.0-smoothstep(23.5,24.3,across)) * (1.0-smoothstep(5.78,6.42,roomP.y));
        float atrium = 1.0-smoothstep(16.2,18.4,length(roomP.xz));
        // Warm pendant pools in each teaching bay and a warm halo in the sunken seating area.
        float bayX = abs(mod(across,6.0)-3.0);
        float row = .5+.5*cos((along-39.76)*1.399);
        float wash = (.42+.58*row)*(.5+.5*cos(bayX*1.047));
        // Classroom floors above the halls share the same warm lamps.
        float upper = smoothstep(32.6,33.3,along) * (1.0-smoothstep(52.5,53.1,along))
                    * (1.0-smoothstep(23.5,24.3,across)) * smoothstep(8.0,8.3,roomP.y) * (1.0-smoothstep(12.25,12.6,roomP.y));
        float dome = exp(-.12*abs(length(roomP.xz)-4.7))*atrium;
        float up = clamp(.66+.46*roomN.y,0.0,1.0);
        outgoingLight *= 1.0-.28*roof-.095*atrium;
        outgoingLight += diffuseColor.rgb*(1.0-metalnessFactor)*up*(
            vec3(.82,.63,.41)*roof*(wash+.15) + vec3(.53,.32,.17)*dome + vec3(.92,.7,.45)*upper);
        ${block?`
        // Light grazing across the navy CMU. Match the 4.49 m fixture spacing
        // and rear workbench task lights without adding 32 real-time lights.
        float rear=smoothstep(51.8,52.6,along);
        float strips=.5+.5*cos((along-39.76)*1.399);
        float work=exp(-.19*bayX*bayX-.68*pow(abs(roomP.y-2.25),2.0));
        float grazing=clamp(.26+.14*roomP.y,.2,.96);
        float bounce=mix(.42+(.29+.48*strips)*grazing,.43+.71*work,rear);
        float contact=smoothstep(0.,.49,roomP.y);
        outgoingLight+=diffuseColor.rgb*vec3(1.2,1.0,.76)*bounce*(.32+.68*contact);
        #ifdef USE_BUMPMAP
          float joint=texture2D(bumpMap,vBumpMapUv).r;
          float groove=smoothstep(.105,.44,joint);
          outgoingLight*=.44+.62*groove;
        #endif
        `:''}
        ${shiny?`
        vec3 eye=normalize(vViewPosition);
        vec3 R=inverseTransformDirection(reflect(-eye,normal),viewMatrix);
        vec3 garageR=R;
        if (extent.x>extent.y) garageR.xz=vec2(R.z,-R.x)*(-sign(roomP.x));
        else if (roomP.z>0.) garageR.xz=-R.xz;
        float nv = clamp(dot(normal,eye),0.0,1.0);
        float edge = pow(1.0-nv, 5.0);
        float surface = 1.0-smoothstep(.13,.76,roughnessFactor);
        float bias = clamp((roughnessFactor-.15)*5.0,0.,3.);
        vec3 localEnv=texture2D(cuHall,equirectUv(vec3(-garageR.z,garageR.y,garageR.x)),bias).rgb;
        vec3 domeEnv=texture2D(cuSalon,equirectUv(vec3(-R.z,R.y,R.x)),bias).rgb;
        vec3 env=mix(domeEnv*(.26+.74*atrium),localEnv,roof);
        vec3 spec=mix(vec3(.046),diffuseColor.rgb,metalnessFactor);
        spec=mix(spec,vec3(1.),edge);
        #ifdef USE_CLEARCOAT
          spec+=vec3(.058+.12*edge);
        #endif
        outgoingLight+=surface*spec*env*(1.08+2.35*env*env);
        `:''}
        if(cuWorkLight>0.0) {
          vec3 toLamp=normalize(vViewPosition);
          float range2=dot(vViewPosition,vViewPosition);
          float lamp=cuWorkLight*smoothstep(.52,.94,toLamp.z)/(range2+.34);
          float nL=max(0.0,dot(normal,toLamp));
          outgoingLight+=vec3(.93,.97,1.)*lamp*nL*(
            diffuseColor.rgb*(1.0-.74*metalnessFactor)+
            vec3(.085+.22*metalnessFactor)*pow(nL,20.0));
        }
        #include <opaque_fragment>`);
    };
    m.needsUpdate=true;
  });
  return Promise.all(pending);
}
