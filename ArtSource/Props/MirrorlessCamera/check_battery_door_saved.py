"""Reopen repaired assets, preserve unrelated meshes, set a useful review view."""
import bpy
import hashlib
import json
from pathlib import Path
from mathutils import Vector

out=Path(__file__).resolve().parent
reports=json.loads((out/'battery_door_check.json').read_text(encoding='utf-8'))


def fingerprints():
    return {o.name:hashlib.sha256(repr((
        [tuple(v.co) for v in o.data.vertices],
        [tuple(p.vertices) for p in o.data.polygons],
        [[tuple(uv.uv) for uv in layer.data] for layer in o.data.uv_layers]
    )).encode()).hexdigest() for o in bpy.data.objects
        if o.type=='MESH' and not o.name.startswith('STUDIO_') and o.name!='Camera_FixedDetails'}


for item in reports:
    source=out/item['source']
    assert hashlib.sha256(source.read_bytes()).hexdigest()==item['source_sha256']
    bpy.ops.wm.open_mainfile(filepath=str(source))
    expected=fingerprints()
    bpy.ops.wm.open_mainfile(filepath=str(out/item['output']))
    current=fingerprints()
    assert all(current[name]==value for name,value in expected.items())
    door=bpy.data.objects['Camera_BatteryDoor']
    assert door.parent==bpy.data.objects['Camera_ROOT']
    root=door.parent
    target=root.matrix_world@Vector((.02,.004,.002))
    eye=root.matrix_world@Vector((.07,.05,-.17))
    rotation=(target-eye).to_track_quat('-Z','Y')
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.region_3d.view_location=target
                space.region_3d.view_rotation=rotation
                space.region_3d.view_distance=.19
                space.region_3d.view_perspective='ORTHO'
    meshes=[o for c in ('MODEL_CameraBody','MODEL_CameraCap')
            for o in bpy.data.collections[c].objects if o.type=='MESH']
    for obj in meshes:
        obj.data.calc_loop_triangles()
    item['camera_meshes']=len(meshes)
    item['camera_triangles']=sum(len(o.data.loop_triangles) for o in meshes)
    item['unrelated_meshes_and_uvs_unchanged']=True
    item['reopened']=True
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/item['output']))
(out/'battery_door_check.json').write_text(json.dumps(reports,indent=2),encoding='utf-8')
print('SAVED_HATCH_OK',json.dumps(reports))
