# A lawn from straight above: modelled blades of grass, 2 m by 2 m, that wrap at the edges, in light from all round.
#   python3 render/bake-lawn.py <out folder> 1024 36        writes lawn.npy (light) and lawn.webp, toned to the walk's green
import bpy as b,numpy as np,math,os,sys
from mathutils import Vector
out=sys.argv[1];C=int(sys.argv[2]) if len(sys.argv)>2 else 1024;spp=int(sys.argv[3]) if len(sys.argv)>3 else 40;SIDE=2.
b.ops.wm.read_factory_settings(use_empty=True);s=b.context.scene;rnd=np.random.default_rng(23)
s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=spp;c.use_denoising=False;c.max_bounces=5;c.diffuse_bounces=3;c.pixel_filter_type='BLACKMAN_HARRIS';c.filter_width=1.3
s.render.resolution_x=s.render.resolution_y=C;s.view_settings.view_transform='Standard'
w=b.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
cam=b.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=SIDE;o=b.data.objects.new('c',cam);s.collection.objects.link(o);s.camera=o;o.location=(0,0,5)
def mesh(name,V,F):
 me=b.data.meshes.new(name);me.from_pydata([tuple(v) for v in V],[],[tuple(int(i) for i in f) for f in F]);me.update();return me
def tuft(name,blades,wide,tall,lean_):
 V,F=[],[]
 for _ in range(blades):
  x,y=rnd.normal(0,.36,2)*wide;a=rnd.uniform(0,6.28);h=tall*rnd.uniform(.5,1.2);lean=rnd.uniform(*lean_)*h;t=rnd.uniform(.0013,.0027);n=len(V);dx,dy=math.cos(a),math.sin(a);bend=a+rnd.uniform(-.7,.7);ex,ey=math.cos(bend),math.sin(bend)
  for f,u,q in ((0.,0.,1.),(.55,.25,.9),(.88,.62,.6)):V+=[(x+dx*lean*u-dy*t*q,y+dy*lean*u+dx*t*q,h*f),(x+dx*lean*u+dy*t*q,y+dy*lean*u-dx*t*q,h*f)]
  V.append((x+dx*lean*.62+ex*lean*.5,y+dy*lean*.62+ey*lean*.5,h*.97));F+=[(n,n+1,n+3),(n,n+3,n+2),(n+2,n+3,n+5),(n+2,n+5,n+4),(n+4,n+5,n+6)]
 return mesh(name,V,F)
def paint(name,build):
 m=b.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;bs=nt.nodes['Principled BSDF'];bs.inputs['Specular IOR Level'].default_value=.25;build(nt,bs);return m
def grass(nt,bs):
 N=nt.nodes.new;L=nt.links.new;geo=N('ShaderNodeNewGeometry');info=N('ShaderNodeObjectInfo')
 r=N('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=0;e[0].color=(.040,.082,.014,1);e[1].position=1;e[1].color=(.210,.190,.072,1)
 for p,k in ((.35,(.070,.118,.022,1)),(.70,(.110,.152,.036,1)),(.88,(.150,.180,.052,1)),(.93,(.225,.195,.085,1))):q=e.new(p);q.color=k
 L(geo.outputs['Random Per Island'],r.inputs[0]);mix=N('ShaderNodeMix');mix.data_type='RGBA';mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.
 span=N('ShaderNodeMapRange');span.inputs['To Min'].default_value=.78;span.inputs['To Max'].default_value=1.2;L(info.outputs['Random'],span.inputs[0]);L(r.outputs[0],mix.inputs[6]);L(span.outputs[0],mix.inputs[7]);L(mix.outputs[2],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.55
 tr=N('ShaderNodeBsdfTranslucent');L(mix.outputs[2],tr.inputs[0]);both=N('ShaderNodeMixShader');both.inputs[0].default_value=.35;L(bs.outputs[0],both.inputs[1]);L(tr.outputs[0],both.inputs[2]);L(both.outputs[0],nt.nodes['Material Output'].inputs[0])
def soil(nt,bs):
 n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=60;r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.030,.026,.014,1);r.color_ramp.elements[1].color=(.080,.066,.036,1);nt.links.new(n.outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=1.
G,E=paint('grass',grass),paint('soil',soil)
me=mesh('ground',[(-3,-3,0),(3,-3,0),(3,3,0),(-3,3,0)],[(0,1,2,3)]);me.materials.append(E);s.collection.objects.link(b.data.objects.new('ground',me))
kinds=[tuft('t%d'%i,190,.085,.052,(.35,1.25)) for i in range(6)]
for k in kinds:k.materials.append(G)
step=.058;n=int(SIDE/step);count=0
def put(me,x,y,z,turn,size):
 global count
 for ox in (-SIDE,0,SIDE):
  for oy in (-SIDE,0,SIDE):
   X,Y=x+ox,y+oy
   if max(abs(X),abs(Y))>SIDE/2+.14:continue
   q=b.data.objects.new('g',me);q.location=(X,Y,z);q.rotation_euler=(0,0,turn);q.scale=(size,size,size*rnd.uniform(.85,1.15));s.collection.objects.link(q);count+=1
# Thicker and thinner growth on a scale of a hand to a foot, wrapped like the rest.
ph=rnd.uniform(0,6.28,(9,));kx=np.array([2,-3,5,4,-6,7,1,-8,9]);ky=np.array([3,2,-4,5,5,-3,-7,2,6])
thick=lambda x,y:sum(math.sin(2*math.pi*(kx[i]*x+ky[i]*y)/SIDE+ph[i]) for i in range(9))/3.
for i in range(n):
 for j in range(n):
  x=((i+rnd.uniform(-.5,.5))/n-.5)*SIDE;y=((j+rnd.uniform(-.5,.5))/n-.5)*SIDE;t=thick(x,y)
  if t<-1.2 and rnd.random()<.18:continue
  put(kinds[rnd.integers(6)],x,y,0,rnd.uniform(0,6.28),rnd.uniform(.85,1.15)*(1+.13*t))
print('PLACED',count,flush=True)
k=s.render.image_settings;k.file_format='OPEN_EXR';k.color_depth='16';k.color_mode='RGB';s.render.filepath=out+'/lawn.exr';b.ops.render.render(write_still=True)
im=b.data.images.load(out+'/lawn.exr',check_existing=False);px=np.empty(C*C*im.channels,np.float32);im.pixels.foreach_get(px);np.save(out+'/lawn.npy',px.reshape(C,C,im.channels)[::-1,:,:3]);
from PIL import Image
a=px.reshape(C,C,im.channels)[::-1,:,:3].astype(np.float64);n=(a/a.mean((0,1)))**.92;n/=n.mean((0,1));a=n*np.array([.100,.146,.040]);q=np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,None)**(1/2.4)-.055).clip(0,1)
Image.fromarray((q*255+.5).astype(np.uint8)).save(out+'/lawn.webp',quality=80,method=6);print('SAVED lawn',flush=True)
