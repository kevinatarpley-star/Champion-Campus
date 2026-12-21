"""Author the visible 1965 Malibu cabin at the measured vehicle scale.

The licensed source has exterior, glass and a basic dark interior mesh, but the
locked front view does not resolve a dashboard, steering wheel, instruments or
upholstery.  This stage adds period-appropriate bench seating and driver detail
inside the existing body without changing its silhouette or glass envelope.
"""
from pathlib import Path
import bpy
import math
import sys


ROOT = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
source = Path(args[0]).resolve() if args else ROOT / "assets" / "garage-a-bay-01.lighting.raw.glb"
output = Path(args[1]).resolve() if len(args) > 1 else ROOT / "assets" / "garage-a-bay-01.cabin.raw.glb"
materials = ROOT / "materials"
output.parent.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source), merge_vertices=False)


def image(path, non_color=False):
    result = bpy.data.images.load(str(materials / path), check_existing=True)
    result.colorspace_settings.name = "Non-Color" if non_color else "sRGB"
    return result


def leather_material():
    mat = bpy.data.materials.new("Cabin oxblood leather")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = nodes.get("Principled BSDF")
    albedo = nodes.new("ShaderNodeTexImage")
    albedo.image = image("cabin-oxblood-albedo.webp")
    links.new(albedo.outputs["Color"], shader.inputs["Base Color"])
    rough = nodes.new("ShaderNodeTexImage")
    rough.image = image("cabin-oxblood-roughness.webp", True)
    links.new(rough.outputs["Color"], shader.inputs["Roughness"])
    normal_tex = nodes.new("ShaderNodeTexImage")
    normal_tex.image = image("cabin-oxblood-normal.webp", True)
    normal = nodes.new("ShaderNodeNormalMap")
    normal.inputs["Strength"].default_value = .48
    links.new(normal_tex.outputs["Color"], normal.inputs["Color"])
    links.new(normal.outputs["Normal"], shader.inputs["Normal"])
    shader.inputs["Roughness"].default_value = .76
    return mat


def simple_material(name, color, metallic=0, roughness=.5, emission=None, emission_strength=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    if emission:
        (shader.inputs.get("Emission Color") or shader.inputs.get("Emission")).default_value = (*emission, 1)
        strength = shader.inputs.get("Emission Strength")
        if strength:
            strength.default_value = emission_strength
    return mat


leather = leather_material()
piping = simple_material("Cabin stitched piping", (.10, .018, .022), .02, .52)
dash = simple_material("Cabin matte dashboard", (.018, .021, .023), .08, .63)
metal = simple_material("Cabin brushed aluminum", (.46, .50, .52), .78, .27)
wood = simple_material("Cabin walnut trim", (.16, .045, .018), .04, .34)
gauge = simple_material("Cabin gauge face", (.012, .015, .016), .10, .42)
indicator = simple_material("Cabin warm instruments", (.35, .065, .018), .05, .45, (1.0, .18, .035), 1.6)
mirror = simple_material("Cabin rear-view mirror", (.11, .14, .16), .92, .09)


def bevel_box(name, location, dimensions, material, bevel=.035, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    modifier = obj.modifiers.new("Upholstered radius" if material == leather else "Fabricated radius", "BEVEL")
    modifier.width = bevel
    modifier.segments = 5
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    obj.data.materials.append(material)
    return obj


def cylinder(name, location, radius, depth, material, vertices=32, rotation=(math.pi / 2, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location, rotation=rotation)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(material)
    bevel = obj.modifiers.new("Machined radius", "BEVEL")
    bevel.width = min(radius * .12, .008)
    bevel.segments = 3
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    return obj


CAR_X = -21.0

# Period-correct front and rear bench upholstery.  The source shell remains the
# hard boundary; these pieces sit inside the existing glass and door skins.
bevel_box("Cabin front bench back", (CAR_X, -1.88, .69), (1.34, .18, .60), leather, .075, (math.radians(-7), 0, 0))
bevel_box("Cabin front bench cushion", (CAR_X, -1.72, .44), (1.36, .61, .16), leather, .065, (math.radians(2), 0, 0))
bevel_box("Cabin rear bench back", (CAR_X, -2.67, .71), (1.31, .16, .53), leather, .07, (math.radians(-10), 0, 0))
bevel_box("Cabin rear bench cushion", (CAR_X, -2.49, .46), (1.33, .51, .15), leather, .06)

# Stitched vertical channels and edge piping make the upholstery legible through
# the windshield without using a heavy displacement mesh.
for seat_y, base_z, width, count in ((-1.77, .69, 1.20, 7), (-2.57, .70, 1.16, 6)):
    for index in range(count):
        x = CAR_X - width / 2 + width * index / max(count - 1, 1)
        bpy.ops.curve.primitive_bezier_curve_add(location=(x, seat_y, base_z))
        cord = bpy.context.object
        cord.name = "Cabin bench stitched channel"
        cord.data.dimensions = "3D"
        cord.data.bevel_depth = .006
        cord.data.bevel_resolution = 2
        cord.data.resolution_u = 3
        spline = cord.data.splines[0]
        spline.bezier_points[0].co = (0, 0, -.22)
        spline.bezier_points[1].co = (0, 0, .22)
        for point in spline.bezier_points:
            point.handle_left_type = point.handle_right_type = "AUTO"
        cord.data.materials.append(piping)

# Dashboard, padded top, walnut brightwork and a distinct instrument binnacle.
bevel_box("Cabin full-width dashboard", (CAR_X, -1.43, .82), (1.43, .25, .16), dash, .045)
bevel_box("Cabin padded dash top", (CAR_X, -1.48, .91), (1.39, .31, .075), dash, .035, (math.radians(-4), 0, 0))
bevel_box("Cabin walnut dashboard fascia", (CAR_X, -1.285, .835), (1.22, .026, .075), wood, .014)
bevel_box("Cabin instrument binnacle", (CAR_X - .34, -1.30, .91), (.47, .08, .20), dash, .045)

# Three analog gauges with warm needles, plus radio and glovebox hardware.
for offset, radius in ((-.12, .058), (0, .071), (.13, .055)):
    x = CAR_X - .34 + offset
    cylinder("Cabin analog gauge bezel", (x, -1.251, .91), radius, .026, metal, 36)
    cylinder("Cabin analog gauge face", (x, -1.235, .91), radius * .79, .009, gauge, 36)
    needle = bevel_box("Cabin gauge needle", (x, -1.226, .91), (radius * 1.08, .007, .008), indicator, .003, (0, math.radians(-18), 0))
bevel_box("Cabin radio face", (CAR_X + .20, -1.252, .83), (.26, .025, .09), dash, .014)
for knob_x in (CAR_X + .10, CAR_X + .30):
    cylinder("Cabin radio knob", (knob_x, -1.226, .83), .024, .022, metal, 24)
bevel_box("Cabin glovebox brightwork", (CAR_X + .49, -1.245, .84), (.28, .018, .055), metal, .009)

# Thin-rim period steering wheel, hub and three spokes at the driver's side.
wheel_center = (CAR_X - .36, -1.18, .92)
bpy.ops.mesh.primitive_torus_add(major_radius=.18, minor_radius=.014, major_segments=48, minor_segments=10, location=wheel_center, rotation=(math.pi / 2, 0, 0))
steering = bpy.context.object
steering.name = "Cabin thin-rim steering wheel"
steering.data.materials.append(piping)
cylinder("Cabin steering hub", wheel_center, .052, .055, metal, 32)
for angle in (90, 210, 330):
    radians = math.radians(angle)
    x = wheel_center[0] + math.cos(radians) * .085
    z = wheel_center[2] + math.sin(radians) * .085
    spoke = bevel_box("Cabin steering spoke", (x, wheel_center[1] - .012, z), (.15, .018, .022), metal, .006, (0, -radians, 0))

# Center console, shifter, pedals and rear-view mirror establish real cabin depth.
bevel_box("Cabin center console", (CAR_X, -1.83, .53), (.19, .58, .18), dash, .038)
cylinder("Cabin shifter base", (CAR_X, -1.64, .65), .045, .022, metal, 28, (0, 0, 0))
cylinder("Cabin shifter stalk", (CAR_X, -1.62, .75), .012, .20, metal, 18, (0, 0, 0))
cylinder("Cabin shifter knob", (CAR_X, -1.62, .86), .035, .05, piping, 24, (0, 0, 0))
for pedal_x in (CAR_X - .42, CAR_X - .28):
    bevel_box("Cabin pedal", (pedal_x, -1.49, .37), (.11, .035, .06), metal, .012, (math.radians(-14), 0, 0))
bevel_box("Cabin rear-view mirror housing", (CAR_X, -1.08, 1.16), (.31, .035, .085), dash, .022)
bevel_box("Cabin rear-view mirror glass", (CAR_X, -1.058, 1.16), (.27, .010, .060), mirror, .015)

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
    export_image_quality=88,
    export_image_webp_fallback=False,
)
print(f"PREMIUM_CABIN_EXPORT {output} {output.stat().st_size}")
