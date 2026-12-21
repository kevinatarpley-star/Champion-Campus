"""Add an authored PBR architectural shell to the isolated hero bay.

This stage uses the project's existing CC0 wall and floor scans to build a
complete local albedo/normal/roughness/AO material set. The visible west wall
gets true recessed mortar joints at real CMU dimensions, and the slab gets a
separate PBR finish beneath the already baked contact pass.
"""
from pathlib import Path
import bpy
import math
import sys


ROOT = Path(__file__).resolve().parent
args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
source = Path(args[0]).resolve() if args else ROOT / "assets" / "garage-a-bay-01.hero.raw.glb"
output = Path(args[1]).resolve() if len(args) > 1 else ROOT / "assets" / "garage-a-bay-01.architecture.raw.glb"
material_root = ROOT / "materials"
output.parent.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(source), merge_vertices=False)
scene = bpy.context.scene


def load_image(name, non_color=False):
    image = bpy.data.images.load(str(material_root / name), check_existing=True)
    image.colorspace_settings.name = "Non-Color" if non_color else "sRGB"
    return image


def gltf_output_group():
    group = bpy.data.node_groups.get("glTF Material Output")
    if group is None:
        group = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
        group.interface.new_socket(name="Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
    return group


def pbr_material(name, prefix, roughness=.8, normal_strength=.7):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = nodes.get("Principled BSDF")

    albedo = nodes.new("ShaderNodeTexImage")
    albedo.name = f"{name} albedo"
    albedo.image = load_image(f"{prefix}-albedo.webp")
    links.new(albedo.outputs["Color"], shader.inputs["Base Color"])

    rough = nodes.new("ShaderNodeTexImage")
    rough.name = f"{name} roughness"
    rough.image = load_image(f"{prefix}-roughness.webp", True)
    links.new(rough.outputs["Color"], shader.inputs["Roughness"])
    shader.inputs["Roughness"].default_value = roughness

    normal_tex = nodes.new("ShaderNodeTexImage")
    normal_tex.name = f"{name} normal"
    normal_tex.image = load_image(f"{prefix}-normal.webp", True)
    normal = nodes.new("ShaderNodeNormalMap")
    normal.inputs["Strength"].default_value = normal_strength
    links.new(normal_tex.outputs["Color"], normal.inputs["Color"])
    links.new(normal.outputs["Normal"], shader.inputs["Normal"])

    ao = nodes.new("ShaderNodeTexImage")
    ao.name = f"{name} occlusion"
    ao.image = load_image(f"{prefix}-ao.webp", True)
    output_group = nodes.new("ShaderNodeGroup")
    output_group.node_tree = gltf_output_group()
    links.new(ao.outputs["Color"], output_group.inputs["Occlusion"])
    return mat


def simple_material(name, color, metallic=0, roughness=.5):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metallic
    shader.inputs["Roughness"].default_value = roughness
    return mat


wall_mat = pbr_material("Premium navy CMU PBR", "navy-block", .82, .72)
floor_mat = pbr_material("Premium shop floor PBR", "shop-floor", .73, .58)
red_trim = simple_material("Architectural Champion red anodized trim", (.48, .008, .014), .78, .19)
black_trim = simple_material("Architectural blackened steel", (.012, .018, .023), .86, .26)
white_epoxy = simple_material("Bay line white epoxy", (.77, .80, .81), .02, .48)


def box(name, location, dimensions, mat, bevel=.012):
    bpy.ops.mesh.primitive_cube_add(location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        modifier = obj.modifiers.new("Architectural edge", "BEVEL")
        modifier.width = bevel
        modifier.segments = 3
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    obj.data.materials.append(mat)
    return obj


def scale_uv(obj, u_scale, v_scale):
    uv_layer = obj.data.uv_layers.active
    if uv_layer:
        for loop in uv_layer.data:
            loop.uv.x *= u_scale
            loop.uv.y *= v_scale


# PBR slab overlay. The contact-AO decal and trench drain remain above it.
bpy.ops.mesh.primitive_plane_add(size=2, location=(-20.75, -3.95, .006))
floor = bpy.context.object
floor.name = "Authored Bay 01 PBR floor slab"
floor.dimensions = (7.35, 13.05, 1)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
floor.data.materials.append(floor_mat)
scale_uv(floor, 4.5, 7.5)

# Real 400 x 200 mm running-bond CMU relief. All blocks are one indexed mesh,
# with a chamfered front surface and the inherited wall acting as recessed mortar.
wall_x_back, wall_x_face = -24.465, -24.405
y_min, y_max = -10.35, 2.60
z_min, z_max = .20, 3.72
block_length, block_height, joint = .40, .20, .012
vertices, faces, uvs = [], [], []


def add_face(points, face_uv):
    base = len(vertices)
    vertices.extend(points)
    faces.append(tuple(range(base, base + len(points))))
    uvs.append(face_uv)


rows = math.ceil((z_max - z_min) / block_height)
for row in range(rows):
    z0 = z_min + row * block_height
    z1 = min(z0 + block_height, z_max)
    offset = block_length * .5 if row % 2 else 0
    column = -1
    while True:
        y0 = y_min + column * block_length + offset
        y1 = y0 + block_length
        column += 1
        if y0 >= y_max:
            break
        if y1 <= y_min:
            continue
        y0, y1 = max(y0, y_min), min(y1, y_max)
        inset = joint * .5
        fy0, fy1 = y0 + inset, y1 - inset
        fz0, fz1 = z0 + inset, z1 - inset
        # Front and four chamfer surfaces. UV scale matches the source scan's
        # four-block by six-course repeat (1.6 x 1.2 m).
        def uv(y, z):
            return ((y - y_min) / 1.6, (z - z_min) / 1.2)
        add_face([(wall_x_face, fy0, fz0), (wall_x_face, fy1, fz0), (wall_x_face, fy1, fz1), (wall_x_face, fy0, fz1)],
                 [uv(fy0, fz0), uv(fy1, fz0), uv(fy1, fz1), uv(fy0, fz1)])
        add_face([(wall_x_back, y0, z0), (wall_x_back, y1, z0), (wall_x_face, fy1, fz0), (wall_x_face, fy0, fz0)],
                 [uv(y0, z0), uv(y1, z0), uv(fy1, fz0), uv(fy0, fz0)])
        add_face([(wall_x_back, y1, z0), (wall_x_back, y1, z1), (wall_x_face, fy1, fz1), (wall_x_face, fy1, fz0)],
                 [uv(y1, z0), uv(y1, z1), uv(fy1, fz1), uv(fy1, fz0)])
        add_face([(wall_x_back, y1, z1), (wall_x_back, y0, z1), (wall_x_face, fy0, fz1), (wall_x_face, fy1, fz1)],
                 [uv(y1, z1), uv(y0, z1), uv(fy0, fz1), uv(fy1, fz1)])
        add_face([(wall_x_back, y0, z1), (wall_x_back, y0, z0), (wall_x_face, fy0, fz0), (wall_x_face, fy0, fz1)],
                 [uv(y0, z1), uv(y0, z0), uv(fy0, fz0), uv(fy0, fz1)])

mesh = bpy.data.meshes.new("Running-bond CMU with recessed joints")
mesh.from_pydata(vertices, [], faces)
mesh.materials.append(wall_mat)
wall = bpy.data.objects.new("Authored Champion navy CMU wall", mesh)
scene.collection.objects.link(wall)
uv_layer = mesh.uv_layers.new(name="UVMap")
for polygon, face_uv in zip(mesh.polygons, uvs):
    for loop_index, coordinate in zip(polygon.loop_indices, face_uv):
        uv_layer.data[loop_index].uv = coordinate
mesh.update()

# Architectural reveals, cove and clearstory framing establish believable scale.
wall_center_y = (y_min + y_max) * .5
wall_length = y_max - y_min
box("West wall black cove base", (-24.35, wall_center_y, .105), (.12, wall_length, .21), black_trim, .018)
box("West wall red aluminum reveal", (-24.34, wall_center_y, 2.20), (.13, wall_length, .072), red_trim, .018)
box("Clearstory black sill", (-24.34, wall_center_y, 3.79), (.16, wall_length, .16), black_trim, .016)
for y in (-9.7, -7.55, -5.40, -3.25, -1.10, 1.05):
    box("Clearstory vertical mullion", (-24.33, y, 4.62), (.14, .10, 1.62), black_trim, .012)

# Crisp epoxy markings replace the hidden inherited slab lines.
box("Bay 01 right epoxy line", (-17.28, -3.95, .018), (.055, 13.0, .018), white_epoxy, .004)
box("Bay 01 rear epoxy line", (-20.78, 2.47, .018), (6.95, .055, .018), white_epoxy, .004)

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
print(f"PREMIUM_ARCHITECTURE_EXPORT {output} {output.stat().st_size}")
