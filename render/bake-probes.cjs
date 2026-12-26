// Makes the two reflection pictures the floors use: mats/hall-probe.jpg (a training hall, from bay 2)
// and mats/salon-probe.jpg (the lounge under the dome). They are taken from the walk as it stands, so a floor
// never shows something that is no longer in the room. Run it again when a hall, the lounge or the sky changes.
//   python3 -m http.server 8732 --bind 127.0.0.1    in the repository root, then
//   node render/bake-probes.cjs http://127.0.0.1:8732 [outDir]
// While it looks round, the page is given a plain grey picture in place of the old ones, so the old
// reflections do not find their way into the new.
// Middle of the picture is straight ahead at turn 0 (-z), the right half is +x. reflections.js reads it that way.
const fs=require('fs'),path=require('path'),{createCanvas,loadImage}=require('@napi-rs/canvas');
const {chromium}=require(process.env.PLAYWRIGHT||'/opt/npm-tools/node_modules/playwright');
const [base,out=path.join(__dirname,'..','mats')]=process.argv.slice(2);
if(!base){console.error('Usage: node render/bake-probes.cjs <baseUrl> [outDir]');process.exit(2)}
const W=1024,H=512,SIDE=420,FOV=61*Math.PI/180,places={'hall-probe':[-15,-40.5],'salon-probe':[0,5.6]};
const views=[];for(const p of [-1.33,-.82,-.4,0,.4,.82,1.33])for(let i=0;i<10;i++)views.push([i*Math.PI/5,p]);
(async()=>{
  const plain=createCanvas(8,4),k=plain.getContext('2d');k.fillStyle='#50555a';k.fillRect(0,0,8,4);const grey=plain.toBuffer('image/jpeg');
  const browser=await chromium.launch({executablePath:process.env.CHROME||'/usr/bin/google-chrome',headless:true,
    args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-webgl','--no-sandbox','--disable-dev-shm-usage']});
  const page=await (await browser.newContext({viewport:{width:SIDE,height:SIDE}})).newPage();
  await page.route(/-probe\.jpg/,r=>r.fulfill({body:grey,contentType:'image/jpeg'}));
  await page.goto(base+'/index.html?graphics=full#commons',{waitUntil:'load',timeout:120000});
  await page.click('#walk3d');
  await page.waitForFunction(()=>document.getElementById('entry').hidden&&document.getElementById('load').hidden,null,{timeout:300000});
  await page.addStyleTag({content:'header,#hint,#stick,#location,#actions,#zoom{display:none!important}body:before,body:after{display:none!important}'});
  const look=(x,z,yaw,pitch)=>page.evaluate(async a=>{
    const src=performance.getEntriesByType('resource').map(r=>r.name).find(n=>/\/campus\.js\?v=\w+$/.test(n)),m=await import(src);await m.furnished;m.guide.go(...a)
  },[x,z,yaw,pitch]);
  for(const [name,[x,z]] of Object.entries(places)){
    const shots=[];
    await look(x,z,0,0);await page.waitForTimeout(2500);
    for(const [yaw,pitch] of views){
      await look(x,z,yaw,pitch);await page.waitForTimeout(230);
      const img=await loadImage(await page.screenshot({type:'png'})),c=createCanvas(SIDE,SIDE),g=c.getContext('2d');g.drawImage(img,0,0);
      shots.push({px:g.getImageData(0,0,SIDE,SIDE).data,cy:Math.cos(yaw),sy:Math.sin(yaw),cp:Math.cos(pitch),sp:Math.sin(pitch)})
    }
    // Every direction is read from the views that see it, the ones facing it most squarely counting most.
    const canvas=createCanvas(W,H),ctx=canvas.getContext('2d'),im=ctx.createImageData(W,H),f=SIDE/2/Math.tan(FOV/2);
    for(let j=0;j<H;j++)for(let i=0;i<W;i++){
      const a=((i+.5)/W-.5)*2*Math.PI,b=(.5-(j+.5)/H)*Math.PI,dx=Math.sin(a)*Math.cos(b),dy=Math.sin(b),dz=-Math.cos(a)*Math.cos(b);let r=0,g=0,l=0,s=0;
      for(const v of shots){
        // Into the view: undo the turn, then the tilt.
        const x1=dx*v.cy+dz*v.sy,z1=-dx*v.sy+dz*v.cy,y2=dy*v.cp+z1*v.sp,z2=-dy*v.sp+z1*v.cp;if(z2>-.6)continue;
        const u=SIDE/2+x1/-z2*f,w=SIDE/2-y2/-z2*f;if(u<1||w<1||u>SIDE-2||w>SIDE-2)continue;
        const t=Math.max(1e-4,(-z2-.8)/.2)**4,q=(Math.floor(w)*SIDE+Math.floor(u))*4;r+=v.px[q]*t;g+=v.px[q+1]*t;l+=v.px[q+2]*t;s+=t
      }
      const q=(j*W+i)*4;im.data[q]=r/(s||1);im.data[q+1]=g/(s||1);im.data[q+2]=l/(s||1);im.data[q+3]=255;if(!s)im.data[q]=255
    }
    ctx.putImageData(im,0,0);fs.writeFileSync(path.join(out,name+'.jpg'),canvas.toBuffer('image/jpeg',86));console.log(name,'made from',shots.length,'views')
  }
  await browser.close()
})().catch(e=>{console.error(e);process.exit(1)});
