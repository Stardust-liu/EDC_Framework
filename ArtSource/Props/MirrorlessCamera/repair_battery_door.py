"""Replace only the two misplaced hatch islands; retain saved camera/kit edits."""
import bpy
import bmesh
import hashlib
import json
import sys
from pathlib import Path
from mathutils import Vector

OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(OUT))
from battery_door_geometry import create_battery_door


def islands(bm):
    remaining=set(bm.verts)
    while remaining:
        island={remaining.pop()}
        queue=list(island)
        while queue:
            vertex=queue.pop()
            for edge in vertex.link_edges:
                other=edge.other_vert(vertex)
                if other in remaining:
                    remaining.remove(other)
                    island.add(other)
                    queue.append(other)
        yield island


def hull(points):
    points=sorted(set(points))
    def cross(a,b,c):
        return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    lower=[]
    for p in points:
        while len(lower)>1 and cross(lower[-2],lower[-1],p)<=0:
            lower.pop()
        lower.append(p)
    upper=[]
    for p in reversed(points):
        while len(upper)>1 and cross(upper[-2],upper[-1],p)<=0:
            upper.pop()
        upper.append(p)
    return lower[:-1]+upper[:-1]


reports=[]
for source_name,dest_name in (
        ('MirrorlessCamera_LowPoly.blend','MirrorlessCamera_LowPoly_v2.blend'),
        ('Camera_WithLensAndHood.blend','Camera_WithLensAndHood_v2.blend')):
    source=OUT/source_name
    before_hash=hashlib.sha256(source.read_bytes()).hexdigest()
    bpy.ops.wm.open_mainfile(filepath=str(source))
    bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene
    root=bpy.data.objects['Camera_ROOT']
    fixed=bpy.data.objects['Camera_FixedDetails']
    body=bpy.data.objects['Camera_Body']
    footprint=[]
    transform=root.matrix_world.inverted()@body.matrix_world
    bm=bmesh.new()
    bm.from_mesh(body.data)
    for island in islands(bm):
        coords=[transform@v.co*1000 for v in island]
        if min(p.x for p in coords)>25 and max(p.y for p in coords)>41 and max(p.z for p in coords)>60:
            bottom=min(p.z for p in coords)
            footprint=hull([(p.x,p.y) for p in coords if p.z<bottom+.02])
    bm.free()
    assert len(footprint)>=8,footprint

    transform=root.matrix_world.inverted()@fixed.matrix_world
    bm=bmesh.new()
    bm.from_mesh(fixed.data)
    remove=[]
    count=0
    for island in islands(bm):
        coords=[transform@v.co*1000 for v in island]
        if (max(p.z for p in coords)<1 and min(p.x for p in coords)>18
                and max(p.x for p in coords)<62 and min(p.y for p in coords)>-13
                and max(p.y for p in coords)<23):
            remove.extend(island)
            count+=1
    assert count==2,('Expected only the old door and inset',count)
    bmesh.ops.delete(bm,geom=remove,context='VERTS')
    bm.to_mesh(fixed.data)
    bm.free()
    fixed.data.update()
    rim,door=create_battery_door(root,bpy.data.collections['MODEL_CameraBody'],
                                 bpy.data.materials['M_Camera_Charcoal'],
                                 bpy.data.materials['M_Camera_DeepRecess'])
    bpy.context.view_layer.update()
    minimum_margin=1e9
    for obj in (rim,door):
        transform=root.matrix_world.inverted()@obj.matrix_world
        for vertex in obj.data.vertices:
            point=transform@vertex.co*1000
            for i,a in enumerate(footprint):
                b=footprint[(i+1)%len(footprint)]
                edge=Vector((b[0]-a[0],b[1]-a[1]))
                distance=(edge.x*(point.y-a[1])-edge.y*(point.x-a[0]))/edge.length
                minimum_margin=min(minimum_margin,distance)
        check=bmesh.new()
        check.from_mesh(obj.data)
        assert all(e.is_manifold for e in check.edges)
        assert all(f.calc_area()>1e-14 for f in check.faces)
        assert check.calc_volume(signed=True)>0
        check.free()
        assert obj.data.uv_layers
        assert all(abs(s-1)<1e-6 for s in obj.scale)
    assert minimum_margin>2.0,minimum_margin
    notes=bpy.data.texts.new('README_BATTERY_DOOR_FIX')
    notes.write('FITTED BATTERY HATCH\n\nOld rectangular hatch islands replaced only.\n'
                'Camera_BatteryDoorRim is a shallow dark seat; Camera_BatteryDoor is separate.\n'
                'All hatch vertices are inside the actual lowest grip outline with >2 mm clearance.\n'
                'Rear-edge pivot is provided, but no opening animation or internal battery cavity.\n')
    for obj in bpy.context.selected_objects:
        obj.select_set(False)
    door.select_set(True)
    bpy.context.view_layer.objects.active=door
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/dest_name))
    assert hashlib.sha256(source.read_bytes()).hexdigest()==before_hash
    reports.append({'source':source_name,'output':dest_name,'source_sha256':before_hash,
                    'old_islands_removed':count,'minimum_grip_margin_mm':minimum_margin,
                    'uv_closed_surface_unit_scale':True,'original_unchanged':True})

# Bottom render of the independent file, without a floor in front of the camera.
bpy.ops.wm.open_mainfile(filepath=str(OUT/'MirrorlessCamera_LowPoly_v2.blend'))
scene=bpy.context.scene
camera=scene.camera
camera.location=(.07,.05,-.17)
target=Vector((.020,.004,.002))
camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.ortho_scale=.185
bpy.data.objects['STUDIO_Ground'].hide_render=True
for obj in bpy.data.collections['STUDIO_PreviewOnly'].objects:
    if obj.type=='LIGHT':
        obj.location.z=-abs(obj.location.z)
        obj.rotation_euler=(Vector((.025,0,0))-obj.location).to_track_quat('-Z','Y').to_euler()
scene.render.resolution_x=1100
scene.render.resolution_y=900
scene.render.image_settings.file_format='PNG'
scene.render.filepath=str(OUT/'Preview_v2_BatteryDoor_Bottom.png')
bpy.ops.render.render(write_still=True)
camera.location=(.16,.20,.035)
camera.rotation_euler=(Vector((0,0,.035))-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.ortho_scale=.20
scene.render.filepath=str(OUT/'Preview_v2_BatteryDoor_Side.png')
bpy.ops.render.render(write_still=True)
(OUT/'battery_door_check.json').write_text(json.dumps(reports,indent=2),encoding='utf-8')
print('BATTERY_DOOR_OK',json.dumps(reports))
