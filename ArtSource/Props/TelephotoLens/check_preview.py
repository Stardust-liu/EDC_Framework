"""Check the encoded preview and extract a frame through Blender's sequencer."""
import bpy
import json
from pathlib import Path

out = Path(__file__).resolve().parent
path = out / 'Zoom_Preview_v2.mp4'
bpy.ops.wm.read_factory_settings(use_empty=True)
clip = bpy.data.movieclips.load(str(path))
assert tuple(clip.size) == (640, 640), tuple(clip.size)
assert clip.frame_duration >= 60, clip.frame_duration
scene = bpy.context.scene
scene.render.fps = 15
scene.render.resolution_x = 640
scene.render.resolution_y = 640
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'
scene.view_settings.exposure = 0
scene.sequence_editor_create()
strip = scene.sequence_editor.sequences.new_movie('Encoded zoom preview',str(path),1,1)
scene.frame_set(29)
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = str(out / 'Preview_v2_MotionCheck.png')
bpy.ops.render.render(write_still=True)
result = {'file': path.name, 'size': list(clip.size),
          'frame_count': clip.frame_duration, 'fps': 15,
          'duration_seconds': clip.frame_duration/15,
          'extracted_frame': 29}
(out / 'preview_check.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print('VIDEO_OK',json.dumps(result))
