# Measures the light of the photo scene at points in the air: how much falls on a small face that looks each of six ways.
#   node render/export.cjs                                                first, so the scene is the walk as it stands
#   python3 render/bake-light.py <clone> <out folder> 160 80              about half an hour (ONLY=hall: ten minutes)
#   python3 render/bake-pack.py light <out folder> mats/bounce.webp
# A last number between 0 and 1 measures only that share of the points, for a test.
import sys,os,math,time
os.makedirs(sys.argv[2],exist_ok=True)
base,out=sys.argv[1:3];spp_a,spp_b=int(sys.argv[3]),int(sys.argv[4]);share=float(sys.argv[5]) if len(sys.argv)>5 else 1.
src=open(base+'/render/pano.py').read();src=src[:src.index("cam=b.data.cameras.new('Look around')")]
src=src.replace("stop=dict(STOPS[name]);stop={**stop.pop('like',{}),**stop}","stop=dict(STOPS[name]);stop={**stop.pop('like',{}),**stop};stop.update(pendant=40.,strips=14.,lamp=34.)")
os.environ.setdefault('FOREST','70');sys.argv=['pano.py','64','1','commons'];started=time.time()
exec(compile(src.replace("base=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))","base=%r"%base) ,'pano','exec'))
import numpy as np
print('SCENE',round(time.time()-started),'s',flush=True)
# ---- The points. Three sets: in the four halls, over the Commons, and over the rest of the valley.
sets={}
def hall():
 P=[]
 for f,(y0,y1,n) in enumerate(((.15,6.2,7),(8.4,12.1,5),(13.1,16.9,5))):
  for y in np.linspace(y0,y1,n):
   for k in range(4):
    for d in np.linspace(33.1,52.6,21):
     for u in np.linspace(-23.8,23.8,49):
      a=k*math.pi/2;P.append((u*math.cos(a)-d*math.sin(a),y,-u*math.sin(a)-d*math.cos(a),0 if f==2 and k else 1))
 return np.array(P)
A,B=2.13,.2295
def core():
 g=np.arange(-57,58.);Y=-.45+A*(np.exp(B*np.arange(12))-1);yy,zz,xx=np.meshgrid(Y,g,g,indexing='ij');P=np.stack([xx,yy,zz,np.ones_like(xx)],-1).reshape(-1,4)
 e=np.abs(P[:,[0,2]]);hi,lo=e.max(1),e.min(1);north=(P[:,2]<-30);top=np.where(north,17.6,12.6);P[(hi>32.7)&(hi<52.9)&(lo<24.1)&(P[:,1]<top),3]=0;return P
def valley():
 X=np.arange(88)*6.-210;Z=np.arange(106)*6.-130;Y=np.array([.6,2.6,6.,11.,18.,28.]);yy,zz,xx=np.meshgrid(Y,Z,X,indexing='ij');P=np.stack([xx,yy,zz,np.ones_like(xx)],-1).reshape(-1,4)
 P[(np.abs(P[:,0])<52)&(np.abs(P[:,2])<52)&(P[:,1]<20),3]=0;return P
order=[k for k in (('hall',hall()),('core',core()),('valley',valley())) if k[0] in os.getenv('ONLY','hall,core,valley').split(',')];rnd=np.random.default_rng(1);pts=[];idx=[]
for name_,P in order:
 ok=np.flatnonzero(P[:,3]>0);ok=ok if share>=1 else np.sort(rnd.choice(ok,int(len(ok)*share),replace=False));idx.append(ok);pts.append(P[ok,:3]);np.save(out+'/'+name_+'-points.npy',P)
C_=np.concatenate(pts);n=len(C_);print('POINTS',[len(i) for i in idx],n,flush=True)
side=int(math.ceil(math.sqrt(n*6)));q=np.arange(n*6);dirs=np.array([(1,0,0),(-1,0,0),(0,0,1),(0,0,-1),(0,-1,0),(0,1,0)],float)   # walk axes +x -x +y -y +z -z, in Blender: x, -z, y
at=np.stack([C_[:,0],-C_[:,2],C_[:,1]],1).repeat(6,0);N=np.tile(dirs,(n,1));U=np.where(np.abs(N[:,2:3])>.5,np.array([[1.,0,0]]),np.array([[0,0,1.]]));W_=np.cross(N,U)
r=.004;c0=at+N*.003;V=np.stack([c0-U*r-W_*r,c0+U*r-W_*r,c0+W_*r*1.2],1)
flip=np.einsum('ij,ij->i',np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]),N)<0;V[flip]=V[flip][:,::-1]
px_,py_=q%side,q//side;uv=np.stack([np.stack([px_+.02,py_+.02],1),np.stack([px_+.98,py_+.02],1),np.stack([px_+.5,py_+.98],1)],1)/side
me=mesh_of('Probes',V.reshape(-1,3),np.arange(n*18).reshape(-1,3),uv=uv.reshape(-1,2));po=b.data.objects.new('Probes',me);s.collection.objects.link(po)
for k in ('camera','diffuse','glossy','transmission','volume_scatter','shadow'):setattr(po,'visible_'+k,False)
pm=b.data.materials.new('Probe');pm.use_nodes=True;pm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(1,1,1,1);pm.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value=0.
im=b.data.images.new('Light',side,side,float_buffer=True,alpha=False);im.colorspace_settings.name='Non-Color';ti=pm.node_tree.nodes.new('ShaderNodeTexImage');ti.image=im;pm.node_tree.nodes.active=ti;me.materials.append(pm)
for o_ in s.objects:o_.select_set(False)
po.select_set(True);b.context.view_layer.objects.active=po
if not s.camera:
 cam=b.data.cameras.new('c');co_=b.data.objects.new('c',cam);s.collection.objects.link(co_);s.camera=co_
s.render.bake.margin=0;s.render.bake.use_clear=True;c.max_bounces=5;c.diffuse_bounces=4;c.glossy_bounces=1;c.sample_clamp_indirect=8.;c.sample_clamp_direct=0.;c.use_light_tree=True;c.use_denoising=False
def bake(what,spp):
 c.samples=spp;t=time.time();b.ops.object.bake(type='DIFFUSE',pass_filter=what,save_mode='INTERNAL',margin=0,use_clear=True)
 a=np.empty(side*side*4,np.float32);im.pixels.foreach_get(a);print('BAKED',what,spp,'samples in',round(time.time()-t),'s',flush=True);return a.reshape(-1,4)[:n*6,:3].reshape(n,6,3).copy()
bg_=next(k for k in s.world.node_tree.nodes if k.type=='BACKGROUND').inputs[1];sky_on=bg_.default_value
so.hide_render=True;a1=bake({'DIRECT','INDIRECT'},spp_a)                      # Sky and lamps, straight and bounced.
so.hide_render=False;bg_.default_value=0.;a2=bake({'INDIRECT'},spp_b)          # The sun, bounced only. (Lamps count again here: taken off below.)
so.hide_render=True;a3=bake({'INDIRECT'},max(4,spp_b//2)) if share<1 else None
k=0
for (name_,P),ok in zip(order,idx):
 E=np.zeros((2,len(P),6,3),np.float32);E[0,ok]=a1[k:k+len(ok)];E[1,ok]=a2[k:k+len(ok)];np.save(out+'/'+name_+'-light.npy',E);np.save(out+'/'+name_+'-done.npy',ok);k+=len(ok)
if a3 is not None:np.save(out+'/lamps.npy',a3)
print('SUN',sun.energy,tuple(sun.color),'DONE',round(time.time()-started),'s',flush=True)
