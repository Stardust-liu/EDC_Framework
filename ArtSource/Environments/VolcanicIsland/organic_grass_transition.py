"""Continuous, erosion-shaped rock/grass transitions on a single welded skin."""
import bpy
import bmesh
import hashlib
import json
import math
from pathlib import Path
from mathutils import Vector

OUT=Path(__file__).resolve().parent
SOURCE=OUT/'VolcanicIsland_Artpass_v4.blend'
DEST=OUT/'VolcanicIsland_Artpass_v5.blend'
source_hash=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene

PAIRS=(('MainIsland_BasaltMass','MainIsland_GrassCap'),
       ('SeaArch_Basalt','SeaArch_GrassCap'),
       ('SeaArch_CompanionNeedle','CompanionNeedle_Grass'))
affected={name for pair in PAIRS for name in pair}


def fingerprints():
    return {o.name:hashlib.sha256(repr(([tuple(v.co) for v in o.data.vertices],
                [tuple(p.vertices) for p in o.data.polygons],
                [[tuple(v.uv) for v in layer.data] for layer in o.data.uv_layers])).encode()).hexdigest()
            for o in bpy.data.objects if o.type=='MESH' and o.name not in affected}


unchanged=fingerprints()
mask=bpy.data.node_groups.new('Terrain_OrganicGrassMask','ShaderNodeTree')
parameters=(('Grass coverage',.55,0,1),('Edge blend width',.06,.01,.35),
            ('Macro patch scale',.0055,.0005,.05),('Edge breakup',.18,0,.5),
            ('Bare cliff slope',.25,0,1),('Grassy slope',.57,0,1),
            ('Coastal bare height',28,0,200),('Coastal grass height',72,1,300))
for name,value,minimum,maximum in parameters:
    socket=mask.inputs.new('NodeSocketFloat',name)
    socket.default_value=value; socket.min_value=minimum; socket.max_value=maximum
mask.outputs.new('NodeSocketFloat','Grass Mask')
nodes=mask.nodes; links=mask.links
inputs=nodes.new('NodeGroupInput'); output=nodes.new('NodeGroupOutput')
geo=nodes.new('ShaderNodeNewGeometry')
separate=nodes.new('ShaderNodeSeparateXYZ'); links.new(geo.outputs['Normal'],separate.inputs[0])
position=nodes.new('ShaderNodeSeparateXYZ'); links.new(geo.outputs['Position'],position.inputs[0])


def wire(value,socket):
    if isinstance(value,(int,float)): socket.default_value=value
    else: links.new(value,socket)


def math_node(operation,a,b=None):
    node=nodes.new('ShaderNodeMath'); node.operation=operation
    wire(a,node.inputs[0])
    if b is not None: wire(b,node.inputs[1])
    return node.outputs[0]


def range_node(value,low,high):
    node=nodes.new('ShaderNodeMapRange'); node.clamp=True
    node.interpolation_type='SMOOTHSTEP'
    wire(value,node.inputs['Value']); wire(low,node.inputs['From Min']); wire(high,node.inputs['From Max'])
    node.inputs['To Min'].default_value=0; node.inputs['To Max'].default_value=1
    return node.outputs[0]


slope=range_node(separate.outputs['Z'],inputs.outputs['Bare cliff slope'],inputs.outputs['Grassy slope'])
macro=nodes.new('ShaderNodeTexNoise'); macro.inputs['Detail'].default_value=2.3
links.new(geo.outputs['Position'],macro.inputs['Vector'])
links.new(inputs.outputs['Macro patch scale'],macro.inputs['Scale'])
macro_variation=math_node('MULTIPLY',math_node('SUBTRACT',macro.outputs['Fac'],.5),.60)

# Warped, anisotropic noise gives interrupted rock ribs rather than horizontal
# face-index strips. All masks are evaluated per shading point, not per face.
warp=nodes.new('ShaderNodeVectorMath'); warp.operation='SCALE'; warp.inputs['Scale'].default_value=46
links.new(macro.outputs['Color'],warp.inputs[0])
warped=nodes.new('ShaderNodeVectorMath'); warped.operation='ADD'
links.new(geo.outputs['Position'],warped.inputs[0]); links.new(warp.outputs[0],warped.inputs[1])
anisotropic=nodes.new('ShaderNodeVectorMath'); anisotropic.operation='MULTIPLY'
anisotropic.inputs[1].default_value=(.0036,.0036,.014)
links.new(warped.outputs[0],anisotropic.inputs[0])
ribs=nodes.new('ShaderNodeTexNoise'); ribs.inputs['Scale'].default_value=1.4
ribs.inputs['Detail'].default_value=2.1
links.new(anisotropic.outputs[0],ribs.inputs['Vector'])
rib_variation=math_node('MULTIPLY',math_node('SUBTRACT',ribs.outputs['Fac'],.5),-.92)
fine=nodes.new('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value=.075
fine.inputs['Detail'].default_value=2
links.new(geo.outputs['Position'],fine.inputs['Vector'])
fine_variation=math_node('MULTIPLY',math_node('SUBTRACT',fine.outputs['Fac'],.5),inputs.outputs['Edge breakup'])
biome=nodes.new('ShaderNodeVertexColor'); biome.layer_name='TerrainCoverage'
biome.label='Soft, paintable broad vegetation footprint'
biome_rgb=nodes.new('ShaderNodeSeparateRGB'); links.new(biome.outputs['Color'],biome_rgb.inputs[0])
score=math_node('ADD',math_node('MULTIPLY',slope,.15),math_node('MULTIPLY',biome_rgb.outputs['R'],.85))
score=math_node('ADD',score,macro_variation)
score=math_node('ADD',score,rib_variation)
score=math_node('ADD',score,fine_variation)
score=math_node('ADD',score,math_node('SUBTRACT',inputs.outputs['Grass coverage'],.5))
half_width=math_node('MULTIPLY',inputs.outputs['Edge blend width'],.5)
edge=range_node(score,math_node('SUBTRACT',.5,half_width),math_node('ADD',.5,half_width))
coastal=range_node(position.outputs['Z'],inputs.outputs['Coastal bare height'],inputs.outputs['Coastal grass height'])
result=math_node('MULTIPLY',edge,coastal)
links.new(result,output.inputs[0])
for i,node in enumerate(nodes): node.location=((i%7)*210,-(i//7)*230)
inputs.location=(-240,300); output.location=(1540,-1200)

# Reuse the existing packed rock texture/shader and blend with grass in-place.
material=bpy.data.materials['ART_Basalt_01'].copy()
material.name='ART_Terrain_OrganicGrassRock'
material.diffuse_color=(.055,.105,.03,1)
ns=material.node_tree.nodes; ls=material.node_tree.links
rock_shader=ns['Principled BSDF']; rock_shader.label='Existing basalt shader'
rock_shader.location=(100,300)
grass_shader=ns.new('ShaderNodeBsdfPrincipled'); grass_shader.label='Grass surface'
grass_shader.inputs['Roughness'].default_value=.97
grass_shader.location=(100,-30)
coord=ns.new('ShaderNodeNewGeometry')
grass_noise=ns.new('ShaderNodeTexNoise'); grass_noise.inputs['Scale'].default_value=.0068
grass_noise.inputs['Detail'].default_value=2
ls.new(coord.outputs['Position'],grass_noise.inputs['Vector'])
ramp=ns.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position=.22; ramp.color_ramp.elements[0].color=(.025,.055,.010,1)
ramp.color_ramp.elements[1].position=.78; ramp.color_ramp.elements[1].color=(.056,.104,.025,1)
ls.new(grass_noise.outputs['Fac'],ramp.inputs[0]); ls.new(ramp.outputs[0],grass_shader.inputs['Base Color'])
control=ns.new('ShaderNodeGroup'); control.node_tree=mask
control.name='GRASS_ROCK_CONTROLS'; control.label='Grass / rock transition controls'
control.location=(80,-440)
blend=ns.new('ShaderNodeMixShader'); blend.location=(470,170)
ls.new(control.outputs[0],blend.inputs[0]); ls.new(rock_shader.outputs[0],blend.inputs[1])
ls.new(grass_shader.outputs[0],blend.inputs[2])
material_output=ns['Material Output']; material_output.location=(720,170)
ls.new(blend.outputs[0],material_output.inputs['Surface'])

report=[]
for rock_name,grass_name in PAIRS:
    rock=bpy.data.objects[rock_name]; grass=bpy.data.objects[grass_name]
    rock_material_count=len(rock.data.materials)
    for obj in bpy.context.selected_objects: obj.select_set(False)
    rock.select_set(True); grass.select_set(True)
    bpy.context.view_layer.objects.active=rock
    bpy.ops.object.join()
    rock.name=rock_name
    bm=bmesh.new(); bm.from_mesh(rock.data)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.002)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    # Retain the original broad grass/cliff footprint, but diffuse its boundary
    # in vertex space. The fragment shader then erodes that smooth field.
    bm.verts.ensure_lookup_table(); bm.verts.index_update()
    weights=[]; pinned=[]
    for vertex in bm.verts:
        total=sum(face.calc_area()**.5 for face in vertex.link_faces)
        grassy=sum(face.calc_area()**.5 for face in vertex.link_faces if face.material_index>=rock_material_count)
        value=grassy/total if total else 0
        weights.append(value)
        pinned.append(value<1e-6 or value>1-1e-6)
    for iteration in range(8):
        values=weights[:]
        for vertex in bm.verts:
            if pinned[vertex.index]: continue
            neighbors=[edge.other_vert(vertex).index for edge in vertex.link_edges]
            values[vertex.index]=weights[vertex.index]*.55+.45*sum(weights[i] for i in neighbors)/len(neighbors)
        weights=values
    layer=bm.loops.layers.color.new('TerrainCoverage')
    for face in bm.faces:
        for loop in face.loops:
            value=weights[loop.vert.index]
            loop[layer]=(value,value,value,1)
    assert all(e.is_manifold for e in bm.edges),rock_name
    assert all(e.is_contiguous for e in bm.edges),rock_name
    seen=set()
    bm.verts.index_update()
    for face in bm.faces:
        key=tuple(sorted(v.index for v in face.verts))
        assert key not in seen,(rock_name,'duplicate face')
        seen.add(key)
    assert bm.calc_volume(signed=True)>0
    bm.to_mesh(rock.data); bm.free()
    rock.data.materials.clear(); rock.data.materials.append(material)
    for polygon in rock.data.polygons:
        polygon.material_index=0; polygon.use_smooth=True
    rock.data.use_auto_smooth=True; rock.data.auto_smooth_angle=math.radians(48)
    rock.data.update()
    rock['surface_note']='One welded surface. Continuous per-point slope/erosion mask; no per-face grass grid.'
    rock['organic_grass_transition']=True
    report.append({'object':rock_name,'faces':len(rock.data.polygons),
                   'closed_manifold':True,'duplicate_faces':0,'single_material_surface':True})

assert fingerprints()==unchanged
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==source_hash
assert bpy.data.images['Basalt_Stylized_Albedo_Packed'].packed_file
notes=bpy.data.texts.new('README_ORGANIC_GRASS_TRANSITION')
notes.write('ORGANIC GRASS / ROCK TRANSITION\n\n'
    'Grass and rock are welded into one closed mesh on each of the three landforms.\n'
    'ART_Terrain_OrganicGrassRock uses a continuous per-shading-point mask, not face indices.\n'
    'TerrainCoverage is a soft, paintable broad grass footprint, retained from the original layout.\n'
    'Slope, warped erosion bands and fine breakup determine the natural edge.\n'
    'Edit the GRASS_ROCK_CONTROLS group on the material to adjust coverage and edge width.\n'
    'No underlying duplicate surface or alpha overlay is added. Packed basalt texture retained.\n')
scene.camera=bpy.data.objects['CAM_MainComposition_24mm']
for obj in bpy.context.selected_objects: obj.select_set(False)
terrain=bpy.data.objects['MainIsland_BasaltMass']; terrain.select_set(True)
bpy.context.view_layer.objects.active=terrain

# Author a focused inspection camera while preserving the existing viewpoints.
hit,point,normal,index=terrain.ray_cast(Vector((1600,850,2000)),Vector((0,0,-1)))
assert hit
data=bpy.data.cameras.new('CAM_GrassRock_Transition_Detail'); data.lens=52
data.clip_start=.2; data.clip_end=250000
camera=bpy.data.objects.new(data.name,data)
bpy.data.collections['07_LightingAndCameras'].objects.link(camera)
camera.location=terrain.matrix_world@point+normal*460+Vector((100,-60,90))
target=terrain.matrix_world@point
camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.wm.save_as_mainfile(filepath=str(DEST))
summary={'native_file':DEST.name,'source_file':SOURCE.name,'source_sha256':source_hash,
         'source_unchanged':True,'unrelated_meshes_and_uvs_unchanged':True,
         'transition_type':'Continuous slope/erosion mask on a welded single surface',
         'surfaces':report}
(OUT/'organic_transition_check.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
scene.cycles.samples=48
scene.render.resolution_x=1200; scene.render.resolution_y=675; scene.render.resolution_percentage=100
scene.render.filepath=str(OUT/'Preview_v5_OrganicTransition_Main.png')
bpy.ops.render.render(write_still=True)
scene.camera=camera
scene.render.resolution_y=900
scene.render.filepath=str(OUT/'Preview_v5_OrganicTransition_Detail.png')
bpy.ops.render.render(write_still=True)
print('ORGANIC_TRANSITION_OK',json.dumps(summary),flush=True)
