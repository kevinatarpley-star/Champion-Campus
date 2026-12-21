"""Render a licensed vehicle candidate at visitor eye level before intake.

This is an internal visual rejection test, not evidence that the interactive
bay has passed. Run after decoding meshopt when Blender's importer requires it:
  blender -b --factory-startup -P premium-bay/candidate-render.py -- MODEL.glb OUTPUT.jpg
"""
from pathlib import Path
from mathutils import Vector
import bpy
import sys


args = sys.argv[sys.argv.index("--") + 1 :]
if len(args) != 2:
    raise SystemExit("Pass MODEL.glb and OUTPUT.jpg after --")

source = Path(args[0]).resolve()
output = Path(args[1]).resolve()
output.parent.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source), merge_vertices=False)
scene = bpy.context.scene
meshes = [obj for obj in scene.objects if obj.type == "MESH"]
if not meshes:
    raise RuntimeError("Candidate contains no mesh objects")

# Normalize the package origin without changing its authored dimensions.
corners = []
for obj in meshes:
    corners.extend(obj.matrix_world @ Vector(corner) for corner in obj.bound_box)
minimum = Vector(tuple(min(point[axis] for point in corners) for axis in range(3)))
maximum = Vector(tuple(max(point[axis] for point in corners) for axis in range(3)))
center = (minimum + maximum) * 0.5
for root in [obj for obj in scene.objects if obj.parent is None]:
    root.location -= Vector((center.x, center.y, minimum.z))

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 12
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 4
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 2
scene.render.resolution_x = 720
scene.render.resolution_y = 450
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 94
scene.render.film_transparent = False
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = 0.25

world = bpy.data.worlds.new("Candidate review world")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.035, 0.055, 0.073, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.32
scene.world = world

floor_material = bpy.data.materials.new("Neutral review floor")
floor_material.diffuse_color = (0.085, 0.095, 0.105, 1)
floor_material.roughness = 0.62
bpy.ops.mesh.primitive_plane_add(size=24, location=(0, 0, -0.015))
floor = bpy.context.object
floor.data.materials.append(floor_material)


def area(name, location, energy, size, color, target):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.shape = "DISK"
    data.size = size
    data.color = color
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
    return obj


area("Large softbox", (3.6, 2.8, 5.8), 1050, 4.2, (1.0, 0.83, 0.67), (0, 0, 0.7))
area("Cool window", (-4.0, 1.4, 3.4), 850, 3.2, (0.62, 0.78, 1.0), (0, 0, 0.65))
area("Rear rim", (1.3, -4.8, 2.5), 700, 2.4, (1.0, 0.35, 0.25), (0, 0, 0.65))

camera_data = bpy.data.cameras.new("Visitor eye-level review")
camera_data.lens = 48
camera = bpy.data.objects.new("Visitor eye-level review", camera_data)
scene.collection.objects.link(camera)
camera.location = (4.9, 6.6, 1.48)
target = Vector((0, 0.25, 0.72))
camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = camera

scene.render.filepath = str(output)
bpy.ops.render.render(write_still=True)
print(
    "CANDIDATE_RENDER",
    source,
    output,
    f"meshes={len(meshes)}",
    f"materials={len(bpy.data.materials) - 1}",
    f"dimensions={tuple(round(value, 3) for value in (maximum - minimum))}",
)
