"""Render the identical Garage A visitor camera for an internal quality gate.

This produces an offline diagnostic only. It is never a substitute for testing
the actual interactive WebGL view.
"""
from pathlib import Path
from mathutils import Vector
import bpy
import sys


ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
MODEL = Path(args[0]).resolve() if args else ROOT / "assets" / "garage-a-bay-01.raw.glb"
if not MODEL.exists():
    raise SystemExit(f"Quality-gate model not found: {MODEL}")
OUTPUT = Path(args[1]).resolve() if len(args) > 1 else ROOT / "qa" / "bay-01-material-check.jpg"
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(MODEL), merge_vertices=False)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 32
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 3
scene.cycles.diffuse_bounces = 1
scene.cycles.glossy_bounces = 2
scene.render.resolution_x = 720
scene.render.resolution_y = 467
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 93
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = 0.35


def image(name, non_color=False):
    result = bpy.data.images.load(str(REPO / "mats" / name), check_existing=True)
    if non_color:
        result.colorspace_settings.name = "Non-Color"
    return result


for material in bpy.data.materials:
    if not material.use_nodes:
        continue
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    shader = next((node for node in nodes if node.type == "BSDF_PRINCIPLED"), None)
    if shader is None:
        continue
    if material.name.startswith("Champion cinderblock"):
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = image("block-height.jpg", True)
        tex.extension = "REPEAT"
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.48
        bump.inputs["Distance"].default_value = 0.025
        links.new(tex.outputs["Color"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], shader.inputs["Normal"])
        shader.inputs["Roughness"].default_value = 0.78
    elif material.name.startswith("Shop floor"):
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = image("floor-rough.jpg", True)
        tex.extension = "REPEAT"
        links.new(tex.outputs["Color"], shader.inputs["Roughness"])
        shader.inputs["Metallic"].default_value = 0.04
    elif material.name.startswith("Car paint") or material.name == "Car_Paint":
        shader.inputs["Roughness"].default_value = 0.16
        shader.inputs["Metallic"].default_value = 0.54
        shader.inputs["Coat Weight"].default_value = 0.84
        shader.inputs["Coat Roughness"].default_value = 0.07
    elif material.name.startswith("Car glass"):
        shader.inputs["Roughness"].default_value = 0.07
        shader.inputs["Metallic"].default_value = 0.18
        shader.inputs["Alpha"].default_value = 0.34
        material.surface_render_method = "DITHERED"

world = bpy.data.worlds.new("Premium bay world")
world.use_nodes = True
scene.world = world
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.095, 0.13, 0.17, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.34


def area(name, location, energy, size, color):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.shape = "RECTANGLE"
    data.size = size
    data.size_y = 3.4
    data.color = color
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (0, 0, 0)
    return obj


for x in (-21, -15):
    area("Ceiling task light", (x, -1.5, 6.25), 780, 4.6, (1.0, 0.82, 0.62))
area("Front fill", (-21, -9.5, 3.4), 940, 4.0, (0.72, 0.84, 1.0)).rotation_euler = (1.12, 0, 0)

sun_data = bpy.data.lights.new("Daylight", "SUN")
sun_data.energy = 2.4
sun_data.color = (1.0, 0.78, 0.58)
sun = bpy.data.objects.new("Daylight", sun_data)
scene.collection.objects.link(sun)
sun.rotation_euler = (0.72, -0.35, -0.86)

camera_data = bpy.data.cameras.new("Eye-level quality gate")
camera_data.lens = 24
camera = bpy.data.objects.new("Eye-level quality gate", camera_data)
scene.collection.objects.link(camera)
camera.location = (-18.92, -10.95, 1.44)
target = Vector((-20.9, -4.24, 1.75))
camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = camera

scene.render.filepath = str(OUTPUT)
bpy.ops.render.render(write_still=True)
print(f"PREMIUM_BAY_RENDER {OUTPUT} {OUTPUT.stat().st_size}")
