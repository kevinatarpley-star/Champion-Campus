// Smoke test in a real browser. Serves the repository itself, opens the tour page,
// checks every tour picture loads, starts Walk in 3D and waits for the first complete
// frame. Fails on any page error, shader error or missing file.
//   node render/smoke.cjs [stop] [picture.png]
// Environment: PLAYWRIGHT and CHROME override the paths. FULL=0 uses the lean renderer.
const http=require('http'),fs=require('fs'),path=require('path');
const root=path.join(__dirname,'..'),stop=process.argv[2]||'commons',shot=process.argv[3];
const types={'.html':'text/html','.js':'text/javascript','.css':'text/css','.jpg':'image/jpeg','.png':'image/png','.bin':'application/octet-stream','.json':'application/json','.svg':'image/svg+xml'};
const server=http.createServer((req,res)=>{
  const name=decodeURIComponent(new URL(req.url,'http://x').pathname),file=path.join(root,name==='/'?'index.html':name);
  if(!file.startsWith(root)||!fs.existsSync(file)||!fs.statSync(file).isFile()){res.writeHead(404);res.end('missing');return}
  res.writeHead(200,{'content-type':types[path.extname(file)]||'application/octet-stream','cache-control':'no-store'});
  fs.createReadStream(file).pipe(res)
});
function playwright(){
  for(const p of [process.env.PLAYWRIGHT,'playwright','/opt/npm-tools/node_modules/playwright'])if(p)try{return require(p)}catch(e){}
  throw new Error('Playwright was not found. Set PLAYWRIGHT to its folder.')
}
(async()=>{
  await new Promise(r=>server.listen(0,'127.0.0.1',r));
  const base='http://127.0.0.1:'+server.address().port;
  const chrome=process.env.CHROME||(fs.existsSync('/usr/bin/google-chrome')?'/usr/bin/google-chrome':undefined);
  const browser=await playwright().chromium.launch({executablePath:chrome,headless:true,
    args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--enable-webgl','--no-sandbox','--disable-dev-shm-usage']});
  const page=await (await browser.newContext({viewport:{width:1240,height:804}})).newPage(),faults=[];
  page.on('pageerror',e=>faults.push('page error: '+String(e.stack||e).slice(0,600)));
  // A file that fails to load is reported once, by address, in the response check below.
  page.on('console',m=>{if(m.type()==='error'&&!/^Failed to load resource|ERR_TUNNEL|ERR_CONNECTION|net::ERR_FAILED/.test(m.text()))faults.push('console error: '+m.text().slice(0,400))});
  page.on('response',r=>{if(r.status()>=400&&r.url().startsWith(base)&&!/favicon/.test(r.url()))faults.push('missing file: '+r.url().slice(base.length))});
  await page.goto(base+'/index.html'+(process.env.FULL==='0'?'?graphics=light':'?graphics=full')+'#'+stop,{waitUntil:'load',timeout:120000});
  await page.waitForTimeout(1500);
  const broken=await page.evaluate(()=>[...document.querySelectorAll('img')].filter(i=>i.complete&&!i.naturalWidth).map(i=>i.getAttribute('src')));
  for(const b of broken)faults.push('picture did not load: '+b);
  const started=Date.now();
  await page.click('#walk3d');
  await page.waitForFunction(()=>document.getElementById('entry').hidden&&document.getElementById('load').hidden,null,{timeout:300000});
  await page.waitForTimeout(2500);
  if(shot)await page.screenshot({path:shot});
  // What one frame costs at each budget stop. lanes.json holds the ceilings that keep phones working.
  const budget=JSON.parse(fs.readFileSync(path.join(root,'lanes.json'),'utf-8')).budget||{},cost={};
  // The furniture and the trees arrive after the first frame. Wait for all of them, or the numbers mean nothing.
  const pieces=await page.evaluate(async()=>{
    const src=performance.getEntriesByType('resource').map(r=>r.name).find(n=>/\/campus\.js\?v=\w+$/.test(n)),m=await import(src),sets=await m.furnished;
    return sets?new Set(sets.map(s=>s.o.name.replace(/ \w+$/,''))).size:0
  });
  if(!pieces)faults.push('no finished piece (exhibits/props) loaded');
  for(const key of Object.keys(budget)){
    cost[key]=await page.evaluate(async key=>{
      const src=performance.getEntriesByType('resource').map(r=>r.name).find(n=>/\/campus\.js\?v=\w+$/.test(n)),m=await import(src);
      m.openStop(key);await new Promise(r=>setTimeout(r,350));return m.guide.info()
    },key);
    for(const what of ['triangles','calls'])if(budget[key][what]&&cost[key][what]>budget[key][what])
      faults.push('over budget at the '+key+' stop: '+cost[key][what]+' '+what+', ceiling '+budget[key][what]+'. Use instancing, texture detail or fewer pieces in your own files.');
  }
  // Pictures on the graphics card add up as a visitor goes round, so they are counted after every stop, from any start.
  const pictures=Object.values(cost).at(-1)?.textures||0,most=Math.max(...Object.values(budget).map(b=>b.textures||0));
  if(pictures>most)faults.push('over budget after all the stops: '+pictures+' textures, ceiling '+most+'. Share one picture between pieces in your own files.');
  // A report link opened in the same tab moves the visitor without loading the page again.
  const linked=await page.evaluate(async()=>{
    const label=()=>document.querySelector('#aerial span').textContent,wait=()=>new Promise(r=>setTimeout(r,500));
    location.hash='#see=aerial:.5,.74,1.2';await wait();const up=label();
    location.hash='#see=go:0,9.68,0,.074';await wait();const down=label();
    return up==='Return to ground'&&down==='Aerial view'&&document.getElementById('entry').hidden
  });
  if(!linked)faults.push('a report link (#see=...) did not move the visitor. entry.js reads the link and see() in campus.js opens the place.');
  console.log('Cost of one frame (triangles / draw calls, with the ceiling): '+Object.keys(cost).map(k=>k+' '+cost[k].triangles+'/'+cost[k].calls+' ('+budget[k].triangles+'/'+budget[k].calls+')').join(', ')+'. Textures after all the stops '+pictures+' ('+most+'). Kinds of finished pieces '+pieces+'.');
  await browser.close();server.close();
  if(faults.length){console.error('SMOKE TEST FAILED\n'+[...new Set(faults)].slice(0,20).join('\n'));process.exit(1)}
  console.log('Smoke test passed: tour pictures load and Walk in 3D drew its first frame in '+Math.round((Date.now()-started)/1000)+' s.');
})().catch(e=>{console.error('SMOKE TEST FAILED',e);try{server.close()}catch(_){}process.exit(1)});
