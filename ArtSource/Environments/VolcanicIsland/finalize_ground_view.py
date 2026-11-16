"""Add a small natural coastal shelf for a usable eye-height inspection view."""
import bpy
import bmesh
import math
from pathlib import Path
from mathutils import Vector

out=Path(__file__).resolve().parent
native=out/'VolcanicIsland_Artpass_v3.blend'
bpy.ops.wm.open_mainfile(filepath=str(native))
scene=bpy.context.scene
mount=bpy.data.objects['MainIsland_BasaltMass']
hit,point,normal,index=bpy.data.objects['MainIsland_GrassCap'].ray_cast(Vector((2000,900,2000)),Vector((0,0,-1)))
if not hit:
    hit,point,normal,index=mount.ray_cast(Vector((2000,900,2000)),Vector((0,0,-1)))
assert hit
z=point.z+2
verts=[]; n=12
for height,scale in ((z-23,1.04),(z,1)):
    for i in range(n):
        a=2*math.pi*i/n
        verts.append((2000+25*math.cos(a)*scale,900+32*math.sin(a)*scale,height))
faces=[tuple(reversed(range(n)))]
faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
faces.append(tuple(range(n,2*n)))
data=bpy.data.meshes.new('NaturalCoastalShelf_Mesh'); data.from_pydata(verts,[],faces); data.update()
bm=bmesh.new(); bm.from_mesh(data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
assert all(e.is_manifold for e in bm.edges)
bm.to_mesh(data); bm.free()
obj=bpy.data.objects.new('MainIsland_NaturalCoastalShelf',data)
bpy.data.collections['01_MainIsland'].objects.link(obj)
obj.parent=bpy.data.objects['MainIsland_ROOT']
data.materials.append(bpy.data.materials['ART_Basalt_01'])
data.materials.append(bpy.data.materials['ART_Grass_01'])
data.polygons[-1].material_index=1
uv=data.uv_layers.new(name='UV_Tiling')
for polygon in data.polygons:
    for loop in polygon.loop_indices:
        p=data.vertices[data.loops[loop].vertex_index].co
        uv.data[loop].uv=(p.x/256,p.y/256)
pov=bpy.data.objects['CAM_GrassRidge_POV_28mm']
pov.location=(2000,885,z+1.7)
pov.rotation_euler=(Vector((1000,-1500,100))-pov.location).to_track_quat('-Z','Y').to_euler()
bpy.data.objects['Explore_GrassRidge_EyeHeight'].location=pov.location
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            area.spaces.active.shading.type='MATERIAL'
            area.spaces.active.shading.use_scene_world=True
            area.spaces.active.shading.use_scene_lights=True
scene.camera=bpy.data.objects['CAM_MainComposition_24mm']
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(native))
scene.camera=pov
scene.cycles.samples=48
scene.render.resolution_x=1200; scene.render.resolution_y=675
scene.render.filepath=str(out/'Preview_Artpass_GroundPOV.png')
bpy.ops.render.render(write_still=True)
print('COASTAL_VIEW_OK',list(pov.location),flush=True)
