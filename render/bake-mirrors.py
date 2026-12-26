# What polished surfaces mirror: the traced campus, all the way round, from fifteen places. One session, one scene.
#   python3 render/bake-mirrors.py <clone> <out folder> 72 [names]        about an hour at 40
#   python3 render/bake-pack.py mirrors <out folder> mats/mirrors.webp
import sys,os,math,time,subprocess,glob
os.makedirs(sys.argv[2],exist_ok=True)
base,out,spp_=sys.argv[1:4];only=sys.argv[4].split(',') if len(sys.argv)>4 else None
src=open(base+'/render/pano.py').read();src=src[:src.index("cam=b.data.cameras.new('Look around')")]
src=src.replace("stop=dict(STOPS[name]);stop={**stop.pop('like',{}),**stop}","stop=dict(STOPS[name]);stop={**stop.pop('like',{}),**stop};stop.update(pendant=40.,strips=14.,lamp=34.)")
os.environ.setdefault('FOREST','60');sys.argv=['pano.py','512',spp_,'commons'];os.chdir(base);started=time.time()
exec(compile(src,'pano','exec'))
import numpy as np,OpenEXR
# name: eye (x, y up, z), the way the middle of the picture looks (x, z), and how far round it to leave things out,
# so that what stands there does not mirror itself.
PLACES={'bay':((-15,1.7,-40.5),(0,-1),0),'bench':((-21,1.12,-51.72),(0,-1),0),'class':((-43.5,9.75,0),(-1,0),0),'owner':((3.2,9.6,-42.3),(0,-1),0),'office':((-10,14.3,-41.8),(0,-1),0),
 'lounge':((0,1.2,5.4),(0,-1),0),'truckin':((16.0,1.6,16.0),(0,-1),0),'truckout':((21.3,1.6,21.3),(0,-1),0),'toolwall':((-16.4,1.6,-16.4),(0,-1),0),'electronics':((16.4,1.6,-16.4),(0,-1),0),'rigs':((-15.2,1.6,15.2),(0,-1),0),'pool':((0,1.0,21.5),(0,-1),0),
 'bar':((-10.6,1.4,3.47),(0,-1),0),
 'street':((46,1.9,300),(0,-1),0),'gate':((46,1.9,436),(0,-1),0)}
cam=b.data.cameras.new('Mirror');obj=b.data.objects.new('Mirror',cam);s.collection.objects.link(obj);s.camera=obj
cam.type='PANO';cam.panorama_type='EQUIRECTANGULAR';cam.clip_start=.05;cam.clip_end=12000
W_,H_=1024,512;s.render.resolution_x=W_;s.render.resolution_y=H_;c.samples=int(spp_);c.max_bounces=5;c.diffuse_bounces=3
s.view_layers[0].cycles.denoising_store_passes=True;k=s.render.image_settings;k.media_type='MULTI_LAYER_IMAGE';k.file_format='OPEN_EXR_MULTILAYER';k.color_depth='16';k.exr_codec='ZIP'
tool=os.getenv('OIDN_BIN') or next(iter(glob.glob('/tmp/champion-denoise/*/bin/oidnDenoise')))
def clean(raw):
 with OpenEXR.File(raw,separate_channels=True) as e:
  ch={k:v for part in e.parts for k,v in part.channels.items()};pick=lambda layer,axes:np.stack([np.asarray(ch['ViewLayer.'+layer+'.'+a].pixels,np.float32) for a in axes],-1)
  g,a,n=pick('Combined','RGB'),pick('Denoising Albedo','RGB'),pick('Denoising Normal','XYZ')
 lap=64;t=out+'/tmp-'
 for key,x in (('hdr',g),('alb',a),('nrm',n)):
  x=np.concatenate([x[:,-lap:],x,x[:,:lap]],1)
  with open(t+key+'.pfm','wb') as o:o.write(b'PF\n%d %d\n-1.0\n'%(x.shape[1],x.shape[0]));o.write(x[::-1].astype('<f4').tobytes())
 subprocess.run([tool,'--hdr',t+'hdr.pfm','--alb',t+'alb.pfm','--nrm',t+'nrm.pfm','-o',t+'out.pfm'],check=True,stdout=subprocess.DEVNULL)
 with open(t+'out.pfm','rb') as o:o.readline();w,h=map(int,o.readline().split());o.readline();r=np.frombuffer(o.read(),'<f4').reshape(h,w,3)[::-1,lap:w-lap].copy()
 for f in glob.glob(t+'*.pfm'):os.remove(f)
 return r
boxes=[(o,[o.matrix_world@Vector(v) for v in o.bound_box]) for o in s.objects if o.type=='MESH' and not o.hide_render]
for name_,(eye,ahead,room) in PLACES.items():
 if only and name_ not in only:continue
 t0=time.time();here=pos(*eye);obj.location=here;obj.rotation_euler=Vector((ahead[0],-ahead[1],0)).to_track_quat('-Z','Y').to_euler();away=[]
 if room:
  for o,bb in boxes:
   if all(math.hypot(v.x-here.x,v.y-here.y)<room for v in bb):o.hide_render=True;away.append(o)
 raw=out+'/raw-'+name_
 for f in glob.glob(raw+'*'):os.remove(f)
 s.render.filepath=raw+'.exr';b.ops.render.render(write_still=True);made=glob.glob(raw+'*.exr')[0]
 np.save(out+'/mirror-'+name_+'.npy',np.maximum(clean(made),0).astype(np.float16));os.remove(made)
 for o in away:o.hide_render=False
 print('MIRROR',name_,'left out',len(away),'things',round(time.time()-t0),'s',flush=True)
print('MIRRORS DONE',round(time.time()-started),'s',flush=True)
