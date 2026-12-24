// One file for a lane to start from.
//   node render/lane.cjs <lane>          start of a run: prints STOP, or the brief for this lane
//   node render/lane.cjs check <lane>    are all of this lane's changes inside its own files?
// lanes.json says which lane owns which files. LANES.md says what each lane is for.
const fs=require('fs'),path=require('path'),{execFileSync}=require('child_process');
const root=path.join(__dirname,'..');
const config=()=>JSON.parse(fs.readFileSync(path.join(root,'lanes.json'),'utf-8'));
const git=(...a)=>{try{return execFileSync('git',a,{cwd:root,encoding:'utf-8',stdio:['ignore','pipe','pipe']}).trim()}catch(e){return ''}};
// "plaza*.js" matches plaza.js and plaza-screens.js. "pano/**" matches everything under pano/.
function glob(pattern){
  return new RegExp('^'+pattern.replace(/[.+^${}()|[\]\\]/g,'\\$&').replace(/\*\*/g,'\u0000').replace(/\*/g,'[^/]*').replace(/\u0000/g,'.*')+'$')
}
function owns(lane,file){
  return file==='log/'+lane.id+'.md'||lane.owns.some(p=>glob(p).test(file))
}
// A file that differs from the shared base only in its ?v= stamps was changed by render/stamp.cjs, not by hand.
const plain=text=>text.replace(/\?v=[\w-]+/g,'?v=');
function foreign(lane,base){
  const touched=new Set([...git('diff','--name-only',base,'HEAD').split('\n'),...git('status','--porcelain').split('\n').map(l=>l.slice(3).split(' -> ').pop())].filter(Boolean));
  return [...touched].filter(f=>{
    if(owns(lane,f))return false;
    const was=git('show',base+':'+f),file=path.join(root,f),is=fs.existsSync(file)?fs.readFileSync(file,'utf-8').trim():'';
    return plain(was)!==plain(is)
  })
}
module.exports={owns,foreign,config};
if(require.main===module){
  const args=process.argv.slice(2),checking=args[0]==='check',id=checking?args[1]:args[0],all=config(),lane=all.lanes.find(l=>l.id===id);
  if(!lane){console.error('Lanes: '+all.lanes.map(l=>l.id).join(', ')+'\nUsage: node render/lane.cjs <lane>   or   node render/lane.cjs check <lane>');process.exit(2)}
  if(checking){
    git('fetch','-q','origin','main');
    const base=git('merge-base','HEAD','origin/main')||'origin/main',bad=foreign(lane,base);
    if(bad.length){console.error('These files belong to another lane: '+bad.join(', ')+'\nPut each one back with: git checkout '+base.slice(0,10)+' -- <file>\nIf the change is needed, write a line starting ASK DIRECTOR: in log/'+id+'.md.');process.exit(1)}
    console.log('All changes are inside the '+id+' lane.');process.exit(0)
  }
  if(all.until&&Date.now()>Date.parse(all.until)){
    console.log('STOP. The rounds Kev approved ended at '+all.until+'. Change nothing in the repository. Do the STOP step in your prompt, then end the run.');process.exit(0)
  }
  const tail=(file,n)=>{const p=path.join(root,file);return fs.existsSync(p)?fs.readFileSync(p,'utf-8').trim().split('\n').slice(-n).join('\n'):'(empty)'};
  console.log(['LANE '+id+' · '+lane.name,
    all.until?'Rounds run until '+all.until+'.'+(Date.parse(all.until)-Date.now()<3600000?' LAST ROUND: this is this lane\'s last run before the rounds end.':''):'No end time is set.',
    '','YOUR FILES (change nothing else): log/'+id+'.md, '+lane.owns.join(', '),
    '','READ NEXT: LANES.md, the part "Rules for every lane" and the part "'+lane.name+'".',
    '','YOUR LOG, NEWEST LINES (log/'+id+'.md):',tail('log/'+id+'.md',60),
    '','THE DIRECTOR\'S LOG, NEWEST LINES (log/director.md):',tail('log/director.md',25),
    '','LANDED IN THE LAST THREE HOURS:',git('log','--since=3 hours ago','--format=%h %cr · %s','origin/main')||'(nothing)',
    '','WHEN YOUR WORK IS READY: node render/land.cjs '+id+' "<one line saying what changed>" <where>',
    '<where> is the place Kev should stand to see it, in the words you gave render/capture.cjs: a tour stop, go:x,z,yaw,pitch, aerial:turn,tilt,zoom or tour:<stop>. His report links to it. Send no pictures.'].join('\n'))
}
