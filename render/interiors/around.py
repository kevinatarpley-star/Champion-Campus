"""Look-around pictures of the new rooms and the lecture hall, path-traced from the full models with
the campus outside their doors.   node render/export.cjs   first, then
  python3 around.py <stop> [width 4096] [samples 14]      writes pano/<stop>.jpg
  python3 around.py <stop> still                          cuts views/<stop>.jpg and thumbs/<stop>.jpg from it
Stops and standing places are the walk's own: roomStops and toLecture in campus.js."""
import sys,os,time,importlib
import numpy as np
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..')
# hall model, hall number, x, z, heading, exposure, and for the still: turn, tilt, wide angle
STOPS=dict(
 garage=('hall:a',0,-17.9,-42.3,1.5707963,.35,(0,.12,84)),
 lobby=('hall:a',0,11.6,-34.7,.72,.7,(0,.30,88)),
 reception=('hall:b',1,10.4,-43.2,-1.05,.8,(-.62,.03,88)),
 waiting=('hall:a',0,19.2,-42.6,2.4,.75,(.12,-.04,90)),
 lesson=('hall:a',0,1.2,-34.6,.75,.0,(.3,.0,84)),
 office2=('hall:a',0,5.5,-48.0,.55,.0,(0,-.1,86)),
 restroom=('hall:a',0,12.2,-48.75,-.62,.0,(-.3,-.08,90)),
 lecture=('lecture',None,0,11.35,0,.85,(0,.10,88)))
def still(key):
    from PIL import Image
    a=np.asarray(Image.open(f'{ROOT}/pano/{key}.jpg').convert('RGB')).astype(np.float32);H,W=a.shape[:2];turn,tilt,wide=STOPS[key][6];w,h=1240*2,804*2
    x,y=np.meshgrid((np.arange(w)+.5)/w*2-1,1-(np.arange(h)+.5)/h*2);t=np.tan(np.radians(wide)/2);d=np.stack([x*t,y*t*h/w,np.ones_like(x)],-1);d/=np.linalg.norm(d,axis=-1,keepdims=True)
    c,s=np.cos(tilt),np.sin(tilt);Y=d[...,1]*c+d[...,2]*s;Z=d[...,2]*c-d[...,1]*s;lon=np.arctan2(d[...,0],Z)+turn;lat=np.arcsin(np.clip(Y,-1,1))
    u=(lon/(2*np.pi)+.5)*W-.5;v=(.5-lat/np.pi)*H-.5;u0=np.floor(u).astype(int);v0=np.clip(np.floor(v).astype(int),0,H-2);fu,fv=(u-u0)[...,None],(v-v0)[...,None]
    g=lambda i,j:a[v0+j,(u0+i)%W];o=(g(0,0)*(1-fu)+g(1,0)*fu)*(1-fv)+(g(0,1)*(1-fu)+g(1,1)*fu)*fv
    im=Image.fromarray(np.clip(o+.5,0,255).astype(np.uint8));im.resize((1240,804),Image.LANCZOS).save(f'{ROOT}/views/{key}.jpg',quality=88);im.resize((248,160),Image.LANCZOS).save(f'{ROOT}/thumbs/{key}.jpg',quality=84);print('still',key)
def picture(key,W=4096,spp=14):
    from look import bpy,math,Matrix,Vector,setup,world,develop,box,zone
    t=time.time();scene,hall,x,z,turn,ex,_=STOPS[key];bpy.ops.wm.read_factory_settings(use_empty=True);mod,*arg=scene.split(':');importlib.import_module(mod).build(*arg)
    for o in [o for o in bpy.data.objects if o.get('zone')=='out']:bpy.data.objects.remove(o)
    # The paving of the Commons runs on under the halls. The rooms stand just above it, as in the walk.
    bpy.context.view_layer.update()
    for o in bpy.context.scene.collection.objects:
        if o.parent is None:o.location.z+=.012
    # The campus outside, turned so this building sits where the model was built.
    have=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f'{ROOT}/render/exported/campus.glb',merge_vertices=False);new=[o for o in bpy.data.objects if o not in have]
    if hall is None:
        import re
        src=open(f'{ROOT}/lecture.js').read();cx,cz=(float(re.search(k+r'=(-?\d+)',src).group(1)) for k in('CX','CZ'));th=-(math.pi/2-.72)-math.atan2(1,-1);T=Matrix.Rotation(-th,4,'Z')@Matrix.Translation((-cx,cz,0))
    else:T=Matrix.Rotation(-hall*math.pi/2,4,'Z')
    for o in new:
        m=o.material_slots[0].name if o.material_slots else ''
        if hall is not None and 'Overhead door' in m:bpy.data.objects.remove(o);continue
        if o.parent is None:o.matrix_world=T@o.matrix_world
    world(3.,(.60,.76,1.));d=bpy.data.lights.new('sun','SUN');d.energy=15;d.color=(1,.83,.62);d.angle=.012;o=bpy.data.objects.new('sun',d);o.rotation_euler=(math.radians(63),0,math.radians(-28)) if hall is not None else (math.radians(53),0,math.radians(-14));bpy.context.scene.collection.objects.link(o)
    s=setup(spp,W,W//2,ex);s.cycles.adaptive_threshold=.02;s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL';c=bpy.data.cameras.new('p');c.type='PANO';c.panorama_type='EQUIRECTANGULAR';c.clip_start=.02;c.clip_end=3000
    o=bpy.data.objects.new('p',c);y0=1.64
    if key=='lecture':y0=1.64+.12+.45/3*9
    o.location=(x,-z,y0);o.rotation_euler=(math.pi/2,0,-turn);s.collection.objects.link(o);s.camera=o;out=f'/tmp/bake/around-{key}';s.render.filepath=out+'.exr';print('built',key,round(time.time()-t),'s',flush=True)
    bpy.ops.render.render(write_still=True);dest=f'{ROOT}/pano/{key}.jpg' if W==4096 else f'{out}.jpg';develop(out+'.exr',dest,ex,90);print('picture',key,round(time.time()-t),'s',dest)
if __name__=='__main__':
    a=sys.argv[1:]
    if len(a)>1 and a[1]=='still':still(a[0])
    else:picture(a[0],*(int(v) for v in a[1:]))
