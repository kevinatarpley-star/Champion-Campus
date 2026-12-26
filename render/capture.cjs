// Developer check only. Serves nothing itself: start a static server at the
// repository root first, for example `python3 -m http.server 8732`.
// Usage: node render/capture.cjs <baseUrl> <outDir> <width> <height> <scale> name=stop | name=fn:arg,arg ...
//   name=garage                 opens a tour stop through openStop()
//   name=go:-21,0,-1.5708,0.42  calls guide.go(x, z, yaw, pitch) in campus.js
//   name='roof;look:-.64,-.1'   one after the other: a stop, then turned to yaw, pitch
// PHONE=1 shows what Kev sees: his iPhone's size and sharpness, touch, one picture to a file. Width, height and
// scale are then ignored. Judge there first.
// Environment: Q='?graphics=full' keeps shadows and reflections on a software
// renderer, CLEAN=1 hides the interface, PLAYWRIGHT and CHROME override paths.
const {chromium}=require(process.env.PLAYWRIGHT||'playwright');
(async()=>{
  const [base,out,w,h,scale,...shots]=process.argv.slice(2);
  const browser=await chromium.launch({executablePath:process.env.CHROME||undefined,headless:true,
    args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-webgl','--no-sandbox','--disable-dev-shm-usage']});
  const ctx=await browser.newContext(process.env.PHONE==='1'?{viewport:{width:393,height:760},deviceScaleFactor:3,isMobile:true,hasTouch:true}:{viewport:{width:+w,height:+h},deviceScaleFactor:+scale});
  const page=await ctx.newPage(),logs=[];
  page.on('console',m=>{if(m.type()==='error')logs.push('error: '+m.text().slice(0,400))});
  page.on('pageerror',e=>logs.push('pageerror: '+String(e.stack||e).slice(0,700)));
  await page.goto(base+'/index.html'+(process.env.Q||'')+'#commons',{waitUntil:'load',timeout:120000});
  await page.click('#walk3d');
  await page.waitForFunction(()=>document.getElementById('entry').hidden&&document.getElementById('load').hidden,null,{timeout:240000});
  if(process.env.CLEAN==='1')await page.addStyleTag({content:'header,#hint,#stick,#location,#actions,#zoom{display:none!important}'});
  const version=await page.evaluate(()=>[...document.querySelectorAll('link[rel=modulepreload]')].map(l=>l.href).join(' ').match(/campus\.js\?v=\w+/)?.[0]||null);
  for(const shot of shots){
    const [name,what]=shot.split('=');
    await page.evaluate(async what=>{
      const src=performance.getEntriesByType('resource').map(r=>r.name).find(n=>/\/campus\.js\?v=\w+$/.test(n));
      const m=await import(src);await m.furnished;
      for(const step of what.split(';')){
        if(step.includes(':')){const [fn,args]=step.split(':');m.guide[fn](...args.split(',').map(Number))}
        else m.openStop(step)
      }
    },what);
    await page.waitForTimeout(what==='v8'?6000:2600);
    await page.screenshot({path:out+'/'+name+'.png'});
    console.log(name,'ok');
  }
  if(logs.length)console.log('LOGS:\n'+[...new Set(logs)].slice(0,20).join('\n'));
  await browser.close();
})().catch(e=>{console.error('FAILED',e);process.exit(1)});
