"""Render a small looping motion preview without changing the native blend."""
import bpy
from pathlib import Path

out = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(out / 'ZoomLens_LowPoly_v2.blend'))
scene = bpy.context.scene
ctrl = bpy.data.objects['Zoom_CTRL']
ctrl.animation_data.action = None
for frame, value in ((1, 0.0), (7, 0.0), (55, 1.0), (67, 1.0), (115, 0.0), (121, 0.0)):
    ctrl['zoom'] = value
    ctrl.keyframe_insert(data_path='["zoom"]', frame=frame)
for curve in ctrl.animation_data.action.fcurves:
    for key in curve.keyframe_points:
        key.interpolation = 'LINEAR'
scene.frame_start = 1
scene.frame_end = 121
scene.frame_step = 2
scene.render.fps = 15
scene.render.resolution_x = 640
scene.render.resolution_y = 640
scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.taa_render_samples = 24
scene.eevee.use_gtao = True
scene.eevee.gtao_distance = 0.015
scene.eevee.use_soft_shadows = True
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
scene.render.ffmpeg.constant_rate_factor = 'MEDIUM'
scene.render.filepath = str(out / 'Zoom_Preview_v2.mp4')
bpy.ops.render.render(animation=True)
print('ZOOM_PREVIEW_DONE', scene.render.filepath)
