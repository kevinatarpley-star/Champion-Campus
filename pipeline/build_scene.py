"""Minimal editable Champion materials/geometry interchange test. Run with Blender."""
import bpy, math
from pathlib import Path
from mathutils import Vector
root = Path(__file__).resolve().parent
out = root / 'generated'
out.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
def srgb(x):
    return x/12.92 if x<=0.04045 else ((x+0.055)/1.055)**2.4
def material(name, hex_, roughness, metallic=0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    rgb=[srgb(int(hex_[i:i+2],16)/255) for i in (0,2,4)]
    b=m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value=(*rgb,1);b.inputs['Roughness'].default_value=roughness;b.inputs['Metallic'].default_value=metallic
    m.diffuse_color=(*rgb,1)
    return m
navy=material('Midnight navy masonry','0b1f3b',.84)
red=material('Deep red powder coated steel','800000',.35,.22)
white=material('White painted trim','e4e5e3',.56)
floor=material('Sealed gray concrete','747572',.47)
steel=material('Brushed steel','9f9fa2',.3,.65)
rubber=material('Black rubber','1c1d1e',.87)
def box(name,location,dimensions,mat,bevel=.025):
    bpy.ops.mesh.primitive_cube_add(size=1,location=location)
    obj=bpy.context.object;obj.name=name;obj.dimensions=dimensions
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    obj.data.materials.append(mat)
    if bevel:
        b=obj.modifiers.new('Edge radius','BEVEL');b.width=bevel;b.segments=3
        w=obj.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return obj
box('Floor',(0,0,-.1),(12,10,.2),floor)
# Masonry blocks, staggered, with narrow white trim.
for row in range(12):
    for i in range(24):
        x=-5.75+i*.5
        if row%2: x+=.25
        if x>5.9: continue
        box(f'North block {row}-{i}',(x,4.88,.12+row*.25),(.488,.24,.238),navy,.009)
box('Masonry cap',(0,4.88,3.04),(12,.32,.12),white)
# Simple lift and cabinet assemblies test materials and scale.
for x in (-2.1,2.1):
    box('Recessed lift deck',(x,0,.045),(.7,5,.09),red)
    box('Lift surface',(x,0,.103),(.64,4.88,.03),steel)
    box('Rubber end pad',(x,-2.0,.14),(.62,.35,.06),rubber)
for i in range(4):
    x=-3+i*1.05
    box('Cabinet body',(x,4.35,.58),(1,.55,1.12),red)
    box('Workbench top',(x,4.35,1.17),(1.02,.58,.06),steel)
    for n in range(5):
        z=.2+n*.18
        box('Drawer face',(x,4.055,z),(.94,.055,.155),red,.011)
        box('Drawer pull',(x,4.013,z+.035),(.64,.055,.025),steel,.006)
# Join same-material masonry objects into one draw call.
blocks=[o for o in bpy.context.scene.objects if o.name.startswith('North block')]
bpy.ops.object.select_all(action='DESELECT')
for o in blocks:
    o.select_set(True)
bpy.context.view_layer.objects.active=blocks[0]
bpy.ops.object.convert(target='MESH')
bpy.ops.object.join()
bpy.context.object.name='North masonry'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'champion_material_test.blend'))
bpy.ops.export_scene.gltf(filepath=str(out/'champion_material_test.glb'),export_format='GLB',export_apply=True)
print('PIPELINE_EXPORT_OK', (out/'champion_material_test.glb').stat().st_size)
