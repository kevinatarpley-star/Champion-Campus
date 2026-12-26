// Gives every packed piece a lighter twin for when it stands far away: a shorter index list over the same points.
//   node far.mjs <exhibits/props folder>
import fs from 'fs';import path from 'path';import {MeshoptSimplifier} from 'meshoptimizer';
await MeshoptSimplifier.ready;MeshoptSimplifier.useExperimentalFeatures=true;
const dir=process.argv[2],file=path.join(dir,'props.json'),all=JSON.parse(fs.readFileSync(file));
for(const [name,s] of Object.entries(all)){
  let bin=fs.readFileSync(path.join(dir,name+'.bin'));if(s.core)bin=bin.subarray(0,s.core);s.core=bin.length;
  const chunks=[bin];let at=bin.length,before=0,after=0;
  for(const p of s.parts){
    delete p.far;const buf=bin.buffer.slice(bin.byteOffset,bin.byteOffset+bin.length),index=Uint32Array.from(p.wide?new Uint32Array(buf,p.index,p.i):new Uint16Array(buf,p.index,p.i));
    before+=p.i/3;
    const quads=p.cut&&p.i%6===0&&p.v===p.i/6*4&&p.v%8===0;
    if(quads){p.far={leaf:3,grow:1.62};after+=Math.ceil(p.v/8/3)*4;continue}
    const raw=new Int16Array(buf,p.position,p.v*4),pos=new Float32Array(p.v*3);for(let i=0;i<p.v;i++)for(let c=0;c<3;c++)pos[i*3+c]=raw[i*4+c]/32767;
    const tree=s.parts.length===2&&s.parts[1].cut&&s.half>.9,want=Math.max(80,Math.round(p.i/3*(tree?.14:p.cut?.3:.22)))*3;
    let [ix]=MeshoptSimplifier.simplify(index,pos,3,want,tree?.12:.045,['Prune']);
    if(!ix.length)[ix]=MeshoptSimplifier.simplify(index,pos,3,want,.045);
    if(ix.length>p.i*.45)[ix]=MeshoptSimplifier.simplifySloppy(index,pos,3,null,want,.03);
    const out=p.wide?Uint32Array.from(ix):Uint16Array.from(ix),b=Buffer.from(out.buffer,out.byteOffset,out.byteLength);
    p.far={i:ix.length,index:at};chunks.push(b);at+=b.length;if(at%4){chunks.push(Buffer.alloc(4-at%4));at+=4-at%4}
    after+=ix.length/3
  }
  s.far=after;fs.writeFileSync(path.join(dir,name+'.bin'),Buffer.concat(chunks));
  console.log(name.padEnd(13),String(before).padStart(6),'->',String(after).padStart(6),'far', s.parts.map(p=>p.far.leaf?'leaf/3':p.far.i/3).join(' + '))
}
fs.writeFileSync(file,JSON.stringify(all,null,1));
