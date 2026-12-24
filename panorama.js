// Look-around views. One path-traced picture of a tour stop is wrapped around the
// visitor, so the light, shadows and reflections are worked out, not approximated.
// Plain WebGL with one shader: the still tour stays light and needs no engine.
const vertex='attribute vec2 a;varying vec2 p;void main(){p=a;gl_Position=vec4(a,0.,1.);}';
const fragment=`#ifdef GL_FRAGMENT_PRECISION_HIGH
precision highp float;
#else
precision mediump float;
#endif
uniform sampler2D map;uniform mat3 view;uniform vec2 lens;varying vec2 p;
void main(){vec3 d=normalize(view*vec3(p*lens,-1.));
gl_FragColor=texture2D(map,vec2(atan(d.x,-d.z)*.15915494+.5,acos(clamp(d.y,-1.,1.))*.31830989));}`;
// The picture is 360 by 180 degrees. Its centre is straight ahead at the stop.
// yaw turns to the right and pitch looks up, both in radians. drift is a slow turn in radians a second.
export async function lookAround(canvas,url,{yaw=0,pitch=0,drift=0,lost}={}){
 const image=new Image();image.decoding='async';image.src=url;await image.decode();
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
 const texture=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,texture);
 // Fit the picture to what the device can hold. Powers of two let the seam behind the visitor wrap.
 const limit=Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE),4096);
 let source=image;
 if(image.naturalWidth>limit||(image.naturalWidth&(image.naturalWidth-1))||image.naturalHeight*2!==image.naturalWidth){
   const size=Math.min(limit,2**Math.round(Math.log2(image.naturalWidth)));
   source=document.createElement('canvas');source.width=size;source.height=size/2;
   source.getContext('2d').drawImage(image,0,0,size,size/2)
 }
 gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,source);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.REPEAT);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
 const uView=gl.getUniformLocation(program,'view'),uLens=gl.getUniformLocation(program,'lens');
 const top=1.45;
 let frame=0,last=performance.now(),moved=0,held=false,spinX=0,spinY=0,closed=false,zoom=1;
 // A tall phone screen takes a wider lens so the room does not feel cropped.
 const lensAngle=()=>(canvas.clientWidth<canvas.clientHeight?82:66)*zoom*Math.PI/180;
 function draw(){
   const scale=Math.min(devicePixelRatio||1,2,Math.sqrt(3.2e6/Math.max(1,canvas.clientWidth*canvas.clientHeight)));
   const w=Math.max(1,Math.round(canvas.clientWidth*scale)),h=Math.max(1,Math.round(canvas.clientHeight*scale));
   if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
   gl.viewport(0,0,w,h);
   const t=Math.tan(lensAngle()/2),cy=Math.cos(yaw),sy=Math.sin(yaw),cp=Math.cos(pitch),sp=Math.sin(pitch);
   gl.uniform2f(uLens,t*w/h,t);
   gl.uniformMatrix3fv(uView,false,[cy,0,sy, -sy*sp,cp,cy*sp, -sy*cp,-sp,cy*cp]);
   gl.drawArrays(gl.TRIANGLES,0,3)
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
   draw();
   if(held||drift||spinX||spinY)wake()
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
     spinX=-dx*perPixel/dt*.5;spinY=dy*perPixel/dt*.5;moved=now;drift=0;wake()
   },
   hold(){held=true;spinX=spinY=0;drift=0;moved=performance.now();wake()},
   release(){held=false;if(performance.now()-moved>90)spinX=spinY=0;last=performance.now();wake()},
   zoom(factor){zoom=Math.max(.55,Math.min(1.2,zoom*factor));drift=0;wake()},
   get heading(){return [yaw,pitch]},
   close(){
     closed=true;cancelAnimationFrame(frame);removeEventListener('resize',wake);
     canvas.removeEventListener('webglcontextlost',gone);
     gl.deleteTexture(texture);gl.deleteBuffer(corners);gl.deleteProgram(program)
   }
 }
}
