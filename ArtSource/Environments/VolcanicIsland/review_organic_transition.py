"""Reopen and verify the organic surface; frame a real painted-boundary closeup."""
import bpy
import bmesh
import json
from pathlib import Path
from mathutils import Vector

out=Path(__file__).resolve().parent
path=out/'VolcanicIsland_Artpass_v5.blend'
bpy.ops.wm.open_mainfile(filepath=str(path))
terrain=bpy.data.objects['MainIsland_BasaltMass']
verified=[]
for name in ('MainIsland_BasaltMass','SeaArch_Basalt','SeaArch_CompanionNeedle'):
    obj=bpy.data.objects[name]
    bm=bmesh.new(); bm.from_mesh(obj.data)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges),name
    assert bm.calc_volume(signed=True)>0
    bm.free()
    assert len(obj.data.materials)==1
    assert obj.data.materials[0].name=='ART_Terrain_OrganicGrassRock'
    assert obj.data.vertex_colors.get('TerrainCoverage') is not None
    verified.append(name)
assert bpy.data.images['Basalt_Stylized_Albedo_Packed'].packed_file
colors=terrain.data.vertex_colors['TerrainCoverage']
weight=[0.0]*len(terrain.data.vertices); counts=[0]*len(weight)
for loop in terrain.data.loops:
    index=loop.vertex_index
    weight[index]+=colors.data[loop.index].color[0]
    counts[index]+=1
weight=[value/max(count,1) for value,count in zip(weight,counts)]
candidates=[v for v in terrain.data.vertices if .2<weight[v.index]<.8
            and 950<v.co.x<1850 and 250<v.co.z<1100]
assert candidates
centre=Vector((1300,850,700))
vertex=min(candidates,key=lambda v:abs(weight[v.index]-.50)*4+(v.co-centre).length/900)
target=terrain.matrix_world@vertex.co
normal=(terrain.matrix_world.to_3x3()@vertex.normal).normalized()
camera=bpy.data.objects['CAM_GrassRock_Transition_Detail']
camera.data.lens=40
camera.location=target+normal*450+Vector((80,-80,100))
camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
scene=bpy.context.scene
scene.camera=bpy.data.objects['CAM_MainComposition_24mm']
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(path))
report_path=out/'organic_transition_check.json'
report=json.loads(report_path.read_text(encoding='utf-8'))
report['saved_file_reopened']=True
report['closed_surface_orientation_verified']=verified
report['paintable_coverage_layer']='TerrainCoverage'
report['detail_target_world']=list(target)
report_path.write_text(json.dumps(report,indent=2),encoding='utf-8')
scene.camera=camera
scene.cycles.samples=64
scene.render.resolution_x=1200; scene.render.resolution_y=900; scene.render.resolution_percentage=100
scene.render.filepath=str(out/'Preview_v5_OrganicTransition_Detail.png')
bpy.ops.render.render(write_still=True)
print('SAVED_ORGANIC_SURFACE_OK',json.dumps(report),flush=True)
