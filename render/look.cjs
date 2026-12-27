// Developer check only. Start a static server at the repository root first,
// for example `python3 -m http.server 8732`.
// Usage: node render/look.cjs <baseUrl> <outDir> <width> <height> <scale> [stop] [touch 0|1]
// Opens a tour stop on the entry page, waits for its look-around view, drags, presses the
// keys, leaves for the next stop and comes back. Saves a picture at each step.
// Environment: CLEAN=1 also saves the view without the interface (the source of the stop's
// still in views/), REDUCED=1 asks for reduced motion so the view holds its first heading,
// TAG names the pictures, PLAYWRIGHT and CHROME override paths. ARROW="Boulevard" BACK="Main entrance" first takes the
// arrow with that name to a standing place, saves a picture there, and comes back by the arrow named in BACK. Several
// arrows one after the other: ARROW="Boulevard>Roundabout" BACK="Boulevard>Main entrance".
const {chromium}=require(process.env.PLAYWRIGHT||'playwright');
(async()=>{
  const [base,out,w,h,scale,stop='advisor',touch='0']=process.argv.slice(2);
  const browser=await chromium.launch({executablePath:process.env.CHROME||undefined,headless:true,
    args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-webgl','--no-sandbox','--disable-dev-shm-usage']});
  const ctx=await browser.newContext({viewport:{width:+w,height:+h},deviceScaleFactor:+scale,hasTouch:touch==='1',isMobile:touch==='1',reducedMotion:process.env.REDUCED?'reduce':'no-preference'});
  const page=await ctx.newPage(),logs=[];
  page.on('console',m=>{if(m.type()==='error')logs.push('error: '+m.text().slice(0,400))});
  page.on('pageerror',e=>logs.push('pageerror: '+String(e.stack||e).slice(0,700)));
  page.on('requestfailed',r=>logs.push('failed: '+r.url()));
  await page.goto(base+'/index.html#'+stop,{waitUntil:'load',timeout:120000});
  const t0=Date.now();
  await page.waitForFunction(()=>document.getElementById('entry').classList.contains('around'),null,{timeout:120000});
  console.log('view ready after',Date.now()-t0,'ms; eyebrow:',await page.textContent('#tourKind'),'; hint hidden:',await page.evaluate(()=>document.getElementById('lookHint').hidden));
  await page.waitForTimeout(1200);
  const tag=process.env.TAG||(w+'x'+h);
  await page.screenshot({path:out+'/'+tag+'-1-open.png'});
  if(process.env.CLEAN==='1'){
    const style=await page.addStyleTag({content:'#entry:before,.introline,.tourbar,#lookHint{display:none!important}'});
    await page.waitForTimeout(300);await page.screenshot({path:out+'/'+tag+'-clean.png'});await style.evaluate(n=>n.remove());
  }
  if(process.env.ARROW){
    // A standing place between two stops has no link of its own: a visitor comes to it by an arrow on the ground.
    const ways=()=>page.evaluate(()=>[...document.querySelectorAll('#ways button')].map(b=>b.textContent.trim()+(b.hidden?' (off screen)':'')).join(' ; '));
    const take=async name=>{
      const on=n=>[...document.querySelectorAll('#ways button')].some(b=>b.textContent.trim()===n&&!b.hidden),t=Date.now();
      for(let i=0;i<60&&!await page.evaluate(on,name);i++){if(i>12)await page.keyboard.press('d');await page.waitForTimeout(350)}
      console.log('arrow "'+name+'" on screen after',Date.now()-t,'ms');
      await page.evaluate(n=>[...document.querySelectorAll('#ways button')].find(b=>b.textContent.trim()===n).click(),name);
      await page.waitForFunction(n=>document.getElementById('stopName').textContent===n,name,{timeout:60000});await page.waitForTimeout(2500);
      console.log('arrived at',await page.textContent('#stopName'),'; ways on from here:',await ways())
    };
    console.log('ways at first sight:',await ways());
    let n=0;for(const name of process.env.ARROW.split('>')){await take(name.trim());await page.screenshot({path:out+'/'+tag+'-arrow'+(n++?n:'')+'.png'})}
    if(process.env.BACK)for(const name of process.env.BACK.split('>'))await take(name.trim())
  }
  // Drag across the middle of the screen: the room should follow the pointer.
  const y=Math.round(h*.45);
  await page.mouse.move(w*.7,y);await page.mouse.down();
  for(let i=1;i<=12;i++){await page.mouse.move(w*.7-i*w*.045,y+i*2);await page.waitForTimeout(16)}
  await page.waitForTimeout(250);await page.mouse.up();
  await page.waitForTimeout(1500);
  await page.screenshot({path:out+'/'+tag+'-2-dragged.png'});
  console.log('hint hidden after drag:',await page.evaluate(()=>document.getElementById('lookHint').hidden));
  // Keys, then the next stop: the view must close and the still return.
  await page.keyboard.press('d');await page.keyboard.press('d');await page.keyboard.press('w');await page.waitForTimeout(900);
  await page.screenshot({path:out+'/'+tag+'-3-keys.png'});
  await page.click('#next');await page.waitForTimeout(900);
  console.log('after next: around?',await page.evaluate(()=>document.getElementById('entry').classList.contains('around')),'eyebrow:',await page.textContent('#tourKind'),'title:',await page.textContent('#stopName'));
  await page.screenshot({path:out+'/'+tag+'-4-next.png'});
  await page.click('#prev');
  await page.waitForFunction(()=>document.getElementById('entry').classList.contains('around'),null,{timeout:60000});
  console.log('back on the stop: view reopened');
  if(logs.length)console.log('LOGS:\n'+[...new Set(logs)].slice(0,20).join('\n'));
  await browser.close();
})().catch(e=>{console.error('FAILED',e);process.exit(1)});
