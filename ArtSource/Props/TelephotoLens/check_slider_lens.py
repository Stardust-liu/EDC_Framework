"""Reopen the delivered native asset, check independent travel and decode its preview."""
import bpy
import json
from pathlib import Path

out = Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(out / 'ZoomLens_LowPoly_v3.blend'))
scene = bpy.context.scene
zoom = bpy.data.objects['Zoom_CTRL']
assert zoom.animation_data.action is not None
zoom.animation_data.action = None
assembly = bpy.data.objects['SwitchAssembly_ROOT']
fixed = bpy.data.objects['Lens_FrontHousing']
fixed_matrix = fixed.matrix_world.copy()
assert assembly.parent == bpy.data.objects['Lens_Body']
switches = [(bpy.data.objects['Switch_'+name+'_CTRL'],
             bpy.data.objects['Lens_Switch_'+name])
            for name in ('Upper', 'Middle', 'Lower')]
for ctrl, paddle in switches:
    assert paddle.parent == ctrl and ctrl.parent == assembly
    assert not ctrl.animation_data

samples = []
for index, (ctrl, paddle) in enumerate(switches):
    before_other = [p.matrix_world.copy() for c,p in switches if c != ctrl]
    for position in (-.2, 0.0, .37, 1.0, 1.2, 0.0):
        ctrl['position'] = position
        ctrl.update_tag()
        bpy.context.view_layer.update()
        expected_y = -.003 + .006 * min(max(position, 0), 1)
        assert abs(paddle.location.y-expected_y) < 1e-7
        assert abs(paddle.location.x) < 1e-8 and abs(paddle.location.z) < 1e-8
        assert all(p.matrix_world == original for p,original in
                   zip((p for c,p in switches if c != ctrl), before_other))
    samples.append({'paddle':paddle.name, 'independent':True,
                    'continuous_and_clamped':True, 'travel_mm':6})

for value in (0.0, .37, 1.0, .74, 0.0):
    switch_matrices = [p.matrix_world.copy() for c,p in switches]
    zoom['zoom'] = value
    zoom.update_tag()
    bpy.context.view_layer.update()
    assert abs(bpy.data.objects['FrontBarrel_SLIDE'].location.z-.055*value) < 1e-7
    assert fixed.matrix_world == fixed_matrix
    assert all(p.matrix_world == original for (c,p),original in zip(switches,switch_matrices))
result = {'native_file':'ZoomLens_LowPoly_v3.blend', 'reopened':True,
          'original_zoom_action_retained':True, 'zoom_independent':True,
          'front_extension_preserved':True, 'switches':samples}

# Read the encoded output, rather than trusting render completion alone.
path = out / 'Switches_Preview_v3.mp4'
bpy.ops.wm.read_factory_settings(use_empty=True)
clip = bpy.data.movieclips.load(str(path))
assert tuple(clip.size) == (544,640), tuple(clip.size)
assert clip.frame_duration == 61, clip.frame_duration
scene = bpy.context.scene
scene.render.fps = 15
scene.render.resolution_x = 544
scene.render.resolution_y = 640
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'
scene.view_settings.exposure = 0
scene.sequence_editor_create()
scene.sequence_editor.sequences.new_movie('Encoded slider preview',str(path),1,1)
scene.frame_set(29)
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = str(out / 'Preview_v3_SwitchMotionCheck.png')
bpy.ops.render.render(write_still=True)
result['preview'] = {'file':path.name,'size':list(clip.size),
                     'frames':clip.frame_duration,'fps':15,'extracted_frame':29}
(out / 'slider_reopen_check.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print('SAVED_SLIDERS_OK',json.dumps(result))
