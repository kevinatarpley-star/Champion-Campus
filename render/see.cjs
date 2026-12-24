// Links Kev can tap to stand where a change is. Reports carry these links, never pictures.
//   node render/see.cjs <where>            the link for one place
//   node render/see.cjs report [minutes]   what landed lately (70 minutes if not given), lane by lane, each with its link
// <where> uses the words render/capture.cjs takes after "name=", so the picture a lane judged
// and the link Kev opens show the same thing:
//   garage                   a tour stop, opened in the walk
//   go:x,z,turn,tilt         one exact spot in the walk
//   aerial:turn,tilt,zoom    from the air
//   toClass:hall,room   toFloor:n   toBay:n   toGarage:n   ride:lap
//   tour:garage              the stop in the still tour. Use this for a look-around picture.
// see() in campus.js opens these places and entry.js reads them from the link.
const fs=require('fs'),path=require('path'),{execFileSync}=require('child_process');
const root=path.join(__dirname,'..');
const config=()=>JSON.parse(fs.readFileSync(path.join(root,'lanes.json'),'utf-8'));
const stops=()=>[...fs.readFileSync(path.join(root,'entry.js'),'utf-8').match(/const stops=\[(.*)\];/)[1].matchAll(/\['(\w+)'/g)].map(m=>m[1]);
const git=(...a)=>{try{return execFileSync('git',a,{cwd:root,encoding:'utf-8',stdio:['ignore','pipe','pipe']}).trim()}catch(e){return ''}};
const names=['go','aerial','toClass','toFloor','toBay','toGarage','ride'];
const number=/^-?(\d+\.?\d*|\.\d+)$/;
const HELP='Use a tour stop ('+stops().join(', ')+'), tour:<stop> for the still tour or a look-around picture, go:x,z,turn,tilt, aerial:turn,tilt,zoom, toClass:hall,room, toFloor:n, toBay:n, toGarage:n or ride:lap. They are the words render/capture.cjs takes.';
// Nothing when a link can open the place. Otherwise one sentence saying what is wrong with it.
function wrong(where){
  const text=String(where||''),cut=text.indexOf(':');
  if(cut<0)return stops().includes(text)?'':'"'+text+'" is not a tour stop.';
  const name=text.slice(0,cut),rest=text.slice(cut+1);
  if(name==='tour')return stops().includes(rest)?'':'"'+rest+'" is not a tour stop.';
  if(!names.includes(name))return '"'+name+'" is not a place a link can open.';
  const parts=rest.split(','),n=parts.map(Number),whole=(v,low,high)=>Number.isInteger(v)&&v>=low&&v<=high;
  if(parts.some(p=>!number.test(p))||n.some(v=>Math.abs(v)>4000))return '"'+text+'" needs plain numbers after the colon, with commas between them.';
  const fine=name==='go'?n.length>=2&&n.length<=4
    :name==='aerial'?n.length===3&&n[1]>=.15&&n[1]<=1.54&&n[2]>=.21&&n[2]<=1.8
    :name==='toClass'?n.length<=2&&whole(n[0],1,3)&&(n.length===1||whole(n[1],0,3))
    :name==='toFloor'?n.length===1&&whole(n[0],1,3)
    :name==='toBay'?n.length===1&&whole(n[0],1,32)
    :name==='toGarage'?n.length===1&&whole(n[0],0,3)
    :n.length===1&&n[0]>=0&&n[0]<1;
  return fine?'':'"'+text+'" has the wrong numbers: go takes x,z and may add turn,tilt; aerial takes turn, tilt (.15 to 1.54) and zoom (.21 to 1.8); toClass takes a hall 1 to 3 and may add a room 0 to 3; toFloor 1 to 3; toBay 1 to 32; toGarage 0 to 3; ride a lap from 0 up to 1.';
}
// The token changes with every landing, so a tap never shows an older copy of the page.
function link(where,token){
  const site=String(config().site||'').replace(/\/*$/,'/');
  return site+(token?'?p='+token:'')+'#'+(where.startsWith('tour:')?where.slice(5):'see='+where)
}
const newest=()=>{git('fetch','-q','origin','main');return git('rev-parse','--short=7','origin/main')||git('rev-parse','--short=7','HEAD')};
function laneOf(all,body,files){
  const said=/^Lane: (\w+)$/m.exec(body)?.[1];
  if(all.lanes.some(l=>l.id===said))return said;
  const {owns}=require('./lane.cjs');
  const logged=all.lanes.filter(l=>l.id!=='director'&&files.includes('log/'+l.id+'.md'));
  if(logged.length===1)return logged[0].id;
  let best=null,most=0;
  for(const l of all.lanes){const count=files.filter(f=>owns(l,f)).length;if(count>most){most=count;best=l.id}}
  return best
}
function report(minutes){
  const all=config(),token=newest();
  const raw=git('log','--since='+minutes+' minutes ago','--reverse','--format=%H%x1f%s%x1f%b%x1f%cr%x1e','origin/main');
  const landed=new Map();let last='';
  for(const row of raw.split('\x1e').map(r=>r.trim()).filter(Boolean)){
    const [hash,subject,body,when]=row.split('\x1f');
    if(subject==='Stamp the page files')continue;
    const files=git('show','--name-only','--format=',hash).split('\n').filter(Boolean);
    const id=laneOf(all,body||'',files)||'other',place=/^See: (\S+)$/m.exec(body||'')?.[1];
    if(!landed.has(id))landed.set(id,{said:[],place:null});
    const entry=landed.get(id);entry.said.push(subject);
    if(place&&!wrong(place))entry.place=place;
    last=when
  }
  const out=['WHAT LANDED IN THE LAST '+minutes+' MINUTES'+(last?' (the newest landing was '+last+')':'')];
  if(!landed.size)out.push('','Nothing landed. Send Kev nothing.');
  for(const lane of [...all.lanes,{id:'other',name:'Not from a lane'}]){
    const entry=landed.get(lane.id);if(!entry)continue;
    const place=entry.place||lane.see;
    out.push('',lane.name,...entry.said.map(s=>'  - '+s),place?'  link: '+link(place,token)+(entry.place?'':'   (the lane named no place, so this is its usual one)'):'  (no link: nothing here to look at)')
  }
  if(landed.size)out.push('','THE WHOLE CAMPUS: '+link('tour:campus',token).replace(/#.*$/,''),
    '','Each line of the report to Kev ends with that lane\'s link, written [See it](link). Send no pictures.',
    'A landing takes a few minutes to publish. If the newest one is under five minutes old, tell Kev it may need a few minutes to show.');
  return out.join('\n')
}
module.exports={wrong,link,newest,names,HELP};
if(require.main===module){
  const [what,more]=process.argv.slice(2);
  if(!what){console.error('Usage: node render/see.cjs <where>   or   node render/see.cjs report [minutes]\n'+HELP);process.exit(2)}
  if(what==='report'){console.log(report(Math.max(1,Math.round(+more)||70)));process.exit(0)}
  const fault=wrong(what);
  if(fault){console.error(fault+' '+HELP);process.exit(1)}
  console.log(link(what,newest()))
}
