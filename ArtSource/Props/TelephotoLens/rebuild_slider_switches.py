"""Replace the v2 push-button islands with three independent sliding switches.

Loads the existing native file, preserving all other saved model geometry and
the corrected front-extension zoom rig. Writes a separate v3 native file.
"""
import bpy
import bmesh
import json
import math
from pathlib import Path
from mathutils import Vector

OUT = Path(__file__).resolve().parent
MM = 0.001
ANGLE = math.radians(-20)
bpy.ops.wm.open_mainfile(filepath=str(OUT / 'ZoomLens_LowPoly_v2.blend'))
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.frame_set(1)
model = bpy.data.collections['MODEL_ZoomLens']
body = bpy.data.objects['Lens_Body']
ivory = bpy.data.materials['M_Lens_Ivory']
dark = bpy.data.materials['M_Lens_Seams']

# Only remove the four disconnected islands making up the old switch plate
# and its three buttons. Unrelated body components retain their UVs/materials.
bm = bmesh.new()
bm.from_mesh(body.data)
remaining = set(bm.verts)
normal = Vector((math.cos(ANGLE), math.sin(ANGLE), 0))
tangent = Vector((-math.sin(ANGLE), math.cos(ANGLE), 0))
remove = []
island_count = 0
while remaining:
    start = remaining.pop()
    island = {start}
    queue = [start]
    while queue:
        vertex = queue.pop()
        for edge in vertex.link_edges:
            other = edge.other_vert(vertex)
            if other in remaining:
                remaining.remove(other)
                island.add(other)
                queue.append(other)
    coordinates = [(v.co.dot(normal)/MM, v.co.dot(tangent)/MM, v.co.z/MM) for v in island]
    bounds = [(min(p[i] for p in coordinates), max(p[i] for p in coordinates)) for i in range(3)]
    if (bounds[0][0] > 37 and bounds[0][1] < 42 and
            bounds[1][0] > -7 and bounds[1][1] < 7 and
            bounds[2][0] > 13 and bounds[2][1] < 38):
        remove.extend(island)
        island_count += 1
assert island_count == 4, ('Expected the original plate and three button islands', island_count)
bmesh.ops.delete(bm, geom=remove, context='VERTS')
bm.to_mesh(body.data)
bm.free()
body.data.update()

housing_mat = bpy.data.materials.new('M_Lens_SwitchHousing')
housing_mat.use_nodes = True
housing_mat.diffuse_color = (0.26, 0.30, 0.28, 1)
shader = housing_mat.node_tree.nodes['Principled BSDF']
shader.inputs['Base Color'].default_value = housing_mat.diffuse_color
shader.inputs['Roughness'].default_value = 0.8

assembly = bpy.data.objects.new('SwitchAssembly_ROOT', None)
model.objects.link(assembly)
assembly.parent = body
assembly.location = normal * (39.1 * MM) + Vector((0, 0, 25.5 * MM))
assembly.rotation_euler.z = ANGLE
assembly.empty_display_size = 2 * MM
assembly['note'] = 'Fixed switch plate. Local X = surface normal; local Y = left/right slot travel.'


def mesh_object(name, verts, faces, materials, parent=assembly):
    mesh = bpy.data.meshes.new(name + '_Mesh')
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    temp = bmesh.new()
    temp.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(temp, faces=temp.faces)
    temp.to_mesh(mesh)
    temp.free()
    obj = bpy.data.objects.new(name, mesh)
    model.objects.link(obj)
    obj.parent = parent
    for material in materials:
        mesh.materials.append(material)
    mesh.use_auto_smooth = True
    mesh.auto_smooth_angle = math.radians(38)
    return obj


def rounded_rect(width, height, radius, cy=0, cz=0, segments=2):
    points = []
    for y, z, start in ((width/2-radius,height/2-radius,0),
                        (-width/2+radius,height/2-radius,90),
                        (-width/2+radius,-height/2+radius,180),
                        (width/2-radius,-height/2+radius,270)):
        for i in range(segments+1):
            a = math.radians(start + 90*i/segments)
            points.append((cy+y+radius*math.cos(a),cz+z+radius*math.sin(a)))
    return points


def yz_prism(name, points, x0, x1, material):
    n = len(points)
    vertices = [(x*MM,y*MM,z*MM) for x in (x0,x1) for y,z in points]
    faces = [tuple(reversed(range(n))), tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return mesh_object(name,vertices,faces,[material])


def active(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def finish(obj, bevel=0):
    active(obj)
    if bevel:
        modifier = obj.modifiers.new('Soft manufactured edges','BEVEL')
        modifier.width = bevel*MM
        modifier.segments = 1
        modifier.use_clamp_overlap = True
        modifier.harden_normals = True
    for modifier in list(obj.modifiers):
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    if not obj.data.uv_layers:
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=0.02)
        bpy.ops.object.mode_set(mode='OBJECT')


# Three genuine openings through the bezel, with separate recessed dark floors.
frame = yz_prism('Lens_SwitchHousing',rounded_rect(13.0,24.0,.75),-1.2,1.05,housing_mat)
floors = []
for offset in (6.5,0,-6.5):
    cutter = yz_prism('TEMP_SlotCut',rounded_rect(10.2,3.5,.55,cz=offset),-1.7,1.6,dark)
    active(frame)
    modifier = frame.modifiers.new('Recessed sliding slot','BOOLEAN')
    modifier.operation = 'DIFFERENCE'
    modifier.solver = 'EXACT'
    modifier.object = cutter
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    bpy.data.objects.remove(cutter,do_unlink=True)
    floors.append(yz_prism('Slot_Floor',rounded_rect(10.6,3.9,.6,cz=offset),-.35,0,dark))
finish(frame,.10)
for floor in floors:
    finish(floor)
active(frame)
for floor in floors:
    floor.select_set(True)
bpy.ops.object.join()
housing = bpy.context.object
housing.name = 'Lens_SwitchHousing'
housing.data.name = 'Lens_SwitchHousing_Mesh'

controllers = []
knobs = []
for label,z,initial in (('Upper',6.5,0.0),('Middle',0,1.0),('Lower',-6.5,0.0)):
    ctrl = bpy.data.objects.new('Switch_'+label+'_CTRL',None)
    model.objects.link(ctrl)
    ctrl.parent = assembly
    ctrl.location.z = z*MM
    ctrl.empty_display_size = .8*MM
    ctrl['position'] = initial
    ctrl['detents'] = [0.0,1.0]
    ctrl['_RNA_UI'] = {'position':{'min':0.0,'max':1.0,'soft_min':0.0,'soft_max':1.0,
                                  'description':'Slide left to right: 0 = left, 1 = right'}}
    # Cross-section of a narrow thumb paddle with three real grip channels.
    xy = [(.18,-1.7),(1.90,-1.7),(1.90,-1.0),(1.65,-.9),(1.65,-.7),
          (1.90,-.6),(1.90,-.2),(1.65,-.1),(1.65,.1),(1.90,.2),
          (1.90,.6),(1.65,.7),(1.65,.9),(1.90,1.0),(1.90,1.7),(.18,1.7)]
    n = len(xy)
    verts = [(x*MM,y*MM,h*MM) for h in (-1.3,1.3) for x,y in xy]
    faces = [tuple(reversed(range(n))),tuple(range(n,2*n))]
    faces += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    knob = mesh_object('Lens_Switch_'+label,verts,faces,[ivory,dark],ctrl)
    for face in knob.data.polygons:
        if all(abs(knob.data.vertices[i].co.x/MM-1.65)<1e-4 for i in face.vertices):
            face.material_index = 1
    finish(knob,.055)
    knob['slide_axis'] = 'local Y'
    knob['min_local_y_m'] = -.003
    knob['max_local_y_m'] = .003
    knob['travel_mm'] = 6.0
    knob['note'] = 'Independent sliding paddle, not a push button. X and Z stay fixed.'
    curve = knob.driver_add('location',1)
    driver = curve.driver
    driver.type = 'SCRIPTED'
    variable = driver.variables.new()
    variable.name = 'position'
    variable.type = 'SINGLE_PROP'
    variable.targets[0].id = ctrl
    variable.targets[0].data_path = '["position"]'
    driver.expression = '-0.003 + 0.006 * min(max(position,0),1)'
    controllers.append(ctrl)
    knobs.append(knob)

scene.frame_set(1)
bpy.context.view_layer.update()
zoom_ctrl = bpy.data.objects['Zoom_CTRL']
zoom_action = zoom_ctrl.animation_data.action
zoom_ctrl.animation_data.action = None
fixed_front = bpy.data.objects['Lens_FrontHousing']
fixed_matrix = fixed_front.matrix_world.copy()
for i,zoom in enumerate((0,.37,1,.74,0)):
    zoom_ctrl['zoom'] = float(zoom)
    zoom_ctrl.update_tag()
    scene.frame_set(i+1)
    assert abs(bpy.data.objects['FrontBarrel_SLIDE'].location.z-.055*zoom)<1e-6
    assert fixed_front.matrix_world == fixed_matrix
    for ctrl,knob in zip(controllers,knobs):
        original_z = ctrl.location.z
        for position in (0.0,.37,1.0):
            ctrl['position'] = position
            ctrl.update_tag()
            bpy.context.view_layer.update()
            assert abs(knob.location.y-(-.003+.006*position))<1e-7
            assert abs(knob.location.x)<1e-8 and abs(knob.location.z)<1e-8
            assert ctrl.location.z == original_z
for ctrl,value in zip(controllers,(0.0,1.0,0.0)):
    ctrl['position'] = value
    ctrl.update_tag()
zoom_ctrl['zoom'] = 0.0
# Restore the original zoom timeline preview without coupling any switch to it.
zoom_ctrl.animation_data.action = zoom_action
assert zoom_ctrl.animation_data.action is not None
scene.frame_set(1)
bpy.context.view_layer.update()

meshes = [obj for obj in model.objects if obj.type=='MESH']
report = {'native_file':'ZoomLens_LowPoly_v3.blend','removed_old_islands':island_count,
          'switch_count':3,'switch_travel_mm':6.0,'switch_axis':'local Y',
          'zoom_front_extension_preserved':True,'meshes':[]}
for obj in meshes:
    obj.data.calc_loop_triangles()
    temp = bmesh.new()
    temp.from_mesh(obj.data)
    bad = sum(not edge.is_manifold for edge in temp.edges)
    assert bad==0,(obj.name,bad)
    assert all(face.calc_area()>1e-14 for face in temp.faces),obj.name
    temp.free()
    assert all(abs(s-1)<1e-6 for s in obj.scale),obj.name
    assert obj.data.uv_layers,obj.name
    report['meshes'].append({'name':obj.name,'triangles':len(obj.data.loop_triangles),
                            'non_manifold_edges':bad})
report['total_triangles'] = sum(item['triangles'] for item in report['meshes'])
assert len(meshes)==10,len(meshes)
assert report['total_triangles']<12000
(OUT/'switch_model_check.json').write_text(json.dumps(report,indent=2),encoding='utf-8')

notes = bpy.data.texts.new('README_SLIDING_SWITCHES')
notes.write('THREE INDEPENDENT SLIDING SWITCHES\n\n'
            'Select Switch_Upper_CTRL / Switch_Middle_CTRL / Switch_Lower_CTRL.\n'
            'Object Properties > Custom Properties > position: 0 left, 1 right.\n'
            'Each paddle moves 6 mm along its LOCAL Y axis in a recessed slot.\n'
            'No switch moves along the surface normal when it slides.\n'
            'Blender drivers preview the movement; Unity runtime control is a later step.\n'
            'The corrected front-extension zoom structure is preserved.\n')
active(controllers[0])
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'ZoomLens_LowPoly_v3.blend'))
scene.render.filepath = str(OUT/'Preview_v3_Lens.png')
bpy.ops.render.render(write_still=True)

# Face-on closeup, aligned with the three switch slots.
camera = scene.camera
camera.location = body.matrix_world @ (normal*.16 + Vector((0,0,25.5*MM)))
target = assembly.matrix_world.translation
camera.rotation_euler = (target-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.ortho_scale = .031
scene.render.resolution_x = 850
scene.render.resolution_y = 1000
scene.render.filepath = str(OUT/'Preview_v3_Switches.png')
bpy.ops.render.render(write_still=True)
print('SLIDERS_OK',json.dumps(report))
