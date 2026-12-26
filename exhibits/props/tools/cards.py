# Pictures of the modelled trees for standing cards in the walk: two sides and the top of each kind, lit from all
# round, so a picture holds the colour of the leaves and the shade inside the crown, and no direction of light.
#   python3 exhibits/props/tools/cards.py <the clone> <out folder>     (Blender as a Python module, about two minutes)
# It writes cards.webp and cards.json. Copy both into exhibits/props. studio.js stands the pictures up.
import bpy as b,numpy as np,math,os,sys,json,random,re
from PIL import Image
from mathutils import Vector,Matrix
base,out=sys.argv[1:3];os.makedirs(out,exist_ok=True);S=out+'/';C=256;COLS,ROWS=8,3
src=open(base+'/render/pano.py').read();i=src.index("def picture(path");j=src.index("def from_walk(at):")
b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene;SCAN=base+'/mats/scans';env=lambda k,d:float(os.getenv(k,d))
exec(src[i:j]);pieces_list=json.load(open(base+'/exhibits/props/props.json'))
s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=40;c.use_denoising=False;c.max_bounces=5;c.diffuse_bounces=3;c.transparent_max_bounces=24;c.pixel_filter_type='BLACKMAN_HARRIS'
s.render.film_transparent=True;s.render.resolution_x=s.render.resolution_y=C;s.view_settings.view_transform='Standard'
w=b.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1);w.node_tree.nodes['Background'].inputs[1].default_value=1.
cam=b.data.cameras.new('c');cam.type='ORTHO';o=b.data.objects.new('c',cam);s.collection.objects.link(o);s.camera=o
kinds=['oak','oak-2','ash','pine','pine-2','cherry','dogwood'];atlas=np.zeros((ROWS*C,COLS*C,4),np.float32);info={};cell=0;stood=[]
for name in kinds:
 for q in stood:b.data.objects.remove(q)
 stood=[stand(me,None) for me in finished(name)];co=np.concatenate([np.array([v.co[:] for v in q.data.vertices]) for q in stood]);lo,hi=co.min(0),co.max(0);h=hi[2];wide=2*np.abs(co[:,:2]).max();span=max(h,wide)*1.03;top=wide*1.03;entry=dict(high=round(float(h),3),span=round(float(span),3),top=round(float(top),3),cells=[])
 for view in ('a','b','top'):
  if view=='top':o.location=(0,0,h+30);o.rotation_euler=(0,0,0);cam.ortho_scale=top
  else:
   d=Vector((0,-40,0)) if view=='a' else Vector((40,0,0));o.location=d+Vector((0,0,h/2));o.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();cam.ortho_scale=span
  k=s.render.image_settings;k.file_format='OPEN_EXR';k.color_depth='16';k.color_mode='RGBA';s.render.filepath=S+'card.exr';b.ops.render.render(write_still=True)
  im=b.data.images.load(S+'card.exr',check_existing=False);px=np.empty(C*C*4,np.float32);im.pixels.foreach_get(px);b.data.images.remove(im);px=px.reshape(C,C,4)[::-1]
  y,x=divmod(cell,COLS);atlas[y*C:y*C+C,x*C:x*C+C]=px;entry['cells'].append(cell);cell+=1
 info[name]=entry;print('CARD',name,entry,flush=True)
def blur(m,r):
    for ax in (0,1):
        p=np.pad(m,[(r+1,r) if k==ax else (0,0) for k in range(3)],mode='edge').cumsum(ax);n=m.shape[ax]
        m=(np.take(p,range(2*r+1,2*r+1+n),ax)-np.take(p,range(0,n),ax))/(2*r+1)
    return m
# Leaf colour runs on under the clear part, or every crown gets a pale rim.
a=atlas.astype(np.float64);al=np.clip(a[...,3:],0,1);pre=a[...,:3];fill=np.zeros_like(pre)
for y in range(3):
    for x in range(8):
        p=pre[y*C:y*C+C,x*C:x*C+C];q=al[y*C:y*C+C,x*C:x*C+C];acc=p.copy();w=q.copy()
        for r in (1,3,8,24,70):
            bw,bp=blur(q,r),blur(p,r);need=(w<.05)&(bw>1e-3);acc=np.where(need,bp,acc);w=np.where(need,bw,w)
        fill[y*C:y*C+C,x*C:x*C+C]=acc/np.maximum(w,1e-4)
s=np.where(fill<=.0031308,fill*12.92,1.055*np.clip(fill,0,None)**(1/2.4)-.055).clip(0,1)
im=Image.fromarray((np.concatenate([s,al],-1)*255+.5).astype(np.uint8),'RGBA');im.save(out+'/cards.webp',quality=82,alpha_quality=90,method=6,exact=True);print(im.size,os.path.getsize(out+'/cards.webp')//1024,'KB')
json.dump({'picture':'cards.webp','cols':COLS,'rows':ROWS,'kinds':info,'author':'Daniel Greenheck (tree shapes)','source':'Pictures of the trees in this folder, taken by exhibits/props/tools/cards.py','licence':'MIT'},open(out+'/cards.json','w'),indent=1)
os.remove(S+'card.exr')
