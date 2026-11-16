"""Check saved camera files and controls, without rewriting the native assets."""
import bpy
import hashlib
import json
import math
from pathlib import Path
from mathutils import Vector

out=Path(__file__).resolve().parent
report=json.loads((out/'camera_check.json').read_text(encoding='utf-8'))
source=out.parent/'LensHood'/'LensHood_WithLens.blend'
assert hashlib.sha256(source.read_bytes()).hexdigest()==report['source_sha256']
bpy.ops.wm.open_mainfile(filepath=str(source))
source_rim=[tuple(v.co) for v in bpy.data.objects['Lens_FrontRim'].data.vertices]

bpy.ops.wm.open_mainfile(filepath=str(out/'MirrorlessCamera_LowPoly.blend'))
root=bpy.data.objects['Camera_ROOT']
assert root.parent is None and root.location.length<1e-8
assert tuple(root.rotation_euler)==(0,0,0)
assert tuple(root.scale)==(1,1,1)
assert bpy.context.scene.unit_settings.scale_length==1
ctrl=bpy.data.objects['Camera_CTRL']
assert not ctrl.animation_data
frame=bpy.data.objects['Camera_ScreenFrame']
assert frame.parent.name=='Screen_Tilt' and frame.parent.parent.name=='Screen_Hinge'
body=bpy.data.objects['Camera_Body']
body_matrix=body.matrix_world.copy()
control_samples=[]
for value in (0.0,.37,1.0,.15,0.0):
    for prop in ('screen_open','mode_dial','command_dial','shutter_press'):
        ctrl[prop]=value
    ctrl.update_tag()
    bpy.context.view_layer.update()
    assert abs(bpy.data.objects['Screen_Hinge'].rotation_euler.z+math.radians(175)*value)<1e-6
    assert abs(bpy.data.objects['Camera_ModeDial'].rotation_euler.z-math.radians(330)*value)<1e-6
    assert abs(bpy.data.objects['Camera_ShutterButton'].location.z-(.0008-.00065*value))<1e-7
    assert body.matrix_world==body_matrix
    control_samples.append(value)
meshes=[o for o in list(bpy.data.collections['MODEL_CameraBody'].objects)
        +list(bpy.data.collections['MODEL_CameraCap'].objects) if o.type=='MESH']
for obj in meshes:
    obj.data.calc_loop_triangles()
assert sum(len(o.data.loop_triangles) for o in meshes)==report['triangles']

bpy.ops.wm.open_mainfile(filepath=str(out/'Camera_WithLensAndHood.blend'))
scene=bpy.context.scene
scene.frame_set(1)
lens=bpy.data.objects['Lens_ROOT']
socket=bpy.data.objects['LensMount_SOCKET']
assert lens.parent==socket and lens.location.length<1e-8
assert tuple(lens.rotation_euler)==(0,0,0) and tuple(lens.scale)==(1,1,1)
assert [tuple(v.co) for v in bpy.data.objects['Lens_FrontRim'].data.vertices]==source_rim
assert bpy.data.objects['Camera_BodyCap'].hide_render
assert bpy.data.images['Lens_Markings_2048x1024_sRGB'].packed_file
zoom=bpy.data.objects['Zoom_CTRL']
assert zoom.animation_data.action is not None
zoom.animation_data.action=None
hood=bpy.data.objects['Hood_ROOT']
moving=bpy.data.objects['FrontBarrel_SLIDE']
zoom['zoom']=0.0
zoom.update_tag()
bpy.context.view_layer.update()
start=moving.matrix_world.translation.copy()
hood_start=hood.matrix_world.translation.copy()
body_matrix=bpy.data.objects['Camera_Body'].matrix_world.copy()
axis=socket.matrix_world.to_quaternion()@Vector((0,0,1))
for value in (.37,1.0,0.0):
    zoom['zoom']=value
    zoom.update_tag()
    bpy.context.view_layer.update()
    assert (moving.matrix_world.translation-start-axis*.055*value).length<1e-6
    assert (hood.matrix_world.translation-hood_start-axis*.055*value).length<1e-6
    assert bpy.data.objects['Camera_Body'].matrix_world==body_matrix
result={'standalone_root_identity':True,'reopened_control_samples':control_samples,
        'two_axis_screen_hierarchy':True,'lens_mating_transform_valid':True,
        'zoom_and_hood_follow_camera_axis':True,'user_front_rim_preserved':True,
        'source_unchanged':True,'mesh_triangles':report['triangles']}
(out/'saved_file_check.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print('SAVED_CAMERA_OK',json.dumps(result))
