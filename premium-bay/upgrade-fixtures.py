"""Replace the rejected Bay 01 lift arms with detailed original Blender fixtures.

The output remains an isolated prototype and never touches production files.
It adds a dimensioned two-post lift, rolling tool chest and mobile oil drain to
the already licensed-car bay. All geometry is original Champion University work.
"""
from pathlib import Path
from mathutils import Vector
import bpy
import math
import sys


ROOT = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
source = Path(args[0]).resolve() if args else ROOT / "assets" / "garage-a-bay-01.raw.glb"
output = Path(args[1]).resolve() if len(args) > 1 else ROOT / "assets" / "garage-a-bay-01.fixtures.raw.glb"
output.parent.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source), merge_vertices=False)
if old_lift := bpy.data.objects.get("Lift 1"):
    bpy.data.objects.remove(old_lift, do_unlink=True)


def material(name, color, metallic=0.0, roughness=0.5):
    mat = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    return mat


red = material("Champion lift red powder coat", (0.54, 0.012, 0.018), 0.62, 0.21)
red_dark = material("Champion red shadow finish", (0.18, 0.006, 0.009), 0.55, 0.31)
steel = material("Brushed shop steel", (0.23, 0.26, 0.28), 0.88, 0.23)
chrome = material("Tool chrome", (0.63, 0.68, 0.71), 1.0, 0.12)
rubber = material("Workshop rubber", (0.012, 0.014, 0.016), 0.0, 0.86)
black = material("Equipment black", (0.018, 0.021, 0.024), 0.5, 0.43)
white = material("Champion white marking", (0.92, 0.94, 0.95), 0.05, 0.34)
brass = material("Lift brass fittings", (0.46, 0.28, 0.07), 0.76, 0.25)


def box(name, location, dimensions, mat, bevel=0.025):
    bpy.ops.mesh.primitive_cube_add(location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = obj.modifiers.new("Rolled steel edges", "BEVEL")
        mod.width = bevel
        mod.segments = 3
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=mod.name)
    obj.data.materials.append(mat)
    return obj


def cylinder(name, location, radius, depth, mat, vertices=24, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    bevel = obj.modifiers.new("Machined edge", "BEVEL")
    bevel.width = min(radius * .12, .018)
    bevel.segments = 2
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    return obj


def beam(name, start, end, width, height, mat, bevel=.025):
    start, end = Vector(start), Vector(end)
    delta = end - start
    obj = box(name, (start + end) * .5, (width, width, delta.length), mat, bevel)
    obj.rotation_euler = delta.to_track_quat("Z", "Y").to_euler()
    return obj


def hose(name, points, radius=.018, mat=black):
    curve = bpy.data.curves.new(name, "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = radius
    curve.bevel_resolution = 3
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for point, coordinate in zip(spline.bezier_points, points):
        point.co = coordinate
        point.handle_left_type = point.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(mat)
    return obj


def text_label(name, body, location, size, mat, rotation=(math.pi / 2, 0, 0)):
    curve = bpy.data.curves.new(name, "FONT")
    curve.body = body
    curve.align_x = "CENTER"
    curve.align_y = "CENTER"
    curve.size = size
    curve.extrude = .006
    obj = bpy.data.objects.new(name, curve)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = rotation
    obj.data.materials.append(mat)
    return obj


# Dimensioned 10,000 lb overhead two-post lift around the Malibu.
cx, cy = -21.0, -1.94
for side, x in (("L", cx - 1.53), ("R", cx + 1.53)):
    box(f"Lift {side} base plate", (x, cy, .035), (.68, .72, .07), red_dark, .035)
    box(f"Lift {side} formed column", (x, cy, 2.07), (.39, .46, 4.07), red, .055)
    box(f"Lift {side} inner rail", (x, cy - .241, 2.04), (.22, .035, 3.62), black, .012)
    box(f"Lift {side} moving carriage", (x, cy - .28, .73), (.52, .18, .82), red_dark, .035)
    box(f"Lift {side} carriage face", (x, cy - .385, .73), (.43, .045, .66), steel, .012)
    for z in (.24, .55, .86, 1.17, 1.48, 1.79, 2.10, 2.41, 2.72, 3.03, 3.34):
        box(f"Lift {side} lock tooth {z:.2f}", (x, cy - .275, z), (.12, .045, .055), steel, .006)
    for dx, dy in ((-.24, -.26), (.24, -.26), (-.24, .26), (.24, .26), (0, -.26), (0, .26)):
        cylinder(f"Lift {side} anchor bolt", (x + dx, cy + dy, .105), .035, .13, steel, 12)
    cylinder(f"Lift {side} hydraulic ram", (x, cy + .27, 2.14), .055, 3.42, chrome, 24)
    cylinder(f"Lift {side} lower pulley", (x, cy - .31, .42), .10, .07, brass, 24, (math.pi / 2, 0, 0))
    text_label(f"Lift {side} Champion mark", "CHAMPION", (x, cy - .251, 2.92), .16, white, (math.pi / 2, 0, math.pi / 2))

box("Lift overhead crossbeam", (cx, cy, 4.08), (3.46, .43, .34), red, .06)
box("Lift overhead guard", (cx, cy - .25, 3.82), (2.72, .06, .06), rubber, .02)
cylinder("Lift overhead limit switch", (cx + 1.15, cy - .29, 3.77), .075, .08, brass, 20, (math.pi / 2, 0, 0))

# Asymmetric telescoping arms and round rubber pads.
pad_points = [
    ((cx - 1.35, cy - .02, .26), (cx - .66, cy - .78, .22)),
    ((cx - 1.35, cy + .02, .26), (cx - .67, cy + .78, .22)),
    ((cx + 1.35, cy - .02, .26), (cx + .66, cy - .78, .22)),
    ((cx + 1.35, cy + .02, .26), (cx + .67, cy + .78, .22)),
]
for index, (start, end) in enumerate(pad_points, 1):
    middle = Vector(start).lerp(Vector(end), .56)
    beam(f"Lift arm {index} outer", start, middle, .15, .15, red_dark, .025)
    beam(f"Lift arm {index} telescoping", middle, end, .115, .115, red, .018)
    cylinder(f"Lift arm {index} pivot", start, .12, .12, steel, 24)
    cylinder(f"Lift arm {index} pad stem", (end[0], end[1], .31), .045, .18, chrome, 20)
    cylinder(f"Lift arm {index} rubber pad", (end[0], end[1], .415), .145, .045, rubber, 32)

hose("Lift equalization cable", [(cx - 1.53, cy + .27, .46), (cx - 1.53, cy + .34, 3.88), (cx, cy + .34, 4.18), (cx + 1.53, cy + .27, 3.88), (cx + 1.53, cy + .27, .46)], .014, black)
hose("Lift hydraulic hose", [(cx - 1.66, cy + .27, .45), (cx - 1.72, cy + .31, 3.83), (cx, cy + .31, 4.24), (cx + 1.61, cy + .31, 3.88)], .021, rubber)
box("Lift power unit", (cx - 1.82, cy + .03, 1.42), (.24, .34, .74), black, .055)
cylinder("Lift fluid reservoir", (cx - 1.82, cy + .03, .98), .115, .48, red_dark, 24)
box("Lift control pendant", (cx - 1.82, cy - .21, 1.62), (.17, .09, .25), steel, .025)
for z, mat in ((1.68, white), (1.59, brass)):
    cylinder("Lift control button", (cx - 1.82, cy - .265, z), .028, .025, mat, 16, (math.pi / 2, 0, 0))

# Full-size 54-inch rolling toolbox with inset drawers and hardware.
tx, ty = -18.15, .72
box("Premium toolbox body", (tx, ty, .59), (1.36, .58, 1.12), red, .07)
box("Premium toolbox rubber top", (tx, ty, 1.17), (1.40, .62, .075), rubber, .025)
drawer_heights = [.23, .37, .51, .65, .79, .93]
for index, z in enumerate(drawer_heights, 1):
    width = 1.20 if index > 2 else .57
    centers = [tx] if index > 2 else [tx - .315, tx + .315]
    for column, x in enumerate(centers, 1):
        box(f"Toolbox drawer {index}-{column}", (x, ty - .305, z), (width, .035, .105), red_dark, .014)
        box(f"Toolbox pull {index}-{column}", (x, ty - .342, z + .022), (width * .74, .035, .025), chrome, .008)
for x in (tx - .52, tx + .52):
    for y in (ty - .22, ty + .22):
        cylinder("Toolbox caster yoke", (x, y, .075), .07, .08, steel, 20, (math.pi / 2, 0, 0))
        cylinder("Toolbox rubber caster", (x, y - .045, .06), .075, .055, rubber, 20, (math.pi / 2, 0, 0))
text_label("Toolbox Champion badge", "CHAMPION", (tx, ty - .328, 1.05), .105, white, (math.pi / 2, 0, 0))
box("Toolbox side handle", (tx + .80, ty, .90), (.24, .08, .055), chrome, .02)

# 65 L rolling waste-oil drain, accurately scaled for a shop bay.
ox, oy = -23.25, -.48
cylinder("Oil drain tank", (ox, oy, .46), .27, .72, red, 32)
cylinder("Oil drain lower ring", (ox, oy, .14), .31, .09, red_dark, 32)
cylinder("Oil drain telescoping tube", (ox, oy, 1.03), .045, .82, chrome, 20)
cylinder("Oil drain collar", (ox, oy, .72), .075, .10, brass, 20)
cylinder("Oil drain funnel bowl", (ox, oy, 1.48), .30, .18, black, 40)
cylinder("Oil drain funnel throat", (ox, oy, 1.34), .095, .22, black, 24)
for angle in (0, math.pi * .5, math.pi, math.pi * 1.5):
    x, y = ox + math.cos(angle) * .34, oy + math.sin(angle) * .34
    beam("Oil drain caster leg", (ox, oy, .16), (x, y, .09), .055, .055, red_dark, .015)
    cylinder("Oil drain caster", (x, y, .055), .06, .045, rubber, 18, (math.pi / 2, 0, 0))
hose("Oil drain service hose", [(ox + .25, oy, .45), (ox + .48, oy + .10, .38), (ox + .42, oy + .43, .18), (ox + .18, oy + .46, .12)], .022, rubber)
beam("Oil drain push handle", (ox - .24, oy, .70), (ox - .43, oy, 1.04), .035, .035, chrome, .01)
text_label("Oil drain capacity mark", "65 L", (ox, oy - .275, .47), .11, white, (math.pi / 2, 0, 0))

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
print(f"PREMIUM_FIXTURES_EXPORT {output} {output.stat().st_size}")
