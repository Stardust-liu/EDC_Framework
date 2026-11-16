"""Check the actual delivered files, including saved attachment drivers."""
import bpy
import hashlib
import json
from pathlib import Path

out = Path(__file__).resolve().parent
report = json.loads((out/'hood_check.json').read_text(encoding='utf-8'))
source = out.parent/'TelephotoLens'/'ZoomLens_LowPoly_v3.blend'
assert hashlib.sha256(source.read_bytes()).hexdigest() == report['source_sha256']
bpy.ops.wm.open_mainfile(filepath=str(source))
source_front = [tuple(v.co) for v in bpy.data.objects['Lens_FrontRim'].data.vertices]
bpy.ops.wm.open_mainfile(filepath=str(out/'LensHood_LowPoly.blend'))
root = bpy.data.objects['Hood_ROOT']
assert root.parent is None and not root.animation_data
assert root.location.length < 1e-8
assert tuple(root.rotation_euler) == (0,0,0)
assert bpy.context.scene.unit_settings.scale_length == 1
assert len([o for o in bpy.data.collections['MODEL_LensHood'].objects if o.type=='MESH']) == 2
assert 'Lens_ROOT' not in bpy.data.objects

bpy.ops.wm.open_mainfile(filepath=str(out/'LensHood_WithLens.blend'))
scene = bpy.context.scene
scene.frame_set(1)
root = bpy.data.objects['Hood_ROOT']
ctrl = bpy.data.objects['Hood_CTRL']
zoom = bpy.data.objects['Zoom_CTRL']
assert zoom.animation_data.action is not None
zoom.animation_data.action = None
assert root.parent == bpy.data.objects['HoodMount_SOCKET']
assert root.parent.parent == bpy.data.objects['FrontBarrel_SLIDE']
assert all(driver.driver.is_valid for driver in root.animation_data.drivers)
samples = []
for reverse,mount,value in ((False,1,0),(False,.37,.37),(True,1,1),(False,1,0)):
    ctrl['reversed'] = reverse
    ctrl['mount'] = float(mount)
    zoom['zoom'] = float(value)
    ctrl.update_tag()
    zoom.update_tag()
    bpy.context.view_layer.update()
    assert abs(root.matrix_world.translation.z-(.119+.055*value+.010*(1-mount))) < 1e-6
    assert abs(root.rotation_euler.x-(3.141592653589793 if reverse else 0)) < 1e-6
    assert abs(root.rotation_euler.z+.5235987755982988*(1-mount)) < 1e-6
    samples.append({'reversed':reverse,'mount':mount,'zoom':value,'drivers_work':True})
assert [tuple(v.co) for v in bpy.data.objects['Lens_FrontRim'].data.vertices] == source_front
result = {'standalone_root_independent':True,'combined_saved_drivers_valid':True,
          'user_edited_front_rim_preserved':True,'source_lens_unchanged':True,'samples':samples}
(out/'saved_file_check.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print('SAVED_HOOD_OK',json.dumps(result))
