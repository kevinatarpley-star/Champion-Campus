"""Bake a local, car-free reflection panorama for the interactive hero bay.

The panorama is rendered from the Malibu's center against the same authored
architecture and practical-light rig as the locked visitor-camera diagnostic.
It is a lighting input for the live WebGL materials, not a presentation still.
"""
from pathlib import Path
import bpy
import sys


ROOT = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
MODEL = Path(args[0]).resolve() if args else ROOT / "assets" / "garage-a-bay-01.architecture.raw.glb"
OUTPUT = Path(args[1]).resolve() if len(args) > 1 else ROOT / "materials" / "bay-01-reflection.jpg"
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(MODEL), merge_vertices=False)
scene = bpy.context.scene

# The vehicle must receive the probe, not appear inside its own reflections.
car_materials = {
    "Chrome", "Black_PlasticMetal", "White_PlasticMetal", "Red_PlasticMetal",
    "Car_Paint", "Glass_Red_Distorted", "Bolt_Chrome", "Mirrors",
    "Undercarriage", "Reflector", "Headlights", "Chrome_Darker",
    "Glass_Orange_Distorted", "Headlights_Glass_Distorted_Rear",
    "Bolt_Chrome_Darker", "Tires", "Tires_Yellow", "Window_Glass_Clear",
}
hidden = 0
for obj in bpy.data.objects:
    if obj.type != "MESH":
        continue
    names = {material.name for material in obj.data.materials if material}
    if names & car_materials:
        obj.hide_render = True
        hidden += 1

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 24
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 3
scene.cycles.diffuse_bounces = 1
scene.cycles.glossy_bounces = 2
scene.render.resolution_x = 1024
scene.render.resolution_y = 512
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 94
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = 0.35

world = bpy.data.worlds.new("Premium bay probe world")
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

camera_data = bpy.data.cameras.new("Bay 01 reflection probe")
camera_data.type = "PANO"
camera_data.panorama_type = "EQUIRECTANGULAR"
camera = bpy.data.objects.new("Bay 01 reflection probe", camera_data)
scene.collection.objects.link(camera)
camera.location = (-20.9, -4.24, 1.35)
camera.rotation_euler = (0, 0, 0)
scene.camera = camera

scene.render.filepath = str(OUTPUT)
bpy.ops.render.render(write_still=True)
print(f"PREMIUM_BAY_PROBE {OUTPUT} {OUTPUT.stat().st_size} hidden_vehicle_meshes={hidden}")
