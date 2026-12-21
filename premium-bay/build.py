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
    raise SystemExit("Pass the source Garage A GLB after --")

source = Path(args[0]).resolve()
output = ROOT / "assets" / "garage-a-bay-01.raw.glb"
output.parent.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source), merge_vertices=False)

# Keep the complete architectural shell and one detailed working-bay loadout.
# Removing the office floors, helicopter, forecourt, seven lifts and three cars
# makes the test representative of an on-demand mobile bay LOD.
keep = {"01 Garage A", "Car 1 Fastback", "Lift 1"}
for obj in list(bpy.context.scene.objects):
    if obj.type == "MESH" and obj.name not in keep:
        bpy.data.objects.remove(obj, do_unlink=True)

bpy.ops.object.select_all(action="DESELECT")
selected = []
for name in keep:
    obj = bpy.data.objects.get(name)
    if obj is None:
        raise RuntimeError(f"Source is missing expected object: {name}")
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
