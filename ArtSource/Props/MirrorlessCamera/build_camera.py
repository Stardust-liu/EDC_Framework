"""Unbranded, simplified mirrorless camera. Native Blender 2.92 assets only."""
import bpy
import bmesh
import hashlib
import json
import math
import sys
from pathlib import Path
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

OUT = Path(__file__).resolve().parent
sys.path.insert(0,str(OUT))
from battery_door_geometry import create_battery_door
SOURCE = OUT.parent/'LensHood'/'LensHood_WithLens.blend'
SOURCE_HASH = hashlib.sha256(SOURCE.read_bytes()).hexdigest()
MM = .001
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0
scene.unit_settings.length_unit = 'MILLIMETERS'
scene.render.engine = 'CYCLES'
scene.cycles.samples = 40
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 5
scene.render.resolution_x = 1200
scene.render.resolution_y = 1000
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'Medium High Contrast'
scene.view_settings.exposure = -.7
scene.render.fps = 30
scene.frame_end = 101


def collection(name):
    coll = bpy.data.collections.new(name)
    scene.collection.children.link(coll)
    return coll


model = collection('MODEL_CameraBody')
cap_collection = collection('MODEL_CameraCap')
studio = collection('STUDIO_PreviewOnly')


def material(name, rgb, rough=.7, metal=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*rgb,1)
    node = mat.node_tree.nodes['Principled BSDF']
    node.inputs['Base Color'].default_value = mat.diffuse_color
    node.inputs['Roughness'].default_value = rough
    node.inputs['Metallic'].default_value = metal
    return mat


plastic = material('M_Camera_Charcoal',(.035,.044,.048),.76)
rubber = material('M_Camera_Rubber',(.019,.026,.028),.9)
dark = material('M_Camera_DeepRecess',(.006,.010,.012),.9)
edge = material('M_Camera_Edge',(.065,.078,.080),.72)
silver = material('M_Camera_MountSilver',(.34,.40,.41),.42,.65)
glass = material('M_Camera_ScreenGlass',(.029,.065,.073),.30,.14)
sensor = material('M_Camera_SensorCoating',(.056,.10,.13),.32,.35)
green = material('M_Camera_GreenAccent',(.10,.34,.10),.63)
red = material('M_Camera_RecordRed',(.43,.065,.045),.65)
ink = material('M_Camera_IconInk',(.42,.48,.45),.8)
gold = material('M_Camera_Contacts',(.55,.35,.12),.42,.55)


def empty(name,parent=None,coll=model):
    obj = bpy.data.objects.new(name,None)
    coll.objects.link(obj)
    obj.parent = parent
    obj.empty_display_size = .005
    return obj


root = empty('Camera_ROOT')
root['asset'] = 'Unbranded low-poly mirrorless camera'
root['axes'] = 'Blender +Y forward, +Z up, +X grip side; root at base-plane centre.'
ctrl = empty('Camera_CTRL',root)
ctrl['screen_open'] = 0.0
ctrl['screen_flip'] = 0.0
ctrl['mode_dial'] = 0.0
ctrl['command_dial'] = 0.0
ctrl['shutter_press'] = 0.0
ctrl['_RNA_UI'] = {key:{'min':0.0,'max':1.0,'soft_min':0.0,'soft_max':1.0}
                   for key in ('screen_open','screen_flip','mode_dial','command_dial','shutter_press')}


def active(obj):
    for other in bpy.context.selected_objects:
        other.select_set(False)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj


def move_collection(obj,coll):
    for old in list(obj.users_collection):
        old.objects.unlink(obj)
    coll.objects.link(obj)


def finish(obj,uv=False):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.use_auto_smooth = True
    obj.data.auto_smooth_angle = math.radians(40)
    if uv:
        active(obj)
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=.02)
        bpy.ops.object.mode_set(mode='OBJECT')


def mesh(name,verts,faces,mats,parent=root,coll=model):
    data = bpy.data.meshes.new(name+'_Mesh')
    data.from_pydata(verts,[],faces)
    data.update()
    obj = bpy.data.objects.new(name,data)
    coll.objects.link(obj)
    obj.parent = parent
    for mat in mats:
        data.materials.append(mat)
    finish(obj)
    return obj


def bevel(obj,width,segments=1):
    active(obj)
    mod = obj.modifiers.new('Rounded low-poly edges','BEVEL')
    mod.width = min(width*MM,.45*min(obj.dimensions))
    mod.segments = segments
    bpy.ops.object.modifier_apply(modifier=mod.name)


def box(name,centre,dims,mat,rounding=0,parent=root,coll=model,segments=1):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,0))
    obj = bpy.context.object
    obj.name = name
    move_collection(obj,coll)
    obj.parent = parent
    obj.location = Vector(centre)*MM
    obj.scale = Vector(dims)*MM
    active(obj)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    obj.data.materials.append(mat)
    if rounding:
        bevel(obj,rounding,segments)
    finish(obj)
    return obj


def lathe(name,profile,mat,sides=32,parent=root,coll=model,centre=(0,0,0),axis='Z',grip=False):
    # profile contains (axis-position, radius) in millimetres, closed cross-section.
    verts=[]
    for height,radius in profile:
        for i in range(sides):
            angle = 2*math.pi*i/sides
            r = radius + ((.20 if i%2==0 else -.10) if grip and radius>profile[0][1]-.5 else 0)
            p = Vector((r*math.cos(angle),r*math.sin(angle),height))
            if axis=='Y':
                p = Vector((p.x,p.z,p.y))
            elif axis=='-Y':
                p = Vector((p.x,-p.z,p.y))
            verts.append(tuple((p+Vector(centre))*MM))
    faces=[]
    for j in range(len(profile)):
        for i in range(sides):
            faces.append((j*sides+i,j*sides+(i+1)%sides,
                          ((j+1)%len(profile))*sides+(i+1)%sides,
                          ((j+1)%len(profile))*sides+i))
    return mesh(name,verts,faces,[mat],parent,coll)


def origin(obj,point):
    # Translate only the mesh coordinates, keeping authored geometry stationary.
    offset = Vector(point)*MM
    obj.data.transform(Matrix.Translation(-offset))
    obj.location += offset


def join(objects,name):
    for other in bpy.context.selected_objects:
        other.select_set(False)
    for obj in objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
    obj=objects[0]
    obj.name=name
    finish(obj)
    return obj


def difference(obj,cutter):
    active(obj)
    mod=obj.modifiers.new('Real recessed opening','BOOLEAN')
    mod.operation='DIFFERENCE'
    mod.solver='EXACT'
    mod.object=cutter
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cutter,do_unlink=True)
    finish(obj)


def driver(obj,path,index,prop,expression):
    curve=obj.driver_add(path,index)
    var=curve.driver.variables.new()
    var.name='value'
    var.type='SINGLE_PROP'
    var.targets[0].id=ctrl
    var.targets[0].data_path='["'+prop+'"]'
    curve.driver.expression=expression


# Body, shallow mount cavity, sloping shoulders and chamfered grip.
body=box('Body_MainShell',(0,-9,35.5),(131.4,36,70),plastic,3.0,segments=2)
bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=27.3*MM,depth=45*MM,
                                  location=(-9*MM,5.5*MM,37.7*MM),rotation=(math.pi/2,0,0))
cutter=bpy.context.object
difference(body,cutter)
top=box('Body_TopShoulders',(0,-8,69.3),(126,33,7.4),edge,2.3,segments=2)
base=box('Body_BaseTrim',(0,-8,2.0),(128,34,3.5),rubber,1.3)

outline=[(28,-16),(54,-16),(62,-11),(65.7,0),(64.5,20),(59,35),
         (52,42),(42,41),(34,35),(30,25),(28,15),(27.8,0)]
verts=[]
for z,inset in ((1.0,1.5),(4.0,0),(58.0,0),(68.0,1.0)):
    for x,y in outline:
        xx=46+(x-46)*(1-inset/24)
        yy=10+(y-10)*(1-inset/31)
        zz=z-(.075*(y+16) if z>60 else 0)
        verts.append((xx*MM,yy*MM,zz*MM))
n=len(outline)
faces=[tuple(reversed(range(n))),tuple(range(3*n,4*n))]
faces += [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
          for j in range(3) for i in range(n)]
grip=mesh('Body_SculptedGrip',verts,faces,[rubber,plastic])
for f in grip.data.polygons:
    f.material_index=1 if f.index<2 else 0
    f.use_smooth=f.index>=2
bevel(grip,.7)
thumb=box('Body_ThumbRubber',(48,-28,48),(26,3.2,36),rubber,3.0,segments=2)

# Trapezoidal EVF housing, plain front face, open eyecup and hotshoe rails.
evf_shape=[(-37,69),(-32,78),(-25,86.4),(7,86.4),(15,78),(19,69)]
v=[(x*MM,y*MM,z*MM) for y in (-21,8) for x,z in evf_shape]
n=len(evf_shape)
f=[tuple(reversed(range(n))),tuple(range(n,2*n))]
f += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
evf=mesh('Body_EVF_Housing',v,f,[plastic])
bevel(evf,1.1,2)
evf_support=box('EVF_RearSupport',(-9,-26,76.0),(28,15,20),plastic,2.8,segments=2)
evf_pocket=box('EVF_OpticPocket',(-9,-33.2,77.7),(20.5,12,12.5),dark,1.8,segments=2)
difference(evf_support,evf_pocket)
eyecup=box('Camera_Eyecup',(-9,-33.2,77.5),(32,9,22),rubber,3.0,segments=2)
cutter=box('EyecupCut',(-9,-33.2,77.7),(20,14,12),dark,2.2,segments=2)
difference(eyecup,cutter)
evf_glass=box('EVF_Glass',(-9,-32,77.7),(19,.55,11),sensor,1.7,segments=2)
evf_core=box('EVF_InnerOptic',(-9,-32.35,77.7),(11,.25,8),glass,1.7,segments=2)
shoe=[box('Hotshoe_Base',(-9,-4.5,87.0),(21,21,1.0),rubber,.4)]
for x in (-17.7,-.3):
    shoe.append(box('Hotshoe_Rail',(x,-4.5,88.6),(2.3,20,2.8),silver,.4))
shoe.append(box('Hotshoe_Floor',(-9,-4.5,87.8),(14.5,18,.6),silver,.25))
for x in (-13,-9,-5):
    shoe.append(box('Hotshoe_Contact',(x,1,88.2),(1.6,3,.3),gold,.2))
body=join([body,top,base,grip,thumb,evf,evf_support]+shoe,'Camera_Body')
eyecup=join([eyecup,evf_glass,evf_core],'Camera_Viewfinder')

# Visible metal bayonet and a simplified sensor behind the real opening.
mount=lathe('Camera_LensMount',[(8,28),(8,32.3),(10,35.6),(15.7,35.6),
                              (17,34.8),(17,27.55),(8,27.55)],silver,48,
             centre=(-9,0,37.7),axis='Y')
mount_bits=[mount]
for a in (math.radians(45),math.radians(135),math.radians(225),math.radians(315)):
    x=-9+32.1*math.cos(a)
    z=37.7+32.1*math.sin(a)
    mount_bits.append(lathe('Mount_Screw',[(0,.05),(0,1.05),(.30,1.05),(.30,.05)],dark,12,
                            centre=(x,17,z),axis='Y'))
mount_bits.append(box('Mount_AlignmentStroke',(-9,17.2,70.4),(1.4,.3,2.8),green,.2))
mount=join(mount_bits,'Camera_LensMount')
sensor_back=lathe('Sensor_CavityFloor',[(0,.05),(0,26.8),(.8,26.8),(.8,.05)],dark,48,
                  centre=(-9,-16.5,37.7),axis='Y')
sensor_border=box('Sensor_Frame',(-9,-15.5,37.7),(40,1,28),edge,1.0)
sensor_glass=box('Sensor_Glass',(-9,-14.8,37.7),(36,.35,24),sensor,.55)
sensor_part=join([sensor_back,sensor_border,sensor_glass],'Camera_Sensor')
socket=empty('LensMount_SOCKET',root)
socket.location=(-9*MM,17*MM,37.7*MM)
socket.rotation_euler.x=-math.pi/2
socket['note']='Mate existing Lens_ROOT here, with zero local location/rotation and unit scale.'
socket['optical_axis']='local +Z = camera forward +Y'

# Main controls have their own useful local origins and meshes.
mode=lathe('Camera_ModeDial',[(0,7.2),(.5,8.7),(3.5,8.7),(4,8.0),(4,.05),(0,.05)],rubber,48,
           centre=(43,-9,72.7),grip=True)
ticks=[]
for i in range(8):
    a=i*2*math.pi/8
    tick=box('Mode_Tick',(43+6.0*math.cos(a),-9+6.0*math.sin(a),76.9),(1.7,.65,.24),ink,.1)
    tick.rotation_euler.z=a
    ticks.append(tick)
mode=join([mode]+ticks,'Camera_ModeDial')
origin(mode,(43,-9,72.7))
driver(mode,'rotation_euler',2,'mode_dial','5.759586531581287*min(max(value,0),1)')
command=lathe('Camera_CommandDial',[(0,5.5),(.4,6.7),(3.0,6.7),(3.3,6.1),(3.3,.05),(0,.05)],rubber,40,
              centre=(46,9.0,69),grip=True)
origin(command,(46,9.0,69))
driver(command,'rotation_euler',2,'command_dial','6.283185307179586*value')
shutter_axis=empty('Shutter_AXIS',root)
shutter_axis.location=(49*MM,27*MM,64.7*MM)
shutter_axis.rotation_euler.x=-math.atan(.075)
shutter_trim=lathe('Camera_ShutterSeat',[(0,5.5),(.3,6),(1,6), (1,4.8),(0,4.8)],silver,32,
                   parent=shutter_axis)
shutter=lathe('Camera_ShutterButton',[(0,.05),(0,4.8),(.5,5.0),(1.5,4.5),(1.5,.05)],plastic,32,
              centre=(0,0,.8),parent=shutter_axis)
origin(shutter,(0,0,.8))
driver(shutter,'location',2,'shutter_press','.0008-.00065*min(max(value,0),1)')
record=lathe('Camera_RecordButton',[(0,.05),(0,2.6),(.6,2.6),(.9,2.0),(.9,.05)],red,20,
             centre=(27,5,72.8))
power=lathe('Power_Dial',[(0,.05),(0,7),(1.8,7),(2.3,6.5),(2.3,.05)],rubber,32,
            centre=(-50,-9,72.7))
lever=box('Power_Lever',(-44.5,-9,74.5),(12,4,2),plastic,.8)
power=join([power,lever],'Camera_PowerLever')
origin(power,(-50,-9,72.7))
backwheel=lathe('Camera_BackWheel',[(0,.05),(0,9),(1,9.5),(2.2,9.5),(2.7,8.6),(2.7,.05)],rubber,40,
                centre=(44,-28.7,29),axis='-Y',grip=True)
centre_button=lathe('Wheel_Centre',[(0,.05),(0,3.6),(.45,3.6),(.45,.05)],edge,24,
                    centre=(44,-31.5,29),axis='-Y')
backwheel=join([backwheel,centre_button],'Camera_BackWheel')
origin(backwheel,(44,-28.7,29))
release=box('Camera_LensRelease',(-49,11,37.5),(8,4.0,13),rubber,1.8,segments=2)
origin(release,(-49,11,37.5))
fixed=[]
for x,z,r in ((31,61,3.4),(48,61,2.6),(28,44,2.7),(34,12,2.8),(49,12,2.8),(-51,65,2.9)):
    fixed.append(lathe('Rear_FunctionButton',[(0,.05),(0,r),(.8,r),(1.3,r-.35),(1.3,.05)],
                       rubber,20,centre=(x,-28.5,z),axis='-Y'))
# A few geometric marks replace tiny printed text.
fixed.append(box('Menu_Icon',(-51,-30.0,65),(2.5,.3,.7),ink,.12))
for z in (28,30):
    fixed.append(box('Wheel_Icon',(44,-31.9,z),(2.2,.25,.35),ink,.08))
fixed.append(box('Rear_StatusLight',(27,-29.4,7),(1.3,.5,1.3),green,.25))
create_battery_door(root,model,plastic,dark)
fixed.append(box('Side_PortCover',(-65.7,-4,31),(1.6,20,37),rubber,1.2))
for x in (-60.3,60.3):
    lug=box('Strap_Lug',(x,-2,67),(5,6,7),silver,.8)
    hole=box('Strap_Hole',(x,-2,67),(2.3,8,3.4),dark,.45)
    difference(lug,hole)
    fixed.append(lug)
fixed_buttons=join(fixed,'Camera_FixedDetails')

# True two-axis flip screen, with separate frame and display surface.
hinge=empty('Screen_Hinge',root)
hinge.location=(-66.2*MM,-32.2*MM,33*MM)
hinge['axis']='local Z, 0..175 degree outward side swing'
tilt=empty('Screen_Tilt',hinge)
tilt.location=(42.5*MM,0,0)
tilt['axis']='local X, 0..180 degree display flip; swing open before rotating'
driver(hinge,'rotation_euler',2,'screen_open','-3.0543261909900767*min(max(value,0),1)')
driver(tilt,'rotation_euler',0,'screen_flip','3.141592653589793*min(max(value,0),1)')
spine=lathe('Screen_HingeSpine',[(-24,.05),(-24,2.3),(24,2.3),(24,.05)],rubber,16,
            centre=(-66.2,-32.2,33))
bridge=box('Screen_HingeBridge',(-63.0,-29.1,33),(6,5,46),rubber,.8)
spine=join([spine,bridge],'Camera_ScreenHinge')
frame=box('Camera_ScreenFrame',(0,0,0),(78.4,4.6,51.8),rubber,1.7,parent=tilt,segments=2)
display=box('Camera_Display',(0,-2.40,0),(69.0,.32,43.2),glass,1.2,parent=tilt,segments=2)
back_inset=box('Screen_BackInset',(0,2.35,0),(70,.22,43),plastic,1.3,parent=tilt)
frame=join([frame,back_inset],'Camera_ScreenFrame')
display['note']='Independent display material slot for later gameplay photos / screen render.'

# Removable, unbranded body cap. Its local +Z agrees with the lens mount.
cap_root=empty('CameraCap_ROOT',socket,cap_collection)
cap=lathe('Camera_BodyCap',[(-1.1,25.6),(0,25.6),(0,33.1),(.7,34.4),
                           (4.0,34.4),(4.7,33.6),(4.7,.05),(-1.1,.05)],
          rubber,48,parent=cap_root,coll=cap_collection)
cap_ridge=lathe('Cap_CentreRing',[(0,22.9),(0,24),(0.45,24),(0.45,22.9)],plastic,48,
                parent=cap_root,coll=cap_collection,centre=(0,0,4.7))
cap_mark=box('Cap_AlignmentMark',(0,-31,5.0),(1.1,2,.35),green,.15,
             parent=cap_root,coll=cap_collection)
cap=join([cap,cap_ridge,cap_mark],'Camera_BodyCap')
cap_root['note']='A separate rigid prop at the same mating pivot as the interchangeable lens.'
hotshoe_socket=empty('Hotshoe_SOCKET',root)
hotshoe_socket.location=(-9*MM,-4.5*MM,90*MM)

all_meshes=[o for o in list(model.objects)+list(cap_collection.objects) if o.type=='MESH']
for obj in all_meshes:
    finish(obj,uv=True)
    assert all(abs(s-1)<1e-6 for s in obj.scale),obj.name
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    assert all(e.is_manifold for e in bm.edges),obj.name
    bad=[f for f in bm.faces if f.calc_area()<=1e-14]
    if bad:
        print('DEGENERATE_FACES',obj.name,[(f.calc_area(),[list(v.co*1000) for v in f.verts]) for f in bad[:4]])
    assert not bad,obj.name
    assert bm.calc_volume(signed=True)>0,obj.name
    bm.free()


def update(open_value=0,flip_value=0):
    ctrl['screen_open']=float(open_value)
    ctrl['screen_flip']=float(flip_value)
    ctrl.update_tag()
    bpy.context.view_layer.update()


def bvh(obj):
    obj.data.calc_loop_triangles()
    return BVHTree.FromPolygons([obj.matrix_world@v.co for v in obj.data.vertices],
                                [t.vertices for t in obj.data.loop_triangles],all_triangles=True)


screen_samples=[]
for opening,flip in ((0,0),(.37,0),(1,0),(1,.5),(1,1),(0,1)):
    update(opening,flip)
    hits=len(bvh(frame).overlap(bvh(body)))
    assert hits==0,(opening,flip,hits)
    screen_samples.append({'open':opening,'flip':flip,'frame_body_intersections':hits})
update()
for obj in all_meshes:
    obj.data.calc_loop_triangles()
triangles=sum(len(o.data.loop_triangles) for o in all_meshes)
assert triangles<16000,triangles
report={'source_assembly':SOURCE.name,'source_sha256':SOURCE_HASH,'native_only':True,
        'camera_axes':'+Y forward, +Z up','unit_scale':1,'triangles':triangles,
        'meshes':[{'name':o.name,'triangles':len(o.data.loop_triangles),'uv':True,'closed_surface':True}
                  for o in all_meshes], 'screen_samples':screen_samples}

# A simple studio is kept separate from reusable prop collections.
world=bpy.data.worlds.new('STUDIO_SoftWorld')
world.use_nodes=True
world.node_tree.nodes['Background'].inputs['Color'].default_value=(.76,.83,.88,1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value=.45
scene.world=world
floor_mat=material('STUDIO_Background',(.72,.78,.76),.9)
floor=box('STUDIO_Ground',(0,0,-1.8),(4000,4000,2),floor_mat,parent=None,coll=studio)


def point_at(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()


for name,location,power,size in (
        ('STUDIO_Key',(.18,.20,.30),3.2,.23),
        ('STUDIO_Fill',(-.20,.05,.15),1.8,.20),
        ('STUDIO_Rim',(.02,-.20,.25),3.0,.18)):
    data=bpy.data.lights.new(name,'AREA')
    data.energy=power
    data.shape='DISK'
    data.size=size
    obj=bpy.data.objects.new(name,data)
    studio.objects.link(obj)
    obj.location=location
    point_at(obj,(0,0,.04))
camera_data=bpy.data.cameras.new('STUDIO_Camera')
camera=bpy.data.objects.new('STUDIO_Camera',camera_data)
studio.objects.link(camera)
camera_data.type='ORTHO'
camera_data.clip_start=.0005
camera_data.clip_end=20
scene.camera=camera
studio.hide_viewport=True


def view(camera_position,target,scale):
    camera.location=camera_position
    point_at(camera,target)
    camera.data.ortho_scale=scale
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.clip_start=.0005
                space.clip_end=10
                space.region_3d.view_location=target
                space.region_3d.view_distance=scale*1.1
                space.region_3d.view_rotation=camera.rotation_euler.to_quaternion()
                space.region_3d.view_perspective='ORTHO'
                space.shading.type='SOLID'
                space.shading.color_type='MATERIAL'


def render(name):
    scene.render.filepath=str(OUT/name)
    bpy.ops.render.render(write_still=True)


notes=bpy.data.texts.new('README_CAMERA')
notes.write('UNBRANDED MIRRORLESS CAMERA - NATIVE GAME PROP\n\n'
            'Camera_ROOT: base plane, +Y forward, +Z up. Metres, unit scales, UVs.\n'
            'LensMount_SOCKET local +Z mates with the existing Lens_ROOT.\n'
            'Camera_CTRL custom properties: screen_open, screen_flip, mode_dial,\n'
            'command_dial, shutter_press are continuous normalized preview inputs.\n'
            'Swing the screen open before rotating its second axis.\n'
            'MODEL_CameraCap is a separate detachable body cap.\n'
            'MODEL_CameraBody is the reusable camera; STUDIO is preview only.\n'
            'No brand logos, tiny product lettering or external camera textures.\n'
            'Blender drivers are previews and need equivalent Unity runtime controls later.\n')
active(root)
view((.18,.24,.14),(0,0,.041),.21)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'MirrorlessCamera_LowPoly.blend'))
render('Preview_Camera_Front.png')
cap.hide_render=True
cap.hide_set(True)
render('Preview_Camera_Mount.png')
cap.hide_render=False
cap.hide_set(False)
view((.16,-.25,.15),(0,-.009,.044),.215)
render('Preview_Camera_Back.png')
update(1,1)
view((.18,-.27,.17),(-.025,-.015,.043),.30)
render('Preview_Camera_ScreenOpen.png')
update()

# Append the user's existing lens and hood collections for a separate assembly file.
with bpy.data.libraries.load(str(SOURCE),link=False) as (available,requested):
    requested.collections=['MODEL_ZoomLens','MODEL_LensHood']
for coll in requested.collections:
    scene.collection.children.link(coll)
lens=bpy.data.objects['Lens_ROOT']
lens.parent=socket
lens.location=(0,0,0)
lens.rotation_euler=(0,0,0)
lens.scale=(1,1,1)
zoom=bpy.data.objects['Zoom_CTRL']
zoom_action=zoom.animation_data.action
zoom.animation_data.action=None
zoom['zoom']=0.0
zoom.update_tag()
hood_ctrl=bpy.data.objects['Hood_CTRL']
hood_ctrl['mount']=1.0
hood_ctrl['reversed']=False
hood_ctrl.update_tag()
cap.hide_render=True
cap.hide_set(True)
bpy.context.view_layer.update()
camera_collision=[]
moving_meshes=[o for coll in requested.collections for o in coll.objects if o.type=='MESH']
for value in (0,.37,1):
    zoom['zoom']=float(value)
    zoom.update_tag()
    bpy.context.view_layer.update()
    assert all(abs(v-1)<1e-7 for v in lens.scale)
    assert abs(bpy.data.objects['FrontBarrel_SLIDE'].location.z-.055*value)<1e-6
    for obj in moving_meshes:
        hits=len(bvh(obj).overlap(bvh(body)))
        assert hits==0,(value,obj.name,hits)
    camera_collision.append({'zoom':value,'body_lens_hood_surface_intersections':0})
zoom.animation_data.action=zoom_action
scene.frame_set(1)
bpy.context.view_layer.update()
report['assembly_samples']=camera_collision
report['source_unchanged']=hashlib.sha256(SOURCE.read_bytes()).hexdigest()==SOURCE_HASH
assert report['source_unchanged']

# The combined file is a presentation pose; independent camera remains at identity.
root.rotation_euler.x=math.radians(6)
bpy.context.view_layer.update()
assembly_meshes=all_meshes+[o for coll in requested.collections for o in coll.objects if o.type=='MESH']
bottom=min((o.matrix_world@v.co).z for o in assembly_meshes if o!=cap for v in o.data.vertices)
root.location.z=-bottom
bpy.context.view_layer.update()
active(root)
view((.29,.37,.23),(-.005,.061,.060),.36)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Camera_WithLensAndHood.blend'))
render('Preview_Camera_CompleteKit.png')
zoom.animation_data.action=None
zoom['zoom']=1.0
zoom.update_tag()
bpy.context.view_layer.update()
view((.32,.41,.25),(-.005,.083,.069),.42)
render('Preview_Camera_ZoomExtended.png')
(OUT/'camera_check.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print('CAMERA_OK',json.dumps(report))
