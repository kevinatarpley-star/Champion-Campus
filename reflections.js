// The visitor's work lamp on every surface. What surfaces mirror is in light.js.
export function reflections({T,scene},onUpdate,workLight={value:0}){
  if(!document.createElementNS)return;
  const seen=new Set();
  scene.traverse(o=>{
    const m=o.material;
    if(!m?.isMeshStandardMaterial||seen.has(m))return;
    seen.add(m);
    // A material with a shader of its own (the lawns) keeps it: this one goes on top.
    const own=Object.hasOwn(m,'onBeforeCompile')?m.onBeforeCompile:null,tag=own?' '+m.customProgramCacheKey():'';
    m.customProgramCacheKey=()=>'campus-6'+tag;
    m.onBeforeCompile=(shader,renderer)=>{
      own?.call(m,shader,renderer);
      shader.uniforms.cuWorkLight=workLight;
      shader.fragmentShader='uniform float cuWorkLight;\n'+shader.fragmentShader.replace('#include <opaque_fragment>',`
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
}

// studio.js asks for this until it lands with the new light.
export const indoors=fragment=>fragment;
