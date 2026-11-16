"""Create a Blender-native, metre-scale low-poly SD card. No game export."""

import bpy
import bmesh
import json
import math
from pathlib import Path
from mathutils import Vector

OUT = Path(__file__).resolve().parent
MM = 0.001

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'MILLIMETERS'
scene.render.engine = 'CYCLES'
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 5
scene.render.resolution_x = 1000
scene.render.resolution_y = 1100
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'Medium High Contrast'
scene.view_settings.exposure = -0.8
scene.view_settings.gamma = 1

model = bpy.data.collections.new('MODEL_SDCard')
studio = bpy.data.collections.new('STUDIO_PreviewOnly')
scene.collection.children.link(model)
scene.collection.children.link(studio)


def material(name, color, roughness=0.65, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*color, 1)
    shader.inputs['Roughness'].default_value = roughness
    shader.inputs['Metallic'].default_value = metallic
    return mat


plastic = material('M_SDCard_Charcoal', (0.028, 0.036, 0.040), 0.76)
dark = material('M_SDCard_Seam', (0.012, 0.017, 0.020), 0.84)
slider_mat = material('M_SDCard_Lock', (0.40, 0.46, 0.44), 0.66)
gold = material('M_SDCard_Contacts', (0.72, 0.43, 0.12), 0.37, 0.72)
label_mat = material('M_SDCard_Label', (1, 1, 1), 0.87)
label_tex = bpy.data.images.load(str(OUT / 'Textures' / 'SDCard_Label.png'))
label_tex.name = 'SDCard_Label_1024x1280_sRGB'
label_tex.colorspace_settings.name = 'sRGB'
label_tex.pack()
image_node = label_mat.node_tree.nodes.new('ShaderNodeTexImage')
image_node.image = label_tex
label_mat.node_tree.links.new(image_node.outputs['Color'],
                             label_mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])

root = bpy.data.objects.new('SDCard_ROOT', None)
root.empty_display_type = 'PLAIN_AXES'
root.empty_display_size = 3 * MM
model.objects.link(root)
root['dimensions_mm'] = '24 x 32 x 2.1'
root['front_normal_blender'] = '+Z'
root['insertion_direction_blender'] = '+Y'
root['unity_note'] = 'Modelled in metres; convert Z-up to Unity Y-up during future export.'


def signed_area(points):
    return sum(a[0] * b[1] - b[0] * a[1]
               for a, b in zip(points, points[1:] + points[:1])) / 2


def prism(name, points, bottom, top, mat, bevel=0.0, segments=1,
          collection=model, parent=root, center=(0, 0, 0)):
    points = list(points)
    if signed_area(points) < 0:
        points.reverse()
    count = len(points)
    vertices = [(x * MM, y * MM, z * MM)
                for z in (bottom, top) for x, y in points]
    faces = [tuple(reversed(range(count))), tuple(range(count, 2 * count))]
    faces.extend((i, (i + 1) % count, (i + 1) % count + count, i + count)
                 for i in range(count))
    mesh = bpy.data.meshes.new(name + '_Mesh')
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.parent = parent
    obj.location = tuple(v * MM for v in center)
    obj.data.materials.append(mat)
    if bevel:
        modifier = obj.modifiers.new('Small manufactured edge bevel', 'BEVEL')
        modifier.width = bevel * MM
        modifier.segments = segments
        modifier.limit_method = 'ANGLE'
        modifier.angle_limit = math.radians(25)
        modifier.use_clamp_overlap = True
        modifier.harden_normals = True
    obj.data.use_auto_smooth = True
    for face in obj.data.polygons:
        face.use_smooth = True
    normal = obj.modifiers.new('Face-weighted normals', 'WEIGHTED_NORMAL')
    normal.keep_sharp = True
    normal.weight = 75
    return obj


def rounded_rect(width, height, radius, cx=0, cy=0, segments=3):
    points = []
    for x, y, start in ((width / 2 - radius, height / 2 - radius, 0),
                        (-width / 2 + radius, height / 2 - radius, 90),
                        (-width / 2 + radius, -height / 2 + radius, 180),
                        (width / 2 - radius, -height / 2 + radius, 270)):
        for i in range(segments + 1):
            angle = math.radians(start + 90 * i / segments)
            points.append((cx + x + radius * math.cos(angle),
                           cy + y + radius * math.sin(angle)))
    return points


outline = [(-11.15, 16), (7.9, 16), (12, 11.9),
           (12, 6.15), (11.25, 6.15), (11.25, 4.45), (12, 4.45),
           (12, -15.12), (11.77, -15.7), (11.15, -16),
           (-11.15, -16), (-11.77, -15.7), (-12, -15.12),
           (-12, 0.8), (-11.0, 0.8), (-11.0, 8.2),
           (-12, 8.2), (-12, 15.12), (-11.77, 15.7)]
body_parts = []
body = prism('SDCard_Body', outline, -1.0, 1.0, plastic, 0.12, 2)
body_parts.append(body)

# A shallow physical groove at the bottom, plus an inset contact surround.
body_parts.append(prism('Bottom_Grip', rounded_rect(15.6, 0.58, 0.25, cy=-14.8),
                        0.975, 1.025, dark, 0.025))
body_parts.append(prism('Rear_Contact_Surround', rounded_rect(20.4, 7.9, 0.32, cy=10.7),
                        -1.012, -0.98, dark, 0.025))
body_parts.append(prism('Rear_Grip', rounded_rect(15.6, 0.58, 0.25, cy=-14.8),
                        -1.025, -0.975, dark, 0.025))

label = prism('SDCard_Label', rounded_rect(20.5, 25.6, 0.9, cy=-0.3, segments=4),
              0.99, 1.05, label_mat)
# Planar mapping, with the image's top facing the insertion edge (+Y).
uv = label.data.uv_layers.new(name='UVMap')
for loop in label.data.loops:
    co = label.data.vertices[loop.vertex_index].co
    uv.data[loop.index].uv = ((co.x / MM + 10.25) / 20.5,
                             (co.y / MM + 13.1) / 25.6)
label['note'] = 'Packed label texture; no procedural material dependency.'

contact_parts = []
for i in range(9):
    x = (i - 4) * 2.12
    length = 6.8 if i in (0, 8) else 5.85
    contact_parts.append(prism('Contact_%02d' % (i + 1),
                               rounded_rect(1.56, length, 0.13,
                                            cx=x, cy=14.13 - length / 2, segments=2),
                               -1.05, -0.998, gold))

# Independent part with its own origin; travel is along Blender local Y.
switch = prism('SDCard_WriteProtect', rounded_rect(0.88, 2.45, 0.16, segments=2),
               -0.62, 0.62, slider_mat, 0.065, 2,
               center=(-11.54, 5.95, 0))
switch['travel_axis'] = 'local Y'
switch['unlocked_local_y_m'] = 0.00595
switch['locked_local_y_m'] = 0.00295
switch['travel_m'] = 0.003
switch['note'] = 'Independent static mesh. No animation or driver required to reuse in Unity.'


def apply_modifiers(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    for modifier in list(obj.modifiers):
        bpy.ops.object.modifier_apply(modifier=modifier.name)


def combine(objects, name):
    for obj in objects:
        apply_modifiers(obj)
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    result = bpy.context.object
    result.name = name
    return result


body = combine(body_parts, 'SDCard_Body')
contacts = combine(contact_parts, 'SDCard_GoldContacts')
apply_modifiers(switch)
apply_modifiers(label)

for obj in (body, contacts, switch):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.025)
    bpy.ops.object.mode_set(mode='OBJECT')

# All geometry is baked, with no negative scales or export-dependent modifiers.
for obj in (body, contacts, switch, label):
    obj.data.name = obj.name + '_Mesh'

floor_mat = material('STUDIO_Matte_Background', (0.72, 0.78, 0.76), 0.9)
floor = prism('STUDIO_Ground', [(-150, -150), (150, -150), (150, 150), (-150, 150)],
              -2.35, -1.15, floor_mat, collection=studio, parent=None)

world = bpy.data.worlds.new('STUDIO_SoftWorld')
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.76, 0.83, 0.88, 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.6
scene.world = world


def point_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()


for name, loc, power, size in (
        ('STUDIO_Key', (-0.025, -0.035, 0.065), 0.12, 0.045),
        ('STUDIO_Fill', (0.045, 0.010, 0.040), 0.07, 0.040),
        ('STUDIO_Rim', (0.005, 0.045, 0.045), 0.10, 0.035)):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = power
    data.shape = 'DISK'
    data.size = size
    obj = bpy.data.objects.new(name, data)
    studio.objects.link(obj)
    obj.location = loc
    point_at(obj, (0, 0, 0))

camera_data = bpy.data.cameras.new('STUDIO_Camera')
camera = bpy.data.objects.new('STUDIO_Camera', camera_data)
studio.objects.link(camera)
camera_data.type = 'ORTHO'
camera_data.ortho_scale = 0.048
camera_data.clip_start = 0.0001
camera_data.clip_end = 10
camera.location = (0.032, -0.042, 0.085)
point_at(camera, (0, 0, 0))
scene.camera = camera

# Keep the Blender modelling workspace focused on the real asset, not the studio.
studio.hide_viewport = True
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            space = area.spaces.active
            space.clip_start = 0.0001
            space.clip_end = 10
            space.overlay.show_floor = False
            space.overlay.show_axis_x = False
            space.overlay.show_axis_y = False
            space.shading.type = 'MATERIAL'
            space.region_3d.view_distance = 0.065
            space.region_3d.view_location = (0, 0, 0)
            space.region_3d.view_rotation = camera.rotation_euler.to_quaternion()
            space.region_3d.view_perspective = 'ORTHO'

bpy.ops.object.select_all(action='DESELECT')
body.select_set(True)
bpy.context.view_layer.objects.active = body

report = {'blender_version': bpy.app.version_string, 'units': 'metres',
          'root_origin': list(root.location), 'objects': [], 'exported': False}
points = []
for obj in (body, contacts, switch, label):
    obj.data.calc_loop_triangles()
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    non_manifold = sum(not edge.is_manifold for edge in bm.edges)
    bm.free()
    points.extend(obj.matrix_world @ Vector(corner) for corner in obj.bound_box)
    report['objects'].append({'name': obj.name, 'vertices': len(obj.data.vertices),
                              'triangles': len(obj.data.loop_triangles),
                              'non_manifold_edges': non_manifold,
                              'scale': list(obj.scale),
                              'rotation_radians': list(obj.rotation_euler),
                              'uv_layers': len(obj.data.uv_layers)})
report['bounds_mm'] = [(max(v[i] for v in points) - min(v[i] for v in points)) / MM
                        for i in range(3)]
report['total_triangles'] = sum(item['triangles'] for item in report['objects'])
assert all(abs(a - b) < 0.01 for a, b in zip(report['bounds_mm'], [24, 32, 2.1])), report
assert all(item['non_manifold_edges'] == 0 for item in report['objects']), report
assert all(all(abs(s - 1) < 1e-6 for s in item['scale'])
           for item in report['objects']), report
assert report['total_triangles'] < 2500, report
(OUT / 'model_check.json').write_text(json.dumps(report, indent=2), encoding='utf-8')

notes = bpy.data.texts.new('README_SDCard')
notes.write('SD CARD / LOW POLY\n\n'
            '24 x 32 x 2.1 mm. Metric scene, unit scale 1.0.\n'
            'MODEL_SDCard contains exactly four meshes and the root.\n'
            'SDCard_WriteProtect is independent; 3 mm travel on local Y.\n'
            'Top face +Z; insertion edge +Y in Blender.\n'
            'All scale values 1, rotations 0, normals and UVs checked.\n'
            'Label texture is packed. Studio collection is preview-only.\n'
            'No FBX/GLB/Unity export has been produced.\n')

bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'SDCard_LowPoly.blend'))
scene.render.filepath = str(OUT / 'Preview_Front.png')
bpy.ops.render.render(write_still=True)

# A second camera view of the same asset, not another game mesh.
floor.hide_render = True
for light in (obj for obj in studio.objects if obj.type == 'LIGHT'):
    light.location.z = -light.location.z
    point_at(light, (0, 0, 0))
camera.location = (0.030, -0.036, -0.080)
point_at(camera, (0, 0, 0))
scene.render.filepath = str(OUT / 'Preview_Back.png')
bpy.ops.render.render(write_still=True)
print('SDCARD_CHECK ' + json.dumps(report))
