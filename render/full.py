import bpy as b, sys, os, math, time
from mathutils import Vector
from math import sin, cos, radians, pi
args=sys.argv[sys.argv.index('--')+1:]
W,spp,poses=int(args[0]),int(args[1]),args[2:]
base=os.getcwd()
def pos(x,y,z): return Vector((x,-z,y))
b.ops.wm.read_factory_settings(use_empty=True)
b.ops.import_scene.gltf(filepath=base+'/render/exported/campus.glb',merge_vertices=False)
s=b.context.scene
s.render.engine='CYCLES'
s.cycles.samples=spp
s.cycles.use_denoising=os.getenv('DENOISE','0')=='1'
s.cycles.max_bounces=3
s.cycles.diffuse_bounces=1
s.cycles.glossy_bounces=2
s.cycles.transmission_bounces=2
s.cycles.transparent_max_bounces=8
s.cycles.sample_clamp_indirect=2.4
s.cycles.use_adaptive_sampling=False
s.cycles.use_light_tree=True
s.render.resolution_x=W;s.render.resolution_y=int(W*.648)
s.render.resolution_percentage=100
s.render.use_persistent_data=True
s.render.image_settings.file_format='JPEG'
s.render.image_settings.quality=94
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.55
def light(x,y,z,power,w,h,color=(1.,.87,.72),target=None,kind='AREA'):
 l=b.data.lights.new('key',kind)
 o=b.data.objects.new('key',l);s.collection.objects.link(o)
 o.location=pos(x,y,z)
 if kind=='AREA':
  l.shape='RECTANGLE';l.size=w;l.size_y=h
 else: l.angle=.13
 if target is not None:o.rotation_euler=(pos(*target)-o.location).to_track_quat('-Z','Y').to_euler()
 l.energy=power;l.color=color
 return o
s.world=b.data.worlds.new('daylight')
s.world.use_nodes=True;nt=s.world.node_tree
tex=nt.nodes.new('ShaderNodeTexEnvironment')
tex.image=b.data.images.load(os.getenv('BLENDER_WORLDS','/usr/share/blender/datafiles/studiolights/world')+'/'+os.getenv('ENV','sunset')+'.exr')
nt.links.new(tex.outputs[0],nt.nodes['Background'].inputs[0])
nt.nodes['Background'].inputs[1].default_value=.89
# No nearby buildings are part of this campus. Use a high horizon of open sky.
v=nt.nodes.new('ShaderNodeTexCoord')
add=nt.nodes.new('ShaderNodeVectorMath');add.operation='ADD';add.inputs[1].default_value=(0.,0.,.23)
nt.links.new(v.outputs['Generated'],add.inputs[0]);nt.links.new(add.outputs[0],tex.inputs[0])
for y in [11.9,16.59]:
 for x in [-16,0,16]:
  for z in [-39,-47]:light(x,y,z,290,4,4)
for x in [-3,3]:light(x,6,27,320,3,2)
light(-12.4,2.76,3.04,87,2.78,.43,(1.,.782,.544),(-14,1.,3.5))
light(12.9,2.86,-3.4,62,2.68,.53,(1.,.83,.6))

light(-50,43,24,2.35,0,0,(1.,.804,.604),(0,0,0),'SUN')
for k in range(4):
 a=k*pi/2
 for x in range(-21,22,6):
  for z in [-40.5,-48]:
   light(x*cos(a)+z*sin(a),5.6,z*cos(a)-x*sin(a),680,4.7,3.7,(.88,.946,1.))
for i in range(8):
 a=i*pi/4
 light(5.5*cos(a),5.03,5.5*sin(a),215,2.6,.46,(1.,.79,.55),(0,.1,0))
 light(12.3*cos(a),7.,12.3*sin(a),340,3.,2.,(1.,.866,.69))
def load(name):
 return b.data.images.load(os.path.join(base,'mats',name),check_existing=True)
for m in b.data.materials:
 if not m.use_nodes:continue
 m.cycles.emission_sampling='NONE'
 nt=m.node_tree
 bs=next((n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'),None)
 if bs is None:continue
 def val(name,f):bs.inputs[name].default_value=f
 if m.name.startswith('Car paint'):
  val('Coat Weight',.84);val('Coat Roughness',.082);val('Roughness',.205)
 if m.name.startswith('Car glass'):
  val('Alpha',.57);val('Metallic',.28);val('Roughness',.07);val('Coat Weight',.97);val('Coat Roughness',.022)
 if m.name.startswith('Glass'):
  val('Alpha',.19);val('Metallic',.45);val('Roughness',.057)
 if m.name.startswith('LED'):
  val('Emission Strength',8.0)
 if m.name.startswith('Sign'):val('Emission Strength',1.3)
 if m.name.startswith(('Champion cinderblock','Shop floor')):
  floor=m.name.startswith('Shop floor')
  v=nt.nodes.new('ShaderNodeTexCoord');scale=nt.nodes.new('ShaderNodeVectorMath');scale.operation='MULTIPLY'
  nt.links.new(v.outputs['UV'],scale.inputs[0]);scale.inputs[1].default_value=(2.5,2.5,1) if floor else (1.6,1.,1.)
  def mapto(filename,linear=False):
   t=nt.nodes.new('ShaderNodeTexImage');t.image=load(filename+'.jpg')
   if linear:t.image.colorspace_settings.name='Non-Color'
   nt.links.new(scale.outputs[0],t.inputs[0])
   return t.outputs[0]
  shade=mapto('garage-floor' if floor else 'painted-block')
  mul=nt.nodes.new('ShaderNodeVectorMath');mul.operation='MULTIPLY';nt.links.new(shade,mul.inputs[0]);mul.inputs[1].default_value=(.854,.89,.90) if floor else (.016,.046,.088)
  nt.links.new(mul.outputs[0],bs.inputs['Base Color'])
  bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.23 if floor else .55;bump.inputs['Distance'].default_value=.018
  nt.links.new(shade if floor else mapto('block-height',True),bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
  if floor:
   rough=nt.nodes.new('ShaderNodeMath');rough.operation='MULTIPLY';rough.inputs[1].default_value=.79
   nt.links.new(mapto('floor-rough',True),rough.inputs[0]);nt.links.new(rough.outputs[0],bs.inputs['Roughness'])
 if m.name.startswith(('Terrazzo','Block wall')):
  t=next((n for n in nt.nodes if n.type=='TEX_IMAGE'),None)
  if t:
   bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.42;bump.inputs['Distance'].default_value=.13 if not m.name.startswith('Terrazzo') else .005
   nt.links.new(t.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
cam=b.data.cameras.new('Architectural');obj=b.data.objects.new('View',cam);s.collection.objects.link(obj);s.camera=obj;cam.clip_end=750
shots={
 'headquarters':((-9.5,1.64,-15.34),(-1.1,8.3,-35.5),14.8),
 'pool':((.45,1.64,14.3),(0,1.92,25.5),17.8),
 'roof':((2.55,19.28,-32.55),(-4.2,19.42,-41.62),22),
 'office':((-12.1,14.58,-42.32),(-15.7,13.82,-37.75),19),
 'commons':((0,1.28,8.4),(0,2.04,0),20.5),
 'garage':((-18.92,1.44,-34.05),(-20.9,1.75,-40.76),20),
 'campus':((11,219,78),(0,0,9),21),
 'gallery':((10.56,1.22,4.08),(9.2,1.03,8.9),29),
 'cafe':((-9.68,1.49,2.28),(-13.13,1.29,3.4),20),
 'billiards':((9.71,1.54,-4.89),(12.84,1.08,-3.5),24),
 'track':((-31.61,3.12,95.07),(-17.262,.93,95),20),
 'hall-probe':((-15.,1.35,-40.5),(-15,1.35,-50),20),
 'salon-probe':((0.,1.48,0.),(0.,1.48,-10.),20),
 'detail':((2.9,.74,4.78),(0,.6,0),30)}
sys.path.insert(0,base+'/render')
import guides
guides.setup(s,base)
for name in poses:
 guides.set_name(name)
 # The office looks below the HDR horizon. Use diffuse daylight instead.
 bg=s.world.node_tree.nodes["Background"]
 if name=="office":
  for link in list(bg.inputs[0].links):s.world.node_tree.links.remove(link)
  bg.inputs[0].default_value=(.82,1.07,1.47,1.)
 elif not bg.inputs[0].is_linked:s.world.node_tree.links.new(tex.outputs[0],bg.inputs[0])
 W=1240 if name in ['commons','detail','garage','gallery','headquarters','pool','roof','office'] else 1120
 if int(args[0])<1000:W=int(args[0])
 s.render.resolution_x=W;s.render.resolution_y=round(W*.648)
 s.cycles.samples=spp if name in ['commons','garage','detail','gallery','headquarters','pool','roof','office'] else max(3,spp-2)

 p,q,lens=shots[name]
 obj.location=pos(*p);obj.rotation_euler=(pos(*q)-obj.location).to_track_quat('-Z','Y').to_euler()
 cam.lens=lens
 if name.endswith('probe'):
  cam.type='PANO';cam.panorama_type='EQUIRECTANGULAR'
  s.render.resolution_y=W//2
  for o in b.data.objects:
   if o.name.startswith('Hero '):o.hide_render=True

 s.render.filepath=base+'/render/'+name+'.jpg'
 b.ops.render.render(write_still=True)
 print('DONE',name,flush=True)
