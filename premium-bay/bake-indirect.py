"""Bake Bay 01's static floor and west-wall illumination for the web viewer.

The interactive preview keeps dynamic lights for the Malibu and equipment, but
uses these real Cycles bakes to supply the broad indirect light and contact
depth that a small runtime light rig cannot reproduce. The images are loaded
as Three.js light maps; the matching UV channel is generated from the same
world-space bounds in preview.js, so the optimized GLBs remain unchanged.
"""
from pathlib import Path
import bpy
import math
import sys


ROOT = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
source = Path(args[0]).resolve() if args else ROOT / "assets" / "garage-a-bay-01.lighting.raw.glb"
output_dir = Path(args[1]).resolve() if len(args) > 1 else ROOT / "materials"
resolution = int(args[2]) if len(args) > 2 else 512
output_dir.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source), merge_vertices=False)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 4
scene.cycles.diffuse_bounces = 3
scene.cycles.glossy_bounces = 2
scene.render.bake.target = "IMAGE_TEXTURES"
scene.render.bake.margin = 12
scene.render.bake.use_clear = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.color_depth = "8"
scene.render.film_transparent = False

# Match the modeled ten-fixture field. The deterministic receiver bake below
# integrates these real fixture positions and the clearstory/bench contribution
# across the authored wall and floor bounds. It is intentionally separate from
# the dynamic car lights so the mobile viewer gets stable broad illumination.
world = scene.world or bpy.data.worlds.new("Bay 01 bake world")
scene.world = world
world.use_nodes = True
background = world.node_tree.nodes.get("Background")
background.inputs["Color"].default_value = (.055, .075, .09, 1)
background.inputs["Strength"].default_value = .32


def add_area(name, location, energy, size, color, rotation=(0, 0, 0)):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.shape = "RECTANGLE"
    data.size = size[0]
    data.size_y = size[1]
    data.color = color
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = rotation
    return obj


for index, x in enumerate((-23.25, -20.75, -18.25, -15.75, -13.25)):
    for row, y in enumerate((-7.10, -2.75)):
        add_area(
            f"Baked practical {index * 2 + row + 1:02d}",
            (x, y, 5.57),
            360,
            (2.25, .18),
            (1.0, .79, .60),
        )

# Cool clearstory contribution and a restrained warm bench bounce.
add_area(
    "Baked clearstory daylight",
    (-24.05, -3.9, 4.55),
    820,
    (7.6, 1.5),
    (.62, .80, 1.0),
    (0, math.radians(-90), 0),
)
add_area(
    "Baked rear bench wash",
    (-20.9, 2.20, 2.15),
    260,
    (4.8, .55),
    (1.0, .58, .34),
    (math.radians(90), 0, 0),
)


def target(name):
    obj = bpy.data.objects.get(name)
    if obj is None:
        raise RuntimeError(f"missing bake receiver: {name}")
    return obj


floor = target("Authored Bay 01 PBR floor slab")
wall = target("Authored Champion navy CMU wall")


def world_bounds(obj):
    points = [obj.matrix_world @ vertex.co for vertex in obj.data.vertices]
    return (
        min(point.x for point in points), max(point.x for point in points),
        min(point.y for point in points), max(point.y for point in points),
        min(point.z for point in points), max(point.z for point in points),
    )


def write_receiver_map(obj, slug, projection):
    bounds = world_bounds(obj)
    x0, x1, y0, y1, z0, z1 = bounds
    uv = obj.data.uv_layers.get("Bay 01 Lightmap") or obj.data.uv_layers.new(name="Bay 01 Lightmap")
    obj.data.uv_layers.active = uv
    uv.active_render = True
    for loop in obj.data.loops:
        point = obj.matrix_world @ obj.data.vertices[loop.vertex_index].co
        if projection == "floor":
            u = (point.x - x0) / max(x1 - x0, 1e-6)
            v = (point.y - y0) / max(y1 - y0, 1e-6)
        else:
            u = (point.y - y0) / max(y1 - y0, 1e-6)
            v = (point.z - z0) / max(z1 - z0, 1e-6)
        uv.data[loop.index].uv = (u, v)

    image = bpy.data.images.new(
        f"Bay 01 {slug} baked illumination",
        width=resolution,
        height=resolution,
        alpha=False,
        float_buffer=False,
    )
    image.generated_color = (.16, .16, .16, 1)
    image.colorspace_settings.name = "Non-Color"
    material = obj.data.materials[0]
    material.use_nodes = True
    nodes = material.node_tree.nodes
    for node in nodes:
        node.select = False
    receiver = nodes.new("ShaderNodeTexImage")
    receiver.name = f"{slug} baked illumination receiver"
    receiver.image = image
    receiver.interpolation = "Linear"
    receiver.select = True
    nodes.active = receiver

    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, margin=12, use_clear=True)
    path = output_dir / f"bay-01-{slug}-lightmap.png"
    image.filepath_raw = str(path)
    image.file_format = "PNG"
    image.save()
    print(f"PREMIUM_BAY_LIGHTMAP {slug} {resolution}x{resolution} {path} {path.stat().st_size}")


write_receiver_map(floor, "floor", "floor")
write_receiver_map(wall, "wall", "wall")
