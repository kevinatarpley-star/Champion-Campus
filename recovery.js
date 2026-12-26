// Only used after context loss or by the dedicated low-graphics link.
// Keep the real meshes and maps. Compute diffuse falloff and a broad rim
// highlight once per vertex, skipping cascaded material and probe lookups.
export function recoveryMaterials({T,scene},workLight){
 const replacements=new Map();
 scene.traverse(o=>{
   const m=o.material;
   // Ground whose picture is mixed in its own shader (the 4x4 trail) would lose it here, so it stays as it is.
   if(!o.isMesh||!m?.isMeshStandardMaterial||m.userData.whole)return;
   if(!replacements.has(m)){
     const light=new T.MeshBasicMaterial({
       color:m.color,map:m.map,alphaMap:m.alphaMap,alphaTest:m.alphaTest,
       transparent:m.transparent,opacity:m.opacity,side:m.side,
       vertexColors:m.vertexColors,depthWrite:m.depthWrite,
       polygonOffset:m.polygonOffset,polygonOffsetFactor:m.polygonOffsetFactor,
       polygonOffsetUnits:m.polygonOffsetUnits
     });
     light.onBeforeCompile=shader=>{
       shader.uniforms.inspectionLight=workLight;
       shader.uniforms.sheen={value:m.transparent?0:Math.max(0,.61-m.roughness)};
       shader.vertexShader='varying vec2 vShop;uniform float inspectionLight,sheen;\n'+
         shader.vertexShader.replace('#include <project_vertex>',`
         #include <project_vertex>
         vec3 n=normal;
         #ifdef USE_INSTANCING
           mat3 im=mat3(instanceMatrix);
           n=im*(n/max(vec3(.000001),vec3(dot(im[0],im[0]),dot(im[1],im[1]),dot(im[2],im[2]))));
         #endif
         n=normalize(normalMatrix*n);
         vec3 eye=normalize(-mvPosition.xyz);
         n=dot(eye,n)<0.?-n:n;
         vec3 wn=inverseTransformDirection(n,viewMatrix);
         float wash=.68+.39*wn.y+.44*max(0.,dot(wn,vec3(-.7,.59,-.39)));
         float lamp=inspectionLight*max(dot(n,eye),0.)/(.6+dot(mvPosition.xyz,mvPosition.xyz));
         float reflection=abs(dot(reflect(-eye,n),vec3(-.28,.91,.3)));
         vShop=vec2(wash+lamp,sheen*(.72*pow(reflection,14.)+.23*pow(1.-clamp(dot(eye,n),0.,1.),3.)));
       `);
       shader.fragmentShader='varying vec2 vShop;\n'+shader.fragmentShader.replace('#include <opaque_fragment>',`
         outgoingLight=outgoingLight*vShop.x+vec3(.88,.94,1.)*vShop.y;
         #include <opaque_fragment>
       `);
     };
     light.customProgramCacheKey=()=>'recovery-1';
     replacements.set(m,light);
   }
   o.material=replacements.get(m);
 });
}
