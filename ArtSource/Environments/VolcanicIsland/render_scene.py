"""Verify the native scene and render its actual 3D views."""
import bpy
import bmesh
import json
import sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

out=Path(__file__).resolve().parent
art='--art' in sys.argv
native=out/('VolcanicIsland_Artpass_v3.blend' if art else 'VolcanicIsland_Detailed_v2.blend')
bpy.ops.wm.open_mainfile(filepath=str(native))
scene=bpy.context.scene
assert scene.unit_settings.scale_length==1
arch=bpy.data.objects['SeaArch_Basalt']
assert not arch.modifiers
assert not arch.ray_cast(Vector((28,-180,32)),Vector((0,1,0)))[0]
assert arch.ray_cast(Vector((-100,-180,35)),Vector((0,1,0)))[0]
closed=[]
for name in (('MainIsland_BasaltMass','SeaArch_Basalt') if art else
             ('MainIsland_BasaltMass','SeaArch_Basalt','MainIsland_LowerHeadland_Basalt')):
    obj=bpy.data.objects[name]
    grass_name={'MainIsland_BasaltMass':'MainIsland_GrassCap','SeaArch_Basalt':'SeaArch_GrassCap'}.get(name)
    if grass_name and bpy.data.objects[grass_name].get('single_layer_surface',False):
        sys.path.insert(0,str(out))
        from surface_cleanup import check_combined_surface
        check_combined_surface(obj,bpy.data.objects[grass_name])
        closed.append(name+' + '+grass_name)
        continue
    bm=bmesh.new(); bm.from_mesh(obj.data)
    bad=sum(not e.is_manifold for e in bm.edges)
    assert bad==0,(name,bad)
    assert bm.calc_volume(signed=True)>0,name
    bm.free()
    closed.append(name)
assert all(all(abs(v-1)<1e-7 for v in o.scale) for o in bpy.data.objects)
assert not [i for i in bpy.data.images if i.source=='FILE' and not i.packed_file]
main_camera=bpy.data.objects['CAM_MainComposition_24mm']
peak=world_to_camera_view(scene,main_camera,Vector((700,900,1300) if art else (550,500,1000)))
arch_point=world_to_camera_view(scene,main_camera,bpy.data.objects['SeaArch_ROOT'].location+Vector((28,0,32)))
assert .60<peak.x<.82 and .7<peak.y<.99,tuple(peak)
assert .10<arch_point.x<.40 and .05<arch_point.y<.50,tuple(arch_point)
report={'native_reopened':True,'closed_landforms':closed,'real_arch_tunnel_ray_check':True,
        'metres_unit_scales':True,'self_contained_materials':True,
        'main_peak_normalized_camera':list(peak),'arch_opening_normalized_camera':list(arch_point)}
(out/('saved_artpass_check.json' if art else 'saved_scene_check.json')).write_text(json.dumps(report,indent=2),encoding='utf-8')

scene.camera=main_camera
scene.cycles.samples=128 if art else 72
scene.render.resolution_percentage=100
scene.render.resolution_x=1600
scene.render.resolution_y=900
scene.cycles.use_denoising=True
if art:
    scene.cycles.denoiser='OPENIMAGEDENOISE'
    pov=bpy.data.objects['CAM_GrassRidge_POV_28mm']
    terrain=bpy.data.objects['MainIsland_GrassCap']
    hit,point,normal,face=terrain.ray_cast(Vector((1650,730,2000)),Vector((0,0,-1)))
    if not hit:
        hit,point,normal,face=bpy.data.objects['MainIsland_BasaltMass'].ray_cast(Vector((1650,730,2000)),Vector((0,0,-1)))
    assert hit,'Ground viewpoint needs a terrain surface'
    pov.location=point+Vector((0,0,1.7))
    pov.rotation_euler=(bpy.data.objects['SeaArch_ROOT'].location+Vector((0,0,140))-pov.location).to_track_quat('-Z','Y').to_euler()
    bpy.data.objects['Explore_GrassRidge_EyeHeight'].location=pov.location
if hasattr(scene.cycles,'use_adaptive_sampling'):
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=.025
notes=bpy.data.texts.get('README_VOLCANIC_ISLAND')
notes.clear()
notes.write('VOLCANIC ISLAND - DETAILED 3D SCENE\n\n'
    'Metres, unit object scales. Broad grassy slopes and cliffs are separate editable meshes.\n'
    'The sea arch is a closed rock mesh with a real open tunnel.\n'
    'Main flanks include horizontal rock strata and independently editable grass shelves.\n'
    'Art pass summit: 1300 m. Earlier detailed pass: 1000 m.\n'
    'CAM_MainComposition_24mm: requested high wide viewpoint.\n'
    'CAM_Overview: inspect the full site; CAM_GrassRidge_POV_28mm: terrain eye-level study.\n'
    'Sea surface is static mesh geometry with procedural shading.\n'
    'Clouds and sea mist are Blender lighting / volume / shader layers.\n'
    'Packed basalt albedo; procedural vegetation, clouds and water. Unity shading is later work.\n'
    'A visual scene prototype; no player controller, traversal or gameplay has been implemented.\n')
for obj in bpy.context.selected_objects: obj.select_set(False)
root=bpy.data.objects['MainIsland_ROOT']; root.select_set(True)
bpy.context.view_layer.objects.active=root
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(native))
scene.render.filepath=str(out/('Preview_Artpass_Main.png' if art else 'Preview_Detailed_Main.png'))
bpy.ops.render.render(write_still=True)
print('RENDER_MAIN_COMPLETE',flush=True)

scene.camera=bpy.data.objects['CAM_Overview']
scene.render.resolution_x=1200; scene.render.resolution_y=900
scene.cycles.samples=40
scene.render.filepath=str(out/('Preview_Artpass_Overview.png' if art else 'Preview_Detailed_Overview.png'))
bpy.ops.render.render(write_still=True)
print('RENDER_OVERVIEW_COMPLETE',flush=True)

scene.camera=bpy.data.objects['CAM_GrassRidge_POV_28mm']
scene.render.resolution_x=1200; scene.render.resolution_y=675
scene.cycles.samples=40
scene.render.filepath=str(out/('Preview_Artpass_GroundPOV.png' if art else 'Preview_Detailed_GroundPOV.png'))
bpy.ops.render.render(write_still=True)
print('SCENE_RENDER_QA_OK',json.dumps(report),flush=True)
