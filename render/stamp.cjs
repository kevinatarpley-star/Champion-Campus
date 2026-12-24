// Version stamps. Every page file that loads another (./name.js?v=..., ./name.css?v=...)
// gets a stamp worked out from the contents of the file it points to. Nobody types a
// version number by hand: change a file, run this, and every reference to it follows.
// A visitor's browser then never mixes an old file with a new one.
//
//   node render/stamp.cjs           rewrite the stamps
//   node render/stamp.cjs --check   change nothing; exit 1 if a stamp is out of date
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const root=path.join(__dirname,'..'),check=process.argv.includes('--check');
// three.module.js never changes and must have one address everywhere, so it carries no stamp.
// workshop.html is an older page that is left alone.
const skip=new Set(['three.module.js','workshop.html']);
const files=fs.readdirSync(root).filter(f=>/\.(js|html|css)$/.test(f)&&!skip.has(f)&&fs.statSync(path.join(root,f)).isFile());
const stampable=new Set(files.filter(f=>!f.endsWith('.html')));
const text=Object.fromEntries(files.map(f=>[f,fs.readFileSync(path.join(root,f),'utf-8')]));
const before={...text};
const hash=f=>crypto.createHash('sha1').update(text[f]).digest('hex').slice(0,8);
// 'name.js', "./name.js?v=12", `./name.css?v=ab12cd34` inside quotes.
const reference=/(["'`])(\.\/)?([\w.-]+\.(?:js|css))(\?v=[\w-]+)?\1/g;
let pass=0;
for(;;){
  if(++pass>12)throw new Error('Stamps do not settle. Two page files load each other.');
  const now=Object.fromEntries([...stampable].map(f=>[f,hash(f)]));
  let moved=false;
  for(const f of files){
    if(f.endsWith('.css'))continue;
    const next=text[f].replace(reference,(all,quote,dot,name)=>stampable.has(name)?quote+(dot||'')+name+'?v='+now[name]+quote:all);
    if(next!==text[f]){text[f]=next;moved=true}
  }
  if(!moved)break
}
const changed=files.filter(f=>text[f]!==before[f]);
if(check){
  if(changed.length){console.error('Stamps are out of date in: '+changed.join(', ')+'. Run node render/stamp.cjs');process.exit(1)}
  console.log('Stamps are current.');
}else{
  for(const f of changed)fs.writeFileSync(path.join(root,f),text[f]);
  console.log(changed.length?'Stamped: '+changed.join(', '):'Stamps are current.');
}
