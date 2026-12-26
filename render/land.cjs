// Lands one lane's work on main while nine other lanes do the same.
//   node render/land.cjs <lane> "<one line saying what changed>" <where>
// <where> is the place Kev should stand to see the change, in the words render/capture.cjs
// takes after "name=": a tour stop (garage), go:x,z,turn,tilt, aerial:turn,tilt,zoom and the
// like, or tour:<stop> for a look-around picture. render/see.cjs lists them. It is kept with
// the landing, and the director's report turns it into a link. Without it the report links to
// the lane's usual place in lanes.json.
// It saves the work, checks that only this lane's files changed, replays the work on top of
// what the other lanes landed, works out the version stamps, runs the tests in Node and in a
// real browser, and publishes. If another lane published first, it goes round again.
// It never force-pushes. If it prints NOT LANDED, nothing was published.
const {spawnSync}=require('child_process'),fs=require('fs'),path=require('path');
const root=path.join(__dirname,'..');process.chdir(root);
const {owns,foreign,config}=require('./lane.cjs'),{wrong,link,HELP}=require('./see.cjs');
const [id,message,place]=process.argv.slice(2),lane=config().lanes.find(l=>l.id===id);
if(!lane||!message){console.error('Usage: node render/land.cjs <lane> "<one line saying what changed>" <where>');process.exit(2)}
const where=place||lane.see||'';
if(where&&wrong(where))stop(wrong(where)+' Nothing was changed. '+HELP);
// Two lines kept with the landing: whose it is, and where Kev can stand to see it.
// CREDIT in the environment adds lines of its own under them (who made the change).
const kept='\n\nLane: '+id+(where?'\nSee: '+where:'')+(process.env.CREDIT?'\n'+process.env.CREDIT.trim():'');
const who=['-c','user.name=Claude','-c','user.email=noreply@anthropic.com'];
function git(...a){
  const r=spawnSync('git',[...who,...a],{encoding:'utf-8',env:{...process.env,GIT_EDITOR:'true'}});
  return {ok:r.status===0,out:((r.stdout||'')+(r.stderr||'')).trim()}
}
const must=(...a)=>{const r=git(...a);if(!r.ok)stop('git '+a.join(' ')+' failed:\n'+r.out);return r.out};
const run=(...a)=>spawnSync(a[0],a.slice(1),{stdio:'inherit'}).status===0;
function stop(why){console.error('NOT LANDED. '+why);process.exit(1)}
const STAMP='Stamp the page files';
must('add','-A');
if(git('diff','--cached','--quiet').ok===false)must('commit','-q','-m',message+kept);
else{
  // Work the lane committed by hand gets the same two lines. Only a commit that is not on main yet is reworded.
  const top=git('log','-1','--format=%B').out.trim();
  if(top&&!/^Lane: /m.test(top)&&!top.startsWith(STAMP)&&git('fetch','-q','origin','main').ok&&git('rev-list','--count','origin/main..HEAD').out!=='0')must('commit','-q','--amend','-m',top+kept)
}
let smoked=false;
for(let attempt=1;attempt<=6;attempt++){
  must('fetch','-q','origin','main');
  if(must('rev-list','--count','origin/main..HEAD')==='0'){console.log('Nothing to land.');process.exit(0)}
  const base=must('merge-base','HEAD','origin/main'),bad=foreign(lane,base);
  if(bad.length)stop('These files belong to another lane: '+bad.join(', ')+'\nPut each one back with: git checkout '+base.slice(0,10)+' -- <file>   then commit and run this again.\nIf the change is needed, write a line starting ASK DIRECTOR: in log/'+id+'.md.');
  // Replay this lane's commits on top of main. A file can only clash on its version stamps,
  // because each file has one owner. Keep this lane's copy of its own files and main's copy of
  // everything else. The stamps are worked out again below. In a rebase, "theirs" is the
  // commit being replayed, which is this lane's own work.
  let r=git('rebase','origin/main');
  for(let guard=0;!r.ok&&guard<60;guard++){
    const clashes=git('diff','--name-only','--diff-filter=U').out.split('\n').filter(Boolean);
    if(!clashes.length&&!/No changes|nothing to commit/i.test(r.out))break;
    for(const f of clashes){
      if(!git('checkout',owns(lane,f)?'--theirs':'--ours','--',f).ok)git('rm','-q','--cached','--',f);
      git('add','--',f)
    }
    r=git('diff','--cached','--quiet').ok?git('rebase','--skip'):git('rebase','--continue')
  }
  if(!r.ok){git('rebase','--abort');stop('The work could not be replayed on main:\n'+r.out)}
  if(!run('node','render/stamp.cjs'))stop('render/stamp.cjs failed.');
  if(!git('diff','--quiet').ok)must('commit','-q','-am',STAMP);
  if(fs.readFileSync('index.html','utf-8')!==fs.readFileSync('campus.html','utf-8'))stop('index.html and campus.html must stay identical.');
  const tested=run('node','render/logic.cjs');
  fs.rmSync('render/verify.mjs',{force:true});
  if(!tested)stop('node render/logic.cjs failed. Fix it and run this again.');
  if(!smoked){if(!run('node','render/smoke.cjs'))stop('The page did not start in a real browser. Fix it and run this again.');smoked=true}
  if(git('push','-q','origin','HEAD:main').ok){
    const short=must('rev-parse','--short=7','HEAD');
    console.log('LANDED '+short+' on main. It publishes by itself in a few minutes.'+(where?'\nWhere Kev will see it: '+link(where,short)+(place?'':'\nNo place was given, so that is this lane\'s usual one. Next time add the place as a third part.'):''));
    process.exit(0)
  }
  console.log('Another lane published first. Going round again ('+attempt+' of 6).')
}
stop('Six tries and main kept moving. Leave the work committed here and say so in your log.');
