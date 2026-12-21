"""Extract a browser-sized Bay 01 prototype from the Garage A interchange GLB.

This is an isolated visual-pipeline experiment. It never writes production files.
Run with Blender 4.3 or newer:
  blender -b --factory-startup -P premium-bay/build.py -- SOURCE.glb
"""
from pathlib import Path
import bpy
import sys


ROOT = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index("--") + 1 :]
if not args:
    raise SystemExit("Pass the source Garage A GLB and optional decoded candidate GLB after --")

source = Path(args[0]).resolve()
candidate = Path(args[1]).resolve() if len(args) > 1 else None
output = ROOT / "assets" / "garage-a-bay-01.raw.glb"
output.parent.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source), merge_vertices=False)

# Keep the complete architectural shell and one detailed working-bay loadout.
# Removing the office floors, helicopter, forecourt, seven lifts and three cars
# makes the test representative of an on-demand mobile bay LOD.
keep = {"01 Garage A", "Lift 1"}
if candidate is None:
    keep.add("Car 1 Fastback")
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj.name not in keep:
        bpy.data.objects.remove(obj, do_unlink=True)

candidate_objects = []
if candidate is not None:
    before = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(candidate), merge_vertices=False)
    candidate_objects = [obj for obj in bpy.context.scene.objects if obj not in before]
    candidate_meshes = [obj for obj in candidate_objects if obj.type == "MESH"]
    if not candidate_meshes:
        raise RuntimeError("Candidate contains no mesh objects")

    # Preserve authored 4.82 x 1.83 m dimensions. Align its tire contact and
    # center with the removed procedural car between Lift 1's posts.
    from mathutils import Vector

    corners = []
    for obj in candidate_meshes:
        corners.extend(obj.matrix_world @ Vector(corner) for corner in obj.bound_box)
    minimum = Vector(tuple(min(point[axis] for point in corners) for axis in range(3)))
    maximum = Vector(tuple(max(point[axis] for point in corners) for axis in range(3)))
    center = (minimum + maximum) * 0.5
    offset = Vector((-21.0 - center.x, -1.94 - center.y, 0.006 - minimum.z))
    roots = [obj for obj in candidate_objects if obj.parent not in candidate_objects]
    for root in roots:
        root.location += offset
    if roots:
        roots[0].name = "Licensed 1965 Chevrolet Malibu - Joko_P"

bpy.ops.object.select_all(action="DESELECT")
selected = []
for name in keep:
    obj = bpy.data.objects.get(name)
    if obj is None:
        raise RuntimeError(f"Source is missing expected object: {name}")
    obj.select_set(True)
    selected.append(obj)
for obj in candidate_objects:
    obj.select_set(True)
    selected.append(obj)
bpy.context.view_layer.objects.active = selected[0]

bpy.ops.export_scene.gltf(
    filepath=str(output),
    export_format="GLB",
    use_selection=True,
    export_apply=True,
    export_cameras=False,
    export_lights=False,
    export_yup=True,
    export_image_format="WEBP",
    export_image_quality=82,
    export_image_webp_fallback=False,
)
print(f"PREMIUM_BAY_EXPORT {output} {output.stat().st_size}")
