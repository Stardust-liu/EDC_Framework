"""Blender 2.92 native low-poly zoom lens, with one continuous zoom control.

No exporter, Unity scene edit, or external Python add-on is required.
"""
import bpy
import bmesh
import json
import math
from pathlib import Path
from mathutils import Vector

OUT = Path(__file__).resolve().parent
NATIVE_FILE = 'ZoomLens_LowPoly_v2.blend'
MM = 0.001
TAU = 2 * math.pi
FRONT = -math.pi / 2
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1
scene.unit_settings.length_unit = 'MILLIMETERS'
scene.render.engine = 'CYCLES'
scene.cycles.samples = 40
scene.cycles.max_bounces = 5
scene.cycles.use_denoising = True
scene.render.resolution_x = 1100
scene.render.resolution_y = 1100
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'Medium High Contrast'
scene.view_settings.exposure = -0.8
scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = 101

model = bpy.data.collections.new('MODEL_ZoomLens')
studio = bpy.data.collections.new('STUDIO_PreviewOnly')
scene.collection.children.link(model)
scene.collection.children.link(studio)


def mat(name, color, rough=0.7, metal=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.diffuse_color = (*color, 1)
    node = m.node_tree.nodes['Principled BSDF']
    node.inputs['Base Color'].default_value = (*color, 1)
    node.inputs['Roughness'].default_value = rough
    node.inputs['Metallic'].default_value = metal
    return m


ivory = mat('M_Lens_Ivory', (0.73, 0.71, 0.64), 0.78)
rubber = mat('M_Lens_Rubber', (0.028, 0.036, 0.040), 0.82)
dark = mat('M_Lens_Seams', (0.012, 0.017, 0.020), 0.78)
green = mat('M_Lens_GreenAccent', (0.10, 0.34, 0.10), 0.63)
steel = mat('M_Lens_MountMetal', (0.34, 0.38, 0.39), 0.4, 0.7)
gold = mat('M_Lens_Contacts', (0.72, 0.43, 0.12), 0.37, 0.72)
glass = mat('M_Lens_GlassCoating', (0.018, 0.065, 0.078), 0.18, 0.65)
coating = mat('M_Lens_CoatingRings', (0.028, 0.090, 0.100), 0.25, 0.60)
pupil = mat('M_Lens_OpticalCore', (0.007, 0.018, 0.024), 0.28, 0.4)
print_mat = mat('M_Lens_Markings', (1, 1, 1), 0.82)
atlas = bpy.data.images.load(str(OUT / 'Textures' / 'Lens_Markings.png'))
atlas.name = 'Lens_Markings_2048x1024_sRGB'
atlas.colorspace_settings.name = 'sRGB'
atlas.pack()
tex = print_mat.node_tree.nodes.new('ShaderNodeTexImage')
tex.image = atlas
print_mat.node_tree.links.new(tex.outputs['Color'], print_mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'])


def empty(name, parent=None, size=7):
    o = bpy.data.objects.new(name, None)
    model.objects.link(o)
    o.parent = parent
    o.empty_display_type = 'PLAIN_AXES'
    o.empty_display_size = size * MM
    return o


root = empty('Lens_ROOT')
root['units'] = 'metres; Blender +Z is optical/extension axis'
root['collapsed_dimensions_mm'] = 'diameter 83.5, length 119'
root['extended_length_mm'] = 174.0
ctrl = empty('Zoom_CTRL', root, 4)
ctrl['zoom'] = 0.0
ctrl['focal_length_mm'] = 70.0
ctrl['note'] = 'Drag zoom from 0 to 1. Ring turns in place; only the white front inner barrel, front rim and glass extend.'
ctrl['_RNA_UI'] = {
    'zoom': {'min': 0.0, 'max': 1.0, 'soft_min': 0.0, 'soft_max': 1.0,
             'description': 'Continuous zoom: 0 = 70 mm / stowed, 1 = 200 mm / extended'},
    'focal_length_mm': {'min': 70.0, 'max': 200.0,
                        'description': 'Read-only driven focal length = 70 + 130 * zoom'}}


def drive(obj, path, expression, index=None):
    curve = obj.driver_add(path) if index is None else obj.driver_add(path, index)
    driver = curve.driver
    driver.type = 'SCRIPTED'
    variable = driver.variables.new()
    variable.name = 'zoom'
    variable.type = 'SINGLE_PROP'
    variable.targets[0].id = ctrl
    variable.targets[0].data_path = '["zoom"]'
    driver.expression = expression
    return curve


drive(ctrl, '["focal_length_mm"]', '70 + 130 * min(max(zoom, 0), 1)')
slide = empty('FrontBarrel_SLIDE', root)
drive(slide, 'location', '0.055 * min(max(zoom, 0), 1)', 2)


def mesh_object(name, vertices, faces, materials, parent=root, collection=model):
    mesh = bpy.data.meshes.new(name + '_Mesh')
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new(name, mesh)
    collection.objects.link(o)
    o.parent = parent
    for m in materials:
        mesh.materials.append(m)
    mesh.use_auto_smooth = True
    mesh.auto_smooth_angle = math.radians(38)
    return o


def lathe(name, profile, material, sides=32, parent=root, radius_offset=None,
          face_material=None, materials=None, flat_grip=None):
    vertices = []
    for z, r in profile:
        for i in range(sides):
            theta = TAU * i / sides
            dr = radius_offset(z, i) if radius_offset else 0
            vertices.append(((r + dr) * math.cos(theta) * MM,
                             (r + dr) * math.sin(theta) * MM, z * MM))
    faces = []
    for k in range(len(profile)):
        nxt = (k + 1) % len(profile)
        for i in range(sides):
            j = (i + 1) % sides
            faces.append((k * sides + i, k * sides + j, nxt * sides + j, nxt * sides + i))
    o = mesh_object(name, vertices, faces, materials or [material], parent)
    uv = o.data.uv_layers.new(name='UVMap')
    z_min = min(z for z, r in profile)
    z_max = max(z for z, r in profile)
    for k, poly in enumerate(o.data.polygons):
        band = k // sides
        z1, r1 = profile[band]
        z2, r2 = profile[(band + 1) % len(profile)]
        z_mid = (z1 + z2) / 2
        if face_material:
            poly.material_index = face_material(z_mid, (r1 + r2) / 2)
        poly.use_smooth = not (flat_grip and flat_grip(z_mid, (r1 + r2) / 2))
        angles = [(math.atan2(o.data.vertices[o.data.loops[l].vertex_index].co.y,
                              o.data.vertices[o.data.loops[l].vertex_index].co.x) % TAU) / TAU
                  for l in poly.loop_indices]
        if max(angles) - min(angles) > 0.5:
            angles = [v + 1 if v < 0.5 else v for v in angles]
        for loop_index, u in zip(poly.loop_indices, angles):
            z = o.data.vertices[o.data.loops[loop_index].vertex_index].co.z / MM
            v = (z - z_min) / max(0.001, z_max - z_min)
            if poly.material_index == 2 and name == 'Lens_ZoomRing':
                v = 1 - (50.5 - z) / 6.5 * (128 / 1024)
            uv.data[loop_index].uv = (u, v)
    return o


def box(name, center, dims, material, angle=0, parent=root, bevel=0.2):
    x, y, z = [v * MM for v in dims]
    vertices = [(sx*x/2, sy*y/2, sz*z/2)
                for sx, sy, sz in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),
                                  (-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]
    faces = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    o = mesh_object(name, vertices, faces, [material], parent)
    o.location = tuple(v * MM for v in center)
    o.rotation_euler.z = angle
    if bevel:
        m = o.modifiers.new('Small edge bevel', 'BEVEL')
        m.width = bevel * MM
        m.segments = 1
    return o


body_parts = []
body_parts.append(lathe('Body_Outer', [(0,30.2),(0,33),(1,34.4),(6.5,34.4),
                                     (8,36.5),(11,38.0),(13,38.8),(38.5,38.8),
                                     (40,39.2),(43.3,39.2),(43.3,33.8),(8,29.8),(0,29.8)], ivory))
body_parts.append(lathe('Rear_Mount', [(0.15,33.0),(0.8,34.7),(5.8,34.7),(6.6,33.8),
                                     (6.6,28.0),(0.15,28.0)], steel))
body_parts.append(lathe('Rear_Baffle', [(0.3,27.8),(5,27.8),(5,21),(0.3,21)], dark))
body_parts.append(lathe('Rear_OpticalDisk', [(2.0,0.1),(2.0,21.1),(2.3,21.1),(2.3,0.1)], glass))
body_parts.append(lathe('Fixed_Index_Collar', [(39.2,38.9),(40,39.4),(43.35,39.4),
                                             (43.35,38.5),(39.2,38.5)], ivory))

zoom_ring = lathe('Lens_ZoomRing', [(43.4,38.8),(44,39.4),(50.5,39.4),
                                   (51.3,39.8),(78.4,39.8),(80.6,38.8),
                                   (81.2,37.8),(81.2,36.8),(43.4,36.8)], rubber, 64,
                  radius_offset=lambda z, i: (0.48 if i % 2 == 0 else -0.24) if 51 <= z <= 79 else 0,
                  face_material=lambda z, r: 2 if 44 <= z <= 50.5 and r > 39.15 else (0 if z < 51 else 1),
                  materials=[ivory, rubber, print_mat], flat_grip=lambda z,r: 51 < z < 79 and r > 39)
drive(zoom_ring, 'rotation_euler', '-1.7453292519943295 * min(max(zoom, 0), 1)', 2)
zoom_ring['rotation_axis'] = 'local Z about optical centre'
zoom_ring['rotation_degrees_at_zoom_1'] = -100.0

inner_barrel = lathe('Lens_WhiteInnerBarrel', [(52,35.9),(53,36.45),(116.8,36.45),
                                             (117.5,36.1),(117.5,35.4),(52,35.4)], ivory,
                     parent=slide)

# Both rubber rings and this ivory front collar stay fixed along the optical
# axis. The long white inner tube emerges through the front of this collar.
front_parts = []
front_parts.append(lathe('Fixed_FocusBridge', [(79.8,37.7),(81,38.2),(85,38.2),
                                             (85,36.8),(79.8,36.8)], dark))
front_parts.append(lathe('Fixed_FocusSeparator', [(81.1,37.6),(81.6,38.7),(83,38.7),
                                                (83,36.9),(81.1,36.9)], ivory))
front_parts.append(lathe('Front_FocusGrip', [(83,37.25),(84,38.3),(86,38.7),
                                           (99,38.7),(100.6,39.2),(101.1,38.4),
                                           (101.1,37),(83,37)], rubber, 64,
                         radius_offset=lambda z,i: (0.4 if i % 2 == 0 else -0.16) if 86 <= z <= 99 else 0,
                         flat_grip=lambda z,r: 86 <= z <= 99 and r > 38))
front_parts.append(lathe('Front_IvoryBarrel', [(100.5,38.4),(101.3,40.3),(112.5,40.3),
                                             (113,41.3),(114.2,41.75),(115,41.75),
                                             (115.5,41.1),(115.5,37.2),
                                             (114,37),(100.5,37)], ivory,
                         face_material=lambda z,r: 2 if 113 <= z <= 114.35 and r > 40 else (1 if z > 115.1 else 0),
                         materials=[ivory, dark, green]))
front_rim_parts = []
front_rim_parts.append(lathe('Moving_FilterRim', [(115.5,36.6),(116.2,37.9),(117.8,38.2),
                                                (119,37.6),(119,35.6),(117.6,35.3),
                                                (115.5,35.3)], dark, parent=slide))
front_rim_parts.append(lathe('Glass_InnerRim', [(114.4,30.9),(115,31.6),(115.4,31.6),
                                             (115.4,30.6),(114.4,30.6)], steel, parent=slide))

# Front optic: a closed shallow concave surface, with concentric coated regions.
profile = [(114.45,0.1),(114.45,11.2),(114.68,20.0),(114.74,21.2),
           (114.8,22.0),(115.25,29.0),(115.35,29.8),
           (116.10,34.8),(115.8,35.0),(113.9,35.0),(113.9,0.1)]
front_glass = lathe('Lens_FrontGlass', profile, glass, 48, slide,
                    face_material=lambda z,r: 1 if r < 11.5 else (2 if z>114 and (20<r<22 or 29<r<30) else 0),
                    materials=[glass, pupil, coating])

# Fixed green index arrow: an actual shallow prism, not a floating text object.
tangent = Vector((1,0,0))
normal = Vector((0,-1,0))
vertices = []
for r in (39.32,39.50):
    for x,z in ((-1.4,40.8),(1.4,40.8),(0,43.3)):
        vertices.append((x*MM,-r*MM,z*MM))
arrow = mesh_object('Fixed_ZoomIndex', vertices,
                    [(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)], [green])
body_parts.append(arrow)

# Small unbranded function switches, kept static for this zoom-only prop.
panel_angle = math.radians(-20)
for name, r, z, width, depth, height, m in (
        ('Switch_Recess',39.1,25.5,12,1.7,21,dark),
        ('Switch_Upper',40.2,32,7,1.0,3.1,ivory),
        ('Switch_Middle',40.2,25.5,7,1.0,3.1,ivory),
        ('Switch_Lower',40.2,19,7,1.0,3.1,ivory)):
    body_parts.append(box(name, (r*math.cos(panel_angle),r*math.sin(panel_angle),z),
                          (depth,width,height),m,angle=panel_angle,bevel=0.25))

# Curved generic badge, at the front of the fixed ivory housing.
badge_vertices = []
badge_angles = [FRONT + math.radians(-19 + 38*i/8) for i in range(9)]
for radius in (38.82,38.90):
    for z in (14.2,35.4):
        for a in badge_angles:
            badge_vertices.append((radius*math.cos(a)*MM,radius*math.sin(a)*MM,z*MM))
badge_faces = []
for offset in (0,18):
    for i in range(8):
        badge_faces.append((offset+i,offset+i+1,offset+9+i+1,offset+9+i))
for i in range(8):
    badge_faces.append((i,i+1,18+i+1,18+i))
    badge_faces.append((9+i,27+i,27+i+1,9+i+1))
badge_faces.extend([(0,18,27,9),(8,17,35,26)])
badge = mesh_object('Generic_BodyMarkings',badge_vertices,badge_faces,[print_mat])
uv = badge.data.uv_layers.new(name='UVMap')
for poly in badge.data.polygons:
    poly.use_smooth = True
    for li in poly.loop_indices:
        co = badge.data.vertices[badge.data.loops[li].vertex_index].co
        a = math.atan2(co.y, co.x)
        u = (a - (FRONT - math.radians(19))) / math.radians(38)
        z = co.z / MM
        uv.data[li].uv = (u*768/2048, 1-(320+(35.4-z)/21.2*640)/1024)
body_parts.append(badge)

for i in range(8):
    a = math.radians(18 + i*6)
    body_parts.append(box('Mount_Contact_%02d'%i,(25.8*math.cos(a),25.8*math.sin(a),0.5),
                          (2.4,2.4,0.65),gold,angle=a,bevel=0.15))


def finish(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    for m in list(obj.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)
    # Keep the native cylindrical UVs; box-only helpers get a basic unwrap.
    if not obj.data.uv_layers:
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=0.02)
        bpy.ops.object.mode_set(mode='OBJECT')
    obj.data.name = obj.name + '_Mesh'


def combine(parts,name):
    for o in parts:
        finish(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = name
    o.data.name = name+'_Mesh'
    return o


body = combine(body_parts,'Lens_Body')
front_housing = combine(front_parts,'Lens_FrontHousing')
front_rim = combine(front_rim_parts,'Lens_FrontRim')
for o in (zoom_ring,inner_barrel,front_glass):
    finish(o)
game_meshes = [body,zoom_ring,front_housing,inner_barrel,front_rim,front_glass]

# A native preview sweep; Unity will drive the exact same transforms directly.
for frame,value in ((1,0.0),(101,1.0)):
    ctrl['zoom'] = value
    ctrl.keyframe_insert(data_path='["zoom"]',frame=frame,group='Zoom preview')
for curve in ctrl.animation_data.action.fcurves:
    for point in curve.keyframe_points:
        point.interpolation='LINEAR'
for name,frame in (('70 mm / stowed',1),('100 mm',24),('135 mm',51),('200 mm / extended',101)):
    scene.timeline_markers.new(name,frame=frame)
scene.frame_set(1)
bpy.context.view_layer.update()

world = bpy.data.worlds.new('STUDIO_SoftWorld')
world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(0.76,0.83,0.88,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=0.45
scene.world=world
floor_mat=mat('STUDIO_Background',(0.72,0.78,0.76),0.9)
floor=box('STUDIO_Ground',(0,0,-1.3),(4000,4000,2),floor_mat,parent=None,bevel=0)
model.objects.unlink(floor)
studio.objects.link(floor)


def point_at(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()


for name,location,power,size in (
        ('STUDIO_Key',(-0.18,-0.22,0.32),3.2,0.23),
        ('STUDIO_Fill',(0.23,-0.03,0.20),1.3,0.18),
        ('STUDIO_Rim',(0.02,0.20,0.28),2.5,0.20)):
    data=bpy.data.lights.new(name,'AREA')
    data.energy=power
    data.shape='DISK'
    data.size=size
    o=bpy.data.objects.new(name,data)
    studio.objects.link(o)
    o.location=location
    point_at(o,(0,0,0.07))
camera_data=bpy.data.cameras.new('STUDIO_Camera')
camera=bpy.data.objects.new('STUDIO_Camera',camera_data)
studio.objects.link(camera)
camera_data.type='ORTHO'
camera_data.ortho_scale=0.24
camera_data.clip_start=0.0005
camera_data.clip_end=20
camera.location=(0.21,-0.35,0.28)
point_at(camera,(0,0,0.085))
scene.camera=camera
studio.hide_viewport=True


def dimensions():
    bpy.context.view_layer.update()
    # Rotating an object's local bounding box exaggerates a circular ring's
    # world bounds. Measure actual mesh vertices at every zoom pose instead.
    points=[o.matrix_world @ v.co for o in game_meshes for v in o.data.vertices]
    minimum=[min(p[i] for p in points)/MM for i in range(3)]
    maximum=[max(p[i] for p in points)/MM for i in range(3)]
    return {'size_mm':[b-a for a,b in zip(minimum,maximum)],'min_mm':minimum,'max_mm':maximum}


report={'units':'metres','native_file_only':True,'native_file':NATIVE_FILE,
        'mechanism':'stationary focus ring and outer collar; front white inner barrel extends',
        'blender_version':bpy.app.version_string,
        'zoom_mapping':{'focal_length_mm':'70 + 130 * zoom','ring_rotation_degrees':'-100 * zoom',
                        'FrontBarrel_SLIDE_local_z_m':'0.055 * zoom'},'meshes':[],'samples':[]}
for o in game_meshes:
    o.data.calc_loop_triangles()
    bm=bmesh.new()
    bm.from_mesh(o.data)
    bad=sum(not e.is_manifold for e in bm.edges)
    volume=bm.calc_volume(signed=True)
    bm.free()
    report['meshes'].append({'name':o.name,'triangles':len(o.data.loop_triangles),
                             'non_manifold_edges':bad,'signed_volume_m3':volume,
                             'scale':list(o.scale),'uv_layers':len(o.data.uv_layers)})
    assert bad==0,(o.name,bad)
    assert all(abs(v-1)<1e-6 for v in o.scale),o.name
    assert volume>0,o.name
for frame,z in ((1,0),(24,0.23),(51,0.5),(76,0.75),(101,1)):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
    d=dimensions()
    actual=(frame-1)/100
    assert abs(zoom_ring.rotation_euler.z-math.radians(-100*actual))<1e-6
    assert abs(slide.location.z-.055*actual)<1e-6
    assert front_housing.parent == root
    assert front_housing.location.length < 1e-9
    assert all(abs(v)<1e-9 for v in front_housing.rotation_euler)
    assert abs(front_rim.matrix_world.translation.z-.055*actual)<1e-6
    assert all(abs(v-83.5)<.02 for v in d['size_mm'][:2]),d
    assert abs(d['size_mm'][2]-(119+55*actual))<.02,d
    report['samples'].append({'zoom':actual,'focal_mm':ctrl['focal_length_mm'],
                               'ring_degrees':math.degrees(zoom_ring.rotation_euler.z),**d})
report['total_triangles']=sum(m['triangles'] for m in report['meshes'])
report['mechanical_clearances_mm'] = {
    'zoom_ring_to_inner_barrel_radial': 36.8-36.45,
    'fixed_focus_ring_to_inner_barrel_radial': 37.0-36.45,
    'minimum_front_collar_to_inner_barrel_axial_overlap': 115.5-(52+55)}
assert min(report['mechanical_clearances_mm'].values())>0
for i in range(101):
    z=i/100
    assert 52+55*z<115.5
assert report['total_triangles']<12000,report['total_triangles']
assert all(abs(a-b)<.02 for a,b in zip(report['samples'][0]['size_mm'],[83.5,83.5,119])),report
assert atlas.packed_file is not None
(OUT/'model_check.json').write_text(json.dumps(report,indent=2),encoding='utf-8')

readme=bpy.data.texts.new('README_ZOOM_LENS')
readme.write('UNBRANDED LOW-POLY ZOOM LENS\n\n'
             'Scrub timeline frames 1--101 to preview continuous zoom.\n'
             'Select Zoom_CTRL: Object Properties > Custom Properties > zoom (0--1).\n'
             'The preview sweep keys that property; remove or mute its action for manual editing.\n'
             'Printed 70 / 100 / 135 / 200 marks physically rotate past a fixed green index.\n'
             'The two rubber rings and ivory front collar stay fixed axially.\n'
             'Only the white front inner barrel, filter rim and glass extend by 55 mm.\n'
             'Blender local Z is optical axis. Mount-plane origin, metre units, unit scale.\n'
             'Unity should directly map its gesture-driven zoom to the documented transforms.\n'
             'Blender drivers do not export as Unity behaviour. No Unity export has been made.\n'
             'The 55 mm travel and linear scale mapping are game-design choices.\n')
scene.frame_set(1)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.clip_start=.0001
            space.clip_end=20
            space.overlay.show_floor=False
            space.overlay.show_axis_x=False
            space.overlay.show_axis_y=False
            space.shading.type='MATERIAL'
            space.region_3d.view_distance=.31
            space.region_3d.view_location=(0,0,.064)
            space.region_3d.view_rotation=camera.rotation_euler.to_quaternion()
            space.region_3d.view_perspective='ORTHO'
bpy.ops.object.select_all(action='DESELECT')
ctrl.select_set(True)
bpy.context.view_layer.objects.active=ctrl
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='PROPERTIES':
            area.spaces.active.context='OBJECT'
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/NATIVE_FILE))
for frame,name in ((1,'Preview_v2_70mm.png'),(51,'Preview_v2_135mm.png'),(101,'Preview_v2_200mm.png')):
    scene.frame_set(frame)
    scene.render.filepath=str(OUT/name)
    bpy.ops.render.render(write_still=True)
print('LENS_CHECK '+json.dumps(report))
