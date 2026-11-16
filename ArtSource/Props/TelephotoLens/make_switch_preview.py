"""Closeup preview of the three independent left/right sliding controls."""
import bpy
import math
from pathlib import Path
from mathutils import Vector

out = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(out/'ZoomLens_LowPoly_v3.blend'))
scene = bpy.context.scene
zoom = bpy.data.objects['Zoom_CTRL']
zoom.animation_data.action = None
zoom['zoom'] = 0.0
patterns = {
    'Upper':((1,0),(7,0),(37,1),(67,1),(97,0),(121,0)),
    'Middle':((1,1),(22,1),(52,0),(82,0),(112,1),(121,1)),
    'Lower':((1,0),(37,0),(67,1),(97,1),(121,0))}
for name,keys in patterns.items():
    ctrl = bpy.data.objects['Switch_'+name+'_CTRL']
    for frame,value in keys:
        ctrl['position'] = float(value)
        ctrl.keyframe_insert(data_path='["position"]',frame=frame)
    for curve in ctrl.animation_data.action.fcurves:
        for key in curve.keyframe_points:
            key.interpolation = 'LINEAR'

body = bpy.data.objects['Lens_Body']
assembly = bpy.data.objects['SwitchAssembly_ROOT']
normal = Vector((math.cos(math.radians(-20)),math.sin(math.radians(-20)),0))
camera = scene.camera
camera.location = body.matrix_world @ (normal*.16+Vector((0,0,.0255)))
camera.rotation_euler = (assembly.matrix_world.translation-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.ortho_scale = .031
scene.frame_start=1
scene.frame_end=121
scene.frame_step=2
scene.render.fps=15
scene.render.resolution_x=544
scene.render.resolution_y=640
scene.render.resolution_percentage=100
scene.render.engine='BLENDER_EEVEE'
scene.eevee.taa_render_samples=32
scene.eevee.use_gtao=True
scene.eevee.gtao_distance=.004
scene.eevee.use_soft_shadows=True
scene.render.image_settings.file_format='FFMPEG'
scene.render.ffmpeg.format='MPEG4'
scene.render.ffmpeg.codec='H264'
scene.render.ffmpeg.constant_rate_factor='MEDIUM'
scene.render.filepath=str(out/'Switches_Preview_v3.mp4')
bpy.ops.render.render(animation=True)
print('SWITCH_PREVIEW_DONE',scene.render.filepath)
