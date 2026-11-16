"""Native low-poly petal hood, fitted to the user's saved lens v3. No export."""
import bpy
import bmesh
import hashlib
import json
import math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

OUT = Path(__file__).resolve().parent
SOURCE = OUT.parent / 'TelephotoLens' / 'ZoomLens_LowPoly_v3.blend'
MM = .001
SIDES = 48
source_hash = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.frame_set(1)
bpy.context.view_layer.update()
zoom = bpy.data.objects['Zoom_CTRL']
zoom_action = zoom.animation_data.action
zoom.animation_data.action = None
zoom['zoom'] = 0.0
zoom.update_tag()
bpy.context.view_layer.update()
rim = bpy.data.objects['Lens_FrontRim']
mount_z = max((rim.matrix_world @ v.co).z for v in rim.data.vertices)
assert abs(mount_z-.119) < 1e-6
lens_objects = [o for o in bpy.data.collections['MODEL_ZoomLens'].objects if o.type == 'MESH']

hood = bpy.data.collections.new('MODEL_LensHood')
scene.collection.children.link(hood)


def material(name, color, roughness):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*color,1)
    shader = mat.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value = mat.diffuse_color
    shader.inputs['Roughness'].default_value = roughness
    return mat


plastic = material('M_Hood_Charcoal', (.025,.032,.035), .78)
inner = material('M_Hood_MatteInterior', (.009,.013,.015), .95)
edge = material('M_Hood_Edge', (.038,.046,.049), .76)
accent = bpy.data.materials['M_Lens_GreenAccent']


def empty(name, collection=hood, parent=None):
    obj = bpy.data.objects.new(name,None)
    collection.objects.link(obj)
    obj.parent = parent
    obj.empty_display_size = .006
    return obj


socket = empty('HoodMount_SOCKET', bpy.data.collections['MODEL_ZoomLens'],
               bpy.data.objects['FrontBarrel_SLIDE'])
socket.location.z = mount_z
socket['note'] = 'Hood attachment plane. Optical axis +Z. Follows moving front optics.'
ctrl = empty('Hood_CTRL', bpy.data.collections['MODEL_ZoomLens'], bpy.data.objects['Lens_ROOT'])
ctrl['mount'] = 1.0
ctrl['reversed'] = False
ctrl['_RNA_UI'] = {
    'mount':{'min':0.0,'max':1.0,'description':'0: lifted and unlocked; 1: seated, locked'},
    'reversed':{'description':'False: shading; True: reverse storage'}}
root = empty('Hood_ROOT', parent=socket)
root['asset'] = 'Unbranded petal lens hood'
root['mount_axis'] = '+Z, root origin at mating plane'
root['unlock_rotation_degrees'] = 30.0
root['lift_distance_mm'] = 10.0
root['note'] = 'One rigid detachable prop; do not animate individual shell vertices.'


def active(obj):
    for other in bpy.context.selected_objects:
        other.select_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def mesh(name, verts, faces, materials):
    data = bpy.data.meshes.new(name+'_Mesh')
    data.from_pydata(verts,[],faces)
    data.update()
    bm = bmesh.new()
    bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bm.to_mesh(data)
    bm.free()
    obj = bpy.data.objects.new(name,data)
    hood.objects.link(obj)
    obj.parent = root
    for mat in materials:
        data.materials.append(mat)
    return obj


def outer_radius(z):
    return 45.0 + 5.0 * (z-6.0)/38.0


def lug_radius(angle):
    # Three broad, rounded ramps integrated into the inner mounting collar.
    delta = min(abs((angle-(math.pi/2+k*2*math.pi/3)+math.pi) % (2*math.pi)-math.pi)
                for k in range(3))
    blend = max(0.0,min(1.0,(math.radians(18.75)-delta)/math.radians(7.5)))
    return 42.4-(42.4-38.65)*blend


profiles = []
for i in range(SIDES):
    a = 2*math.pi*i/SIDES
    height = 16 + 28*abs(math.sin(a))**6 + 17*abs(math.cos(a))**6
    z30 = 6+(height-6)*.30
    z65 = 6+(height-6)*.65
    r = outer_radius(height)
    profiles.append([
        (-3,43.9),(-2.65,44.8),(-1.9,44.8),(-1.6,45.0),(-.5,45.0),
        (-.2,44.8),(4.5,44.8),(6,45.0),
        (z30,outer_radius(z30)),(z65,outer_radius(z65)),
        (height-.7,r),(height-.2,r-.20),(height,r-.65),
        (height-.2,r-1.30),(height-.7,r-1.9),
        (z65,outer_radius(z65)-1.9),(z30,outer_radius(z30)-1.9),
        (6,43.1),(4.5,42.4),(.2,42.4),(-.6,42.4),
        (-1.0,lug_radius(a)),(-2.1,lug_radius(a)),(-2.65,42.4),(-3,42.9)])
rows = len(profiles[0])
verts = []
for row in range(rows):
    for i in range(SIDES):
        a = 2*math.pi*i/SIDES
        z,r = profiles[i][row]
        verts.append((r*math.cos(a)*MM,r*math.sin(a)*MM,z*MM))
faces = []
for row in range(rows):
    for i in range(SIDES):
        faces.append((row*SIDES+i,row*SIDES+(i+1)%SIDES,
                      ((row+1)%rows)*SIDES+(i+1)%SIDES,((row+1)%rows)*SIDES+i))
shell = mesh('Hood_Shell',verts,faces,[plastic,inner,edge])
for face in shell.data.polygons:
    row = face.index//SIDES
    face.material_index = 2 if 10 <= row <= 13 or row in (2,3,4) else (1 if 14 <= row <= 23 else 0)
    face.use_smooth = row not in (23,24)
shell.data.use_auto_smooth = True
shell.data.auto_smooth_angle = math.radians(55)
shell['wall_thickness_mm'] = 1.9
shell['mount_bore_diameter_mm'] = 84.8
shell['inner_lug_min_radius_mm'] = 38.65

# A small green alignment stroke matches the SD card / lens accent palette.
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,0))
mark = bpy.context.object
mark.name = 'Hood_AlignmentMark'
for coll in list(mark.users_collection):
    coll.objects.unlink(mark)
hood.objects.link(mark)
mark.parent = root
mark.location = (0,-44.85*MM,2.0*MM)
mark.scale = (1.15*MM,.5*MM,2.6*MM)
active(mark)
bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
mark.data.materials.append(accent)
bevel = mark.modifiers.new('Soft marker corners','BEVEL')
bevel.width = .12*MM
bevel.segments = 1
bpy.ops.object.modifier_apply(modifier=bevel.name)
hood_meshes = [shell,mark]
for obj in hood_meshes:
    active(obj)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.02)
    bpy.ops.object.mode_set(mode='OBJECT')

for path,index,expr in (
        ('location',2,'.010*(1-min(max(mount,0),1))'),
        ('rotation_euler',2,'-.5235987755982988*(1-min(max(mount,0),1))'),
        ('rotation_euler',0,'3.141592653589793 if reversed else 0')):
    curve = root.driver_add(path,index)
    driver = curve.driver
    variable = driver.variables.new()
    variable.name = 'reversed' if index==0 else 'mount'
    variable.type = 'SINGLE_PROP'
    variable.targets[0].id = ctrl
    variable.targets[0].data_path = '["'+variable.name+'"]'
    driver.expression = expr


def update(zoom_value=0.0, reverse=False, mounted=1.0):
    zoom['zoom'] = float(zoom_value)
    zoom.update_tag()
    ctrl['reversed'] = bool(reverse)
    ctrl['mount'] = float(mounted)
    ctrl.update_tag()
    bpy.context.view_layer.update()


def bvh(obj):
    obj.data.calc_loop_triangles()
    return BVHTree.FromPolygons([obj.matrix_world @ v.co for v in obj.data.vertices],
                                [tri.vertices for tri in obj.data.loop_triangles],
                                all_triangles=True,epsilon=0.0)


report = {'source_lens':SOURCE.name,'source_sha256':source_hash,
          'native_only':True,'axis':'+Z','root_at_mating_plane':True,
          'mount_plane_on_lens_mm':mount_z*1000,'forward_reverse_checks':[], 'meshes':[]}
for obj in hood_meshes:
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    assert all(e.is_manifold for e in bm.edges),obj.name
    assert all(f.calc_area()>1e-14 for f in bm.faces),obj.name
    assert bm.calc_volume(signed=True)>0,obj.name
    bm.free()
    assert all(abs(s-1)<1e-7 for s in obj.scale)
    assert obj.data.uv_layers
    obj.data.calc_loop_triangles()
    report['meshes'].append({'name':obj.name,'triangles':len(obj.data.loop_triangles),
                             'closed_surface':True,'unit_scale':True,'uv':True})
report['triangles'] = sum(o['triangles'] for o in report['meshes'])
assert report['triangles']<3500
for reverse in (False,True):
    for value in (0,.37,1):
        update(value,reverse)
        hood_bvh = bvh(shell)
        hits = {obj.name:len(hood_bvh.overlap(bvh(obj))) for obj in lens_objects}
        assert not any(hits.values()),(reverse,value,hits)
        assert abs(root.matrix_world.translation.z-(mount_z+.055*value))<1e-6
        report['forward_reverse_checks'].append({'reversed':reverse,'zoom':value,'surface_intersections':0})
for mounted in (0,.37,1):
    update(0,False,mounted)
    assert abs(root.location.z-.010*(1-mounted))<1e-7
    assert not any(bvh(shell).overlap(bvh(obj)) for obj in lens_objects)

update()
zoom.animation_data.action = zoom_action
scene.frame_set(1)
bpy.context.view_layer.update()
notes = bpy.data.texts.new('README_LENS_HOOD')
notes.write('PETAL HOOD - NATIVE GAME PROP\n\n'
            'MODEL_LensHood is one removable rigid prop; two mesh objects, no brand logos.\n'
            'Hood_ROOT pivot is its mating plane, +Z points toward the front. Metres, scale 1.\n'
            'HoodMount_SOCKET follows FrontBarrel_SLIDE so mounted hood follows zoom.\n'
            'Hood_CTRL: mount 0..1 previews a 10 mm lift and 30-degree bayonet twist.\n'
            'reversed toggles a 180-degree reverse-storage pose; not a physical flip animation.\n'
            'Drivers are Blender previews; future Unity attachment should move Hood_ROOT.\n'
            'Simplified game-fit bayonet collar, not manufacturing geometry.\n')


def point_at(obj,target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()


def view(target,distance):
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type == 'VIEW_3D':
                space = area.spaces.active
                space.clip_start = .0005
                space.clip_end = 10
                space.region_3d.view_location = target
                space.region_3d.view_distance = distance
                space.region_3d.view_rotation = scene.camera.rotation_euler.to_quaternion()
                space.region_3d.view_perspective = 'ORTHO'
                space.shading.type = 'SOLID'
                space.shading.color_type = 'MATERIAL'


scene.render.engine = 'CYCLES'
scene.cycles.samples = 40
scene.cycles.use_denoising = True
scene.render.resolution_x = 1000
scene.render.resolution_y = 1100
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
camera = scene.camera
camera.location = (.23,-.35,.26)
point_at(camera,(0,0,.090))
camera.data.ortho_scale = .255
active(root)
view((0,0,.09),.27)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'LensHood_WithLens.blend'))
scene.render.filepath = str(OUT/'Preview_Hood_Mounted.png')
bpy.ops.render.render(write_still=True)
zoom.animation_data.action = None
update(1)
camera.data.ortho_scale = .31
point_at(camera,(0,0,.115))
scene.render.filepath = str(OUT/'Preview_Hood_ZoomExtended.png')
bpy.ops.render.render(write_still=True)
update(0,True)
camera.data.ortho_scale = .24
point_at(camera,(0,0,.080))
scene.render.filepath = str(OUT/'Preview_Hood_Reversed.png')
bpy.ops.render.render(write_still=True)

# Deliver an independent asset with a clean local-space root as well.
root.animation_data_clear()
root.parent = None
root.location = (0,0,0)
root.rotation_euler = (0,0,0)
keep = {root,shell,mark}
studio = bpy.data.collections['STUDIO_PreviewOnly']
keep.update(studio.objects)
for obj in list(bpy.data.objects):
    if obj not in keep:
        bpy.data.objects.remove(obj,do_unlink=True)
for coll in list(bpy.data.collections):
    if coll not in (hood,studio):
        bpy.data.collections.remove(coll)
scene.frame_start = scene.frame_end = 1
scene.timeline_markers.clear()
floor = bpy.data.objects['STUDIO_Ground']
floor.location.z = -.0044
camera.location = (.115,-.165,.115)
point_at(camera,(0,0,.018))
camera.data.ortho_scale = .135
scene.render.resolution_x = 1100
scene.render.resolution_y = 1000
active(root)
view((0,0,.018),.145)
bpy.context.view_layer.update()
report['dimensions_mm'] = [shell.dimensions[i]*1000 for i in range(3)]
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'LensHood_LowPoly.blend'))
scene.render.filepath = str(OUT/'Preview_Hood_Standalone.png')
bpy.ops.render.render(write_still=True)
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==source_hash
(OUT/'hood_check.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('HOOD_OK',json.dumps(report))
