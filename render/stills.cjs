// Retakes the tour pictures from the live walk: views/<stop>.jpg (1240 x 804) and
// thumbs/<stop>.jpg (248 x 160). Director's tool. Stops that have a look-around view in
// around.js keep their path-traced picture and are skipped.
//   node render/stills.cjs            every stop
//   node render/stills.cjs commons foodtruck   only these
// Environment: PLAYWRIGHT and CHROME override the paths.
const http=require('http'),fs=require('fs'),path=require('path');
const root=path.join(__dirname,'..');
const stops=[...fs.readFileSync(path.join(root,'entry.js'),'utf-8').match(/const stops=\[(.*)\];/)[1].matchAll(/\['(\w+)'/g)].map(m=>m[1]);
const around=[...fs.readFileSync(path.join(root,'around.js'),'utf-8').match(/const around=\{([^}]*)\}/)[1].matchAll(/(\w+):\[/g)].map(m=>m[1]);
const wanted=process.argv.slice(2),list=(wanted.length?wanted:stops).filter(s=>stops.includes(s)&&!around.includes(s));
const types={'.html':'text/html','.js':'text/javascript','.css':'text/css','.jpg':'image/jpeg','.png':'image/png'};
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
  const page=await (await browser.newContext({viewport:{width:1240,height:804}})).newPage();
  await page.goto(base+'/index.html?graphics=full#commons',{waitUntil:'load',timeout:120000});
  await page.click('#walk3d');
  await page.waitForFunction(()=>document.getElementById('entry').hidden&&document.getElementById('load').hidden,null,{timeout:300000});
  await page.addStyleTag({content:'header,#hint,#stick,#location,#actions,#zoom{display:none!important}'});
  for(const stop of list){
    await page.evaluate(async stop=>{
      const src=performance.getEntriesByType('resource').map(r=>r.name).find(n=>/\/campus\.js\?v=\w+$/.test(n));
      // The finished furniture and the trees arrive after the first frame. A picture waits for all of them.
      const m=await import(src);await m.furnished;m.openStop(stop)
    },stop);
    await page.waitForTimeout(stop==='v8'?6000:2600);
    const shot=await page.screenshot({type:'jpeg',quality:86});
    fs.writeFileSync(path.join(root,'views',stop+'.jpg'),shot);
    // The thumbnail is drawn in the page, so no picture tool has to be installed.
    const small=await page.evaluate(async data=>{
      const image=new Image();image.src='data:image/jpeg;base64,'+data;await image.decode();
      const c=document.createElement('canvas');c.width=248;c.height=160;
      const g=c.getContext('2d');g.imageSmoothingQuality='high';g.drawImage(image,0,2,1240,800,0,0,248,160);
      return c.toDataURL('image/jpeg',.8).split(',')[1]
    },shot.toString('base64'));
    fs.writeFileSync(path.join(root,'thumbs',stop+'.jpg'),Buffer.from(small,'base64'));
    console.log(stop,'retaken');
  }
  await browser.close();server.close();
  console.log(list.length+' tour pictures retaken. Skipped look-around stops: '+(around.join(', ')||'none')+'.');
})().catch(e=>{console.error('FAILED',e);try{server.close()}catch(_){}process.exit(1)});
