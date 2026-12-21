"""Replace Bay 01's flat ceiling strips with authored suspended LED fixtures."""
import bmesh
import bpy
import sys
from pathlib import Path

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
if len(args) != 2:
    raise SystemExit("usage: blender -b -P upgrade-lighting.py -- input.glb output.glb")
source, output = map(lambda value: Path(value).resolve(), args)
bpy.ops.import_scene.gltf(filepath=str(source))

# Remove the old luminous ceiling faces across the complete visitor sightline:
# Bay 01 plus the adjacent background bay visible from the locked camera. The
# surrounding garage shell, signs and Malibu lamps remain unchanged.
removed = 0
for obj in [item for item in bpy.context.scene.objects if item.type == "MESH"]:
    if not any(material and material.name.startswith("LED ") for material in obj.data.materials):
        continue
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    doomed = []
    for face in mesh.faces:
        material = obj.data.materials[face.material_index] if face.material_index < len(obj.data.materials) else None
        center = obj.matrix_world @ face.calc_center_median()
        if material and material.name.startswith("LED ") and -24.8 < center.x < -11.4 and -10.7 < center.y < 3.0 and center.z > 5.0:
            doomed.append(face)
    removed += len(doomed)
    if doomed:
        bmesh.ops.delete(mesh, geom=doomed, context="FACES")
        mesh.to_mesh(obj.data)
        obj.data.update()
    mesh.free()


def material(name, color, metallic=0.0, roughness=0.5, emission=None, strength=0.0):
    result = bpy.data.materials.new(name)
    result.use_nodes = True
    shader = result.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    if emission:
        emission_input = shader.inputs.get("Emission Color") or shader.inputs.get("Emission")
        strength_input = shader.inputs.get("Emission Strength")
        emission_input.default_value = (*emission, 1)
        if strength_input:
            strength_input.default_value = strength
    return result


housing_mat = material("Bay 01 linear fixture black powder coat", (.012, .017, .021), .72, .24)
reflector_mat = material("Bay 01 linear fixture reflector", (.62, .67, .70), .82, .22)
diffuser_mat = material("Bay 01 opal practical diffuser", (.82, .89, .91), .05, .32, (1.0, .88, .70), 2.35)
cable_mat = material("Bay 01 suspension cable", (.018, .021, .023), .78, .32)


def box(name, location, dimensions, mat, bevel=.012):
    bpy.ops.mesh.primitive_cube_add(location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        modifier = obj.modifiers.new("Fabricated edge", "BEVEL")
        modifier.width = bevel
        modifier.segments = 2
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    obj.data.materials.append(mat)
    return obj


def cylinder(name, location, radius, depth, mat, vertices=16):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    bevel = obj.modifiers.new("Fabricated edge", "BEVEL")
    bevel.width = min(radius * .18, .008)
    bevel.segments = 2
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    return obj


fixture_count = 0
for row_x in (-23.25, -20.75, -18.25, -15.75, -13.25):
    for center_y in (-7.10, -2.75):
        fixture_count += 1
        prefix = f"Bay 01 suspended practical {fixture_count:02d}"
        box(f"{prefix} housing", (row_x, center_y, 5.78), (.24, 2.58, .14), housing_mat, .025)
        box(f"{prefix} reflector", (row_x, center_y, 5.695), (.31, 2.44, .035), reflector_mat, .012)
        box(f"{prefix} opal lens", (row_x, center_y, 5.665), (.19, 2.31, .045), diffuser_mat, .018)
        for end_y in (center_y - 1.255, center_y + 1.255):
            box(f"{prefix} end cap", (row_x, end_y, 5.765), (.285, .07, .16), housing_mat, .016)
        for hanger_y in (center_y - .84, center_y + .84):
            cylinder(f"{prefix} cable", (row_x, hanger_y, 6.20), .008, .78, cable_mat, 12)
            cylinder(f"{prefix} ceiling rose", (row_x, hanger_y, 6.595), .047, .035, housing_mat, 16)

bpy.ops.export_scene.gltf(
    filepath=str(output),
    export_format="GLB",
    export_yup=True,
    export_apply=True,
    export_lights=False,
    export_cameras=False,
    export_image_quality=90,
)
print(f"PREMIUM_BAY_LIGHTING removed_faces={removed} fixtures={fixture_count} output={output} bytes={output.stat().st_size}")
