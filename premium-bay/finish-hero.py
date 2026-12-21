"""Finish the isolated Bay 01 hero view with authored detail and baked contact AO.

This pass deliberately works after the licensed car and original fixture passes.
It turns the Malibu toward the visitor, applies a deep Champion red automotive
finish, adds real shop services and bakes contact occlusion into a floor decal.
It never writes production campus files.
"""
from pathlib import Path
from mathutils import Vector
import bpy
import math
import sys


ROOT = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
source = Path(args[0]).resolve() if args else ROOT / "assets" / "garage-a-bay-01.fixtures.raw.glb"
output = Path(args[1]).resolve() if len(args) > 1 else ROOT / "assets" / "garage-a-bay-01.hero.raw.glb"
output.parent.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source), merge_vertices=False)
scene = bpy.context.scene


def principled(mat):
    if not mat or not mat.use_nodes:
        return None
    return next((node for node in mat.node_tree.nodes if node.type == "BSDF_PRINCIPLED"), None)


# The source arrived rear-first. Present the detailed grille, headlights and hood
# to the visitor while preserving the authored full-scale envelope and tire contact.
car = bpy.data.objects.get("Licensed 1965 Chevrolet Malibu - Joko_P")
if car is None:
    raise RuntimeError("Licensed Malibu root is missing from fixture pass")
car.rotation_euler.z += math.pi

paint = bpy.data.materials.get("Car_Paint")
shader = principled(paint)
if shader is None:
    raise RuntimeError("Malibu Car_Paint material is missing")
for link in list(paint.node_tree.links):
    if link.to_node == shader and link.to_socket == shader.inputs["Base Color"]:
        paint.node_tree.links.remove(link)
hero_red = (0.23, 0.0045, 0.009, 1.0)
paint.diffuse_color = hero_red
shader.inputs["Base Color"].default_value = hero_red
shader.inputs["Metallic"].default_value = 0.58
shader.inputs["Roughness"].default_value = 0.17
shader.inputs["Coat Weight"].default_value = 0.86
shader.inputs["Coat Roughness"].default_value = 0.065


def material(name, color, metallic=0.0, roughness=0.5):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = principled(mat)
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    return mat


red = material("Champion compressed air red", (0.49, 0.008, 0.014), .64, .22)
steel = material("Architectural brushed steel", (.27, .30, .32), .92, .19)
dark_steel = material("Trench drain shadow", (.012, .016, .019), .68, .46)
rubber = material("Service hose rubber", (.012, .014, .016), .0, .9)
brass = material("Compressed air brass", (.47, .27, .055), .78, .22)


def cylinder(name, location, radius, depth, mat, vertices=24, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    bevel = obj.modifiers.new("Machined edge", "BEVEL")
    bevel.width = min(radius * .12, .012)
    bevel.segments = 2
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    return obj


def box(name, location, dimensions, mat, bevel=.015):
    bpy.ops.mesh.primitive_cube_add(location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        modifier = obj.modifiers.new("Fabricated edge", "BEVEL")
        modifier.width = bevel
        modifier.segments = 3
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    obj.data.materials.append(mat)
    return obj


def pipe(name, points, radius, mat):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 4
    curve.resolution_u = 16
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for point, coordinate in zip(spline.bezier_points, points):
        point.co = coordinate
        point.handle_left_type = point.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, curve)
    scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


# Visible wall services replace blank set-dressing with plausible shop systems.
# Garage A's west wall is x=-24.49 in the measured interchange model.
pipe("West wall compressed-air main", [(-24.30, -8.2, 2.62), (-24.30, 2.1, 2.62)], .032, red)
for y in (-6.0, -2.0, 1.4):
    cylinder("Air line wall clamp", (-24.265, y, 2.62), .064, .025, steel, 20, (0, math.pi / 2, 0))
pipe("Bay 01 compressed-air drop", [(-24.30, -1.1, 2.62), (-24.30, -1.1, 1.12), (-24.16, -1.1, 1.02)], .024, red)
cylinder("Air drop isolation valve", (-24.18, -1.1, 1.12), .065, .11, brass, 24, (0, math.pi / 2, 0))
cylinder("Retractable hose reel", (-24.12, -1.1, .77), .30, .18, red, 36, (0, math.pi / 2, 0))
cylinder("Retractable hose reel hub", (-24.00, -1.1, .77), .09, .10, steel, 24, (0, math.pi / 2, 0))
pipe("Retractable service hose", [(-23.98, -1.1, .73), (-23.68, -1.22, .56), (-23.54, -1.56, .15), (-23.18, -1.72, .08)], .019, rubber)

# A fabricated trench drain creates believable floor scale and a second source of
# contact depth in the visitor foreground without adding another decorative prop.
drain_y = -6.05
box("Bay trench drain channel", (-21.0, drain_y, .012), (5.35, .27, .035), dark_steel, .018)
box("Bay trench drain left frame", (-21.0, drain_y - .145, .035), (5.42, .035, .055), steel, .008)
box("Bay trench drain right frame", (-21.0, drain_y + .145, .035), (5.42, .035, .055), steel, .008)
for index in range(33):
    x = -23.55 + index * (5.10 / 32)
    box(f"Bay trench drain grate {index + 1:02d}", (x, drain_y, .052), (.055, .245, .022), steel, .004)


# Bake real scene occlusion onto a transparent floor decal. This keeps the web
# payload small while preserving contact at the tires, lift anchors and equipment.
bpy.ops.mesh.primitive_plane_add(size=2, location=(-21.0, -2.35, .014))
decal = bpy.context.object
decal.name = "Baked Bay 01 contact occlusion"
decal.dimensions = (7.3, 8.9, 1)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)

ao = bpy.data.images.new("Bay 01 baked contact AO", width=512, height=512, alpha=True, float_buffer=False)
ao.generated_color = (1, 1, 1, 1)
mat = bpy.data.materials.new("Baked Bay 01 contact AO")
mat.use_nodes = True
nodes, links = mat.node_tree.nodes, mat.node_tree.links
shader = principled(mat)
tex = nodes.new("ShaderNodeTexImage")
tex.image = ao
tex.interpolation = "Linear"
nodes.active = tex
shader.inputs["Roughness"].default_value = .96
shader.inputs["Specular IOR Level"].default_value = .08
try:
    mat.surface_render_method = "DITHERED"
except TypeError:
    pass
decal.data.materials.append(mat)

bpy.ops.object.select_all(action="DESELECT")
decal.select_set(True)
bpy.context.view_layer.objects.active = decal
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 16
scene.render.bake.target = "IMAGE_TEXTURES"
scene.render.bake.margin = 8
scene.render.bake.use_clear = True
bpy.ops.object.bake(type="AO", margin=8, use_clear=True)

pixels = list(ao.pixels)
for index in range(0, len(pixels), 4):
    luminance = (pixels[index] + pixels[index + 1] + pixels[index + 2]) / 3
    alpha = min(.52, max(0.0, (1.0 - luminance) ** .72 * .52))
    pixels[index:index + 4] = (0.008, 0.011, 0.014, alpha)
ao.pixels = pixels
ao.file_format = "PNG"
ao.pack()
links.new(tex.outputs["Color"], shader.inputs["Base Color"])
links.new(tex.outputs["Alpha"], shader.inputs["Alpha"])

bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(
    filepath=str(output),
    export_format="GLB",
    use_selection=True,
    export_apply=True,
    export_cameras=False,
    export_lights=False,
    export_yup=True,
    export_image_format="WEBP",
    export_image_quality=84,
    export_image_webp_fallback=False,
)
print(f"PREMIUM_HERO_EXPORT {output} {output.stat().st_size}")
