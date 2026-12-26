// Look-around views. One path-traced picture of a tour stop is wrapped around the
// visitor, so the light, shadows and reflections are worked out, not approximated.
// Plain WebGL with one shader: the still tour stays light and needs no engine.
const vertex='attribute vec2 a;varying vec2 p;void main(){p=a;gl_Position=vec4(a,0.,1.);}';
const fragment=`#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
uniform sampler2D map,next;uniform mat3 view,nextView;uniform vec2 lens,nextLens;uniform float into;varying vec2 p;
vec3 look(sampler2D m,mat3 v,vec2 l){vec3 d=normalize(v*vec3(p*l,-1.));
return texture2D(m,vec2(atan(d.x,-d.z)*.15915494+.5,acos(clamp(d.y,-1.,1.))*.31830989)).rgb;}
void main(){vec3 c=look(map,view,lens);if(into>0.)c=mix(c,look(next,nextView,nextLens),into);gl_FragColor=vec4(c,1.);}`;
const fetchPicture=async url=>{const image=new Image();image.decoding='async';image.src=url;await image.decode();return image};
// The picture is 360 by 180 degrees. Its centre is straight ahead at the stop.
// yaw turns to the right and pitch looks up, both in radians. drift is a slow turn in radians a second.
// drawn is called after every frame with a function that says where a direction lies on the screen,
// so the page can lay its arrows on the ground.
export async function lookAround(canvas,url,{yaw=0,pitch=0,drift=0,lost,drawn}={}){
 const image=await fetchPicture(url);
 const gl=canvas.getContext('webgl',{alpha:false,antialias:false,depth:false,stencil:false,powerPreference:'low-power'});
 if(!gl||gl.isContextLost())throw Error('WebGL is unavailable');
 const shader=(type,code)=>{const s=gl.createShader(type);gl.shaderSource(s,code);gl.compileShader(s);return s};
 const program=gl.createProgram();
 gl.attachShader(program,shader(gl.VERTEX_SHADER,vertex));gl.attachShader(program,shader(gl.FRAGMENT_SHADER,fragment));
 gl.bindAttribLocation(program,0,'a');gl.linkProgram(program);
 if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error('The look-around shader did not link');
 gl.useProgram(program);
 const corners=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,corners);
 gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
 gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
 // Fit a picture to what the device can hold. Powers of two let the seam behind the visitor wrap.
 const limit=Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE),4096);
 function hang(image,unit){
   let source=image;
   if(image.naturalWidth>limit||(image.naturalWidth&(image.naturalWidth-1))||image.naturalHeight*2!==image.naturalWidth){
     const size=Math.min(limit,2**Math.round(Math.log2(image.naturalWidth)));
     source=document.createElement('canvas');source.width=size;source.height=size/2;
     source.getContext('2d').drawImage(image,0,0,size,size/2)
   }
   const texture=gl.createTexture();gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,texture);
   gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,source);
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
   gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
   return texture
 }
 // The second place on the graphics chip holds one dark pixel until a next picture comes.
 const blank=gl.createTexture();gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,blank);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,1,1,0,gl.RGB,gl.UNSIGNED_BYTE,new Uint8Array(3));
 let texture=hang(image,0),coming=null;
 const where=k=>gl.getUniformLocation(program,k),uView=where('view'),uLens=where('lens'),uNextView=where('nextView'),uNextLens=where('nextLens'),uInto=where('into');
 gl.uniform1i(where('map'),0);gl.uniform1i(where('next'),1);gl.uniform1f(uInto,0);
 const top=1.45;
 let frame=0,last=performance.now(),moved=0,held=false,aim=null,spinX=0,spinY=0,closed=false,zoom=1;
 // A tall phone screen takes a wider lens so the room does not feel cropped.
 const lensAngle=()=>(canvas.clientWidth<canvas.clientHeight?82:66)*zoom*Math.PI/180;
 function draw(){
   const scale=Math.min(devicePixelRatio||1,2,Math.sqrt(3.2e6/Math.max(1,canvas.clientWidth*canvas.clientHeight)));
   const w=Math.max(1,Math.round(canvas.clientWidth*scale)),h=Math.max(1,Math.round(canvas.clientHeight*scale));
   if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
   gl.viewport(0,0,w,h);
   // A step to the next place: the picture ahead grows while the next one comes through it.
   const k=coming?coming.k:0,near=1-.3*k*k*(3-2*k),t=Math.tan(lensAngle()/2)*near;
   gl.uniform2f(uLens,t*w/h,t);gl.uniformMatrix3fv(uView,false,facing(yaw,pitch));
   if(coming){const n=Math.tan(lensAngle()/2)*(1.16-.16*k*(2-k));gl.uniform2f(uNextLens,n*w/h,n);gl.uniformMatrix3fv(uNextView,false,facing(coming.yaw,coming.pitch));gl.uniform1f(uInto,Math.max(0,Math.min(1,(k-.18)/.64)))}
   gl.drawArrays(gl.TRIANGLES,0,3);
   drawn?.(coming?null:spot)
 }
 function facing(yaw,pitch){const cy=Math.cos(yaw),sy=Math.sin(yaw),cp=Math.cos(pitch),sp=Math.sin(pitch);return [cy,0,sy, -sy*sp,cp,cy*sp, -sy*cp,-sp,cy*cp]}
 // Where a direction lies on the screen, in CSS pixels from the top left. Nothing when it is behind the visitor.
 function spot(turn,tilt){
   const m=facing(yaw,pitch),d=[Math.sin(turn)*Math.cos(tilt),Math.sin(tilt),-Math.cos(turn)*Math.cos(tilt)];
   const x=m[0]*d[0]+m[1]*d[1]+m[2]*d[2],y=m[3]*d[0]+m[4]*d[1]+m[5]*d[2],z=m[6]*d[0]+m[7]*d[1]+m[8]*d[2];
   if(z>-.12)return null;
   const t=Math.tan(lensAngle()/2),W=canvas.clientWidth,H=canvas.clientHeight;
   return [W/2+x/-z/t*H/2,H/2-y/-z/t*H/2]
 }
 function tick(now){
   frame=0;if(closed)return;
   const dt=Math.min(.05,Math.max(0,(now-last)/1000));last=now;
   if(!held){
     // Keep a little momentum after the finger lifts, then settle.
     yaw+=(spinX+drift)*dt;pitch=Math.max(-top,Math.min(top,pitch+spinY*dt));
     const ease=Math.exp(-dt*4.2);spinX*=ease;spinY*=ease;
     if(Math.abs(spinX)+Math.abs(spinY)<.002)spinX=spinY=0
   }
   if(aim){
     // Turn to face the way of a step.
     let off=((aim.yaw-yaw+Math.PI)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-Math.PI;const ease=1-Math.exp(-dt*7);
     yaw+=off*ease;pitch+=(aim.pitch-pitch)*ease;if(Math.abs(off)<.004&&Math.abs(aim.pitch-pitch)<.004)aim=null
   }
   if(coming){
     coming.k=Math.min(1,coming.k+dt/.72);
     if(coming.k===1){
       gl.deleteTexture(texture);texture=coming.texture;gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,texture);
       gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,blank);gl.uniform1f(uInto,0);
       yaw=coming.yaw;pitch=coming.pitch;aim=null;const {done}=coming;coming=null;done()
     }
   }
   draw();
   if(held||drift||spinX||spinY||aim||coming)wake()
 }
 function wake(){if(!frame&&!closed)frame=requestAnimationFrame(tick)}
 function gone(e){e.preventDefault();closed=true;lost?.()}
 addEventListener('resize',wake);
 canvas.addEventListener('webglcontextlost',gone);
 draw();wake();
 return {
   // Drag by a number of screen pixels: the room follows the finger.
   turn(dx,dy){
     const perPixel=lensAngle()/Math.max(1,canvas.clientHeight),now=performance.now(),dt=Math.max(.008,(now-moved)/1000);
     yaw-=dx*perPixel;pitch=Math.max(-top,Math.min(top,pitch+dy*perPixel));
     spinX=-dx*perPixel/dt*.5;spinY=dy*perPixel/dt*.5;moved=now;drift=0;aim=null;wake()
   },
   hold(){held=true;spinX=spinY=0;drift=0;moved=performance.now();wake()},
   release(){held=false;if(performance.now()-moved>90)spinX=spinY=0;last=performance.now();wake()},
   zoom(factor){zoom=Math.max(.55,Math.min(1.2,zoom*factor));drift=0;wake()},
   // Turn to face a direction, softly.
   face(to,tilt){aim={yaw:to,pitch:tilt};drift=spinX=spinY=0;last=performance.now();wake()},
   // Step to another picture. It is fetched first, so the visitor keeps looking around until it is there.
   // pick turns the heading they have by then into the one they arrive with.
   async step(url,pick){
     const image=await fetchPicture(url);if(closed||coming)return false;
     const [to,tilt]=pick(aim?[aim.yaw,aim.pitch]:[yaw,pitch]);drift=spinX=spinY=0;const texture=hang(image,1);
     await new Promise(done=>{coming={texture,yaw:to,pitch:tilt,k:0,done};last=performance.now();wake()});return !closed
   },
   redraw(){wake()},
   get heading(){return [yaw,pitch]},
   close(){
     closed=true;cancelAnimationFrame(frame);removeEventListener('resize',wake);
     canvas.removeEventListener('webglcontextlost',gone);
     if(coming)gl.deleteTexture(coming.texture);gl.deleteTexture(texture);gl.deleteTexture(blank);gl.deleteBuffer(corners);gl.deleteProgram(program)
   }
 }
}
