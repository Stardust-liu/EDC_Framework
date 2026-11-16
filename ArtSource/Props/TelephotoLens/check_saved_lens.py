"""Verify the saved asset and direct (non-timeline) control of arbitrary zoom values."""
import bpy
import bmesh
import json
import math
from pathlib import Path

out = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(out / 'ZoomLens_LowPoly_v2.blend'))
ctrl = bpy.data.objects['Zoom_CTRL']
ring = bpy.data.objects['Lens_ZoomRing']
slide = bpy.data.objects['FrontBarrel_SLIDE']
fixed_housing = bpy.data.objects['Lens_FrontHousing']
inner = bpy.data.objects['Lens_WhiteInnerBarrel']
front_rim = bpy.data.objects['Lens_FrontRim']
front = bpy.data.objects['Lens_FrontGlass']
meshes = [o for o in bpy.data.collections['MODEL_ZoomLens'].objects if o.type == 'MESH']
assert len(meshes) == 6
assert bpy.data.images['Lens_Markings_2048x1024_sRGB'].packed_file is not None
assert bpy.context.scene.unit_settings.scale_length == 1
assert list(bpy.data.objects['Lens_ROOT'].location) == [0, 0, 0]
for obj in meshes:
    assert all(abs(v - 1) < 1e-7 for v in obj.scale)
    assert obj.data.uv_layers
    assert 'canon' not in obj.name.lower()
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    assert all(edge.is_manifold for edge in bm.edges), obj.name
    assert all(face.calc_area() > 1e-14 for face in bm.faces), obj.name
    bm.free()

# Verify the mechanism still works without the preview action.
ctrl.animation_data.action = None
fixed_housing_matrix = fixed_housing.matrix_world.copy()
fixed_housing_vertices = [fixed_housing.matrix_world @ v.co for v in fixed_housing.data.vertices]
results = []
for i, zoom in enumerate((0.0, 0.15, 0.37, 0.74, 1.0, 0.37, 0.0)):
    ctrl['zoom'] = zoom
    ctrl.update_tag()
    bpy.context.scene.frame_set(i + 1)
    bpy.context.view_layer.update()
    assert abs(ring.rotation_euler.z - math.radians(-100 * zoom)) < 1e-6
    assert abs(slide.location.z - .055 * zoom) < 1e-6
    assert abs(inner.matrix_world.translation.z - .055 * zoom) < 1e-6
    assert abs(front_rim.matrix_world.translation.z - .055 * zoom) < 1e-6
    assert abs(front.matrix_world.translation.z - .055 * zoom) < 1e-6
    assert fixed_housing.matrix_world == fixed_housing_matrix
    assert all((fixed_housing.matrix_world @ v.co - original).length < 1e-8
               for v, original in zip(fixed_housing.data.vertices, fixed_housing_vertices))
    assert abs(ring.matrix_world.translation.z) < 1e-8
    assert abs(ctrl['focal_length_mm'] - (70 + 130 * zoom)) < 1e-4
    results.append({'zoom': zoom, 'focal_length_mm': ctrl['focal_length_mm'],
                    'front_extension_mm': front.matrix_world.translation.z * 1000})

result = {'reopened_saved_file': True, 'direct_control_without_preview_action': True,
          'fixed_focus_ring_and_front_collar_verified': True,
          'extension_occurs_only_at_front_white_inner_barrel': True,
          'packed_texture': True, 'mesh_count': len(meshes), 'samples': results}
(out / 'reopen_check.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
print('SAVED_LENS_OK', json.dumps(result))
