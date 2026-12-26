"""Quick look: python3 look.py <scene> <out.jpg> <w> <h> <spp> ex,ey,ez tx,ty,tz <lens mm> [exposure]"""
import sys;from kit import *
import importlib
def setup(spp,w,h,ex=0):
    s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True;c.denoiser='OPENIMAGEDENOISE'
    c.max_bounces=9;c.diffuse_bounces=5;c.glossy_bounces=4;c.transparent_max_bounces=16;c.transmission_bounces=2;c.sample_clamp_indirect=6;c.caustics_reflective=False;c.caustics_refractive=False;c.blur_glossy=.5
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s['ex']=ex
    s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_depth='16';s.render.threads_mode='FIXED';s.render.threads=int(__import__('os').getenv('T','4'));s.render.use_persistent_data=True;return s
def tone(a,ex=0):
    """The walk's own film curve (ACES as in three.js, exposure 1.04), so a picture and the walk match."""
    import numpy as np
    a=a*(1.04/.6*2**ex);I=np.array([[.59719,.35458,.04823],[.07600,.90834,.01566],[.02840,.13383,.83777]],np.float32);O=np.array([[1.60475,-.53108,-.07367],[-.10208,1.10813,-.00605],[-.00327,-.07276,1.07602]],np.float32)
    v=a@I.T;v=(v*(v+.0245786)-.000090537)/(v*(.983729*v+.4329510)+.238081);v=np.clip(v@O.T,0,1);return np.where(v<.0031308,v*12.92,1.055*np.maximum(v,1e-6)**(1/2.4)-.055)
def read(path):
    import numpy as np
    im=bpy.data.images.load(path);w,h=im.size;a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);bpy.data.images.remove(im);return a.reshape(h,w,4)[::-1,:,:3]
def develop(exr,jpg,ex=0,q=92):
    import numpy as np;from PIL import Image
    Image.fromarray((tone(read(exr),ex)*255+.5).astype(np.uint8)).save(jpg,quality=q)
def camera(e,t,lens):
    c=bpy.data.cameras.new('c');c.lens=lens;c.clip_start=.02;c.clip_end=3000;o=bpy.data.objects.new('c',c);o.location=e;o.rotation_euler=(Vector(t)-Vector(e)).to_track_quat('-Z','Y').to_euler();bpy.context.scene.collection.objects.link(o);bpy.context.scene.camera=o
def world(strength=1.,color=(.55,.72,1.)):
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(*color,1);w.node_tree.nodes['Background'].inputs[1].default_value=strength
if __name__=='__main__':
    import time
    a=sys.argv[1:];t=time.time()
    if a[0].endswith('.blend'):bpy.ops.wm.open_mainfile(filepath=a[0])
    else:bpy.ops.wm.read_factory_settings(use_empty=True)
    if a[0].endswith('.blend'):pass
    elif a[0]=='engine':
        import engine;engine.exploded();world(.5);box(-6,6,3,3.1,-4,6,'boardsNavy');zone('x')
        for x,p,sz in ((-5,30,3),(4,14,1.5)):
            l=bpy.data.lights.new('a','AREA');l.energy=p*22;l.size=sz;o=bpy.data.objects.new('a',l);o.location=(x,-4,4);o.rotation_euler=(Vector((0,0,0))-o.location).to_track_quat('-Z','Y').to_euler();bpy.context.scene.collection.objects.link(o)
    else:
        name,*arg=a[0].split(':');importlib.import_module(name).build(*arg);world(3.);d=bpy.data.lights.new('sun','SUN');d.energy=15;d.color=(1,.83,.62);d.angle=.012;o=bpy.data.objects.new('sun',d);o.rotation_euler=(math.radians(63),0,math.radians(-28));bpy.context.scene.collection.objects.link(o)
    if a[1].endswith('.blend'):bpy.ops.wm.save_as_mainfile(filepath=a[1]);print('built',round(time.time()-t,1),'s',flush=True);sys.exit()
    s=setup(int(a[4]),int(a[2]),int(a[3]),float(a[8]) if len(a)>8 else 0)
    camera([float(v) for v in a[5].split(',')],[float(v) for v in a[6].split(',')],float(a[7]));s.render.filepath=a[1]+'.exr'
    n=sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH' and not o.hide_render);print('built',round(time.time()-t,1),'s',len(bpy.data.objects),'objects',n,'faces')
    t=time.time();bpy.ops.render.render(write_still=True);develop(a[1]+'.exr',a[1],s['ex']);print('render',round(time.time()-t,1),'s')
