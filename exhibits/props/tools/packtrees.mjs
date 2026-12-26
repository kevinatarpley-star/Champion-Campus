import fs from 'fs';import sharp from 'sharp';import {writePack} from './pack.mjs';
const [T,A,out]=process.argv.slice(2),bark=k=>f=>fs.readFileSync(`${A}/bark/${k}_${f}_1k.jpg`),leaf=k=>fs.readFileSync(`${A}/leaves/${k}_color.png`);
// Blossom: the round-leaved twig, its yellow turned to pale pink by how light each leaf is. The twig stays brown.
async function blossom(){
  const {data,info}=await sharp(leaf('aspen')).ensureAlpha().raw().toBuffer({resolveWithObject:true});
  for(let i=0;i<data.length;i+=4){const [r,g,b]=[data[i],data[i+1],data[i+2]],y=(.35*r+.55*g+.1*b)/255,petal=g>b*1.35&&g>70;if(petal){const t=Math.min(1,Math.max(0,(y-.2)/.42));data[i]=196+58*t;data[i+1]=128+104*t;data[i+2]=150+88*t}}
  return sharp(data,{raw:{width:info.width,height:info.height,channels:4}}).png().toBuffer()
}
const info={source:'https://github.com/dgreenheck/ez-tree (shape made with ez-tree 1.1.0)',author:'Daniel Greenheck',licence:'MIT'};
for(const [name,height,b,l,tint] of [['oak',9,'oak','oak'],['oak-2',11,'oak','oak'],['ash',10,'oak','ash'],['pine',14,'pine','pine'],['pine-2',18,'pine','pine'],['cherry',5.4,'oak','blossom'],['bush',1.5,'oak','ash'],['bush-rich',1.5,'oak','ash']]){
  const t=JSON.parse(fs.readFileSync(`${T}/${name}.json`)),k=height/t.hi,s=t.bark||{x:1,y:1};
  const part=(p,m)=>({position:Float32Array.from(p.position,v=>v*k),normal:Float32Array.from(p.normal),index:p.index,...m});
  const B=part(t.b,{uv:Float32Array.from(t.b.uv,(v,i)=>i%2?v/s.y:v*s.x),size:512,color:bark(b)('color'),bumps:bark(b)('normal'),rough:.95,metal:0});
  const n=B.normal;for(let i=0;i<n.length;i+=3){const q=Math.hypot(n[i],n[i+1],n[i+2])||1;n[i]/=q;n[i+1]/=q;n[i+2]/=q}
  const L=part(t.l,{uv:Float32Array.from(t.l.uv),size:1024,color:l==='blossom'?await blossom():leaf(l),cut:.5,both:true,rough:.75,metal:0});
  for(const p of [B,L]){for(let i=1;i<p.uv.length;i+=2)p.uv[i]=1-p.uv[i]}
  await writePack(out,name,[B,L],info)
}
