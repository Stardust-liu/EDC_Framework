"""Small fitted hatch shared by the camera builder and its surgical repair."""
import bpy
import bmesh
from mathutils import Vector

MM=.001
OUTLINE=[(35,-10),(55,-10),(58,-6),(59,8),(56,22),
         (52,31),(43,31),(37,25),(33,12),(33,-4)]


def inset(poly,distance):
    result=[]
    for i,p in enumerate(poly):
        p=Vector(p)
        before=(p-Vector(poly[i-1])).normalized()
        after=(Vector(poly[(i+1)%len(poly)])-p).normalized()
        n0=Vector((-before.y,before.x))
        n1=Vector((-after.y,after.x))
        bisector=n0+n1
        result.append(tuple(p+bisector*(distance/bisector.dot(n0))))
    return result


def create_battery_door(parent,collection,plastic,dark):
    def surface(name,rows,cap=False,pivot=(0,0,0)):
        n=len(OUTLINE)
        verts=[]
        for offset,z in rows:
            verts.extend(((x-pivot[0])*MM,(y-pivot[1])*MM,(z-pivot[2])*MM)
                         for x,y in inset(OUTLINE,offset))
        faces=[]
        for j in range(len(rows)-1):
            faces.extend((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for i in range(n))
        if cap:
            faces.extend((tuple(reversed(range(n))),tuple(range((len(rows)-1)*n,len(rows)*n))))
        else:
            faces.extend(((len(rows)-1)*n+i,(len(rows)-1)*n+(i+1)%n,(i+1)%n,i) for i in range(n))
        data=bpy.data.meshes.new(name+'_Mesh')
        data.from_pydata(verts,[],faces)
        data.update()
        bm=bmesh.new()
        bm.from_mesh(data)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        bm.to_mesh(data)
        bm.free()
        obj=bpy.data.objects.new(name,data)
        collection.objects.link(obj)
        obj.parent=parent
        obj.location=Vector(pivot)*MM
        data.materials.append(plastic if cap else dark)
        data.use_auto_smooth=True
        for other in bpy.context.selected_objects:
            other.select_set(False)
        obj.select_set(True)
        bpy.context.view_layer.objects.active=obj
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(island_margin=.02)
        bpy.ops.object.mode_set(mode='OBJECT')
        return obj

    # The shallow dark frame fills the gap to the grip. Its underside differs
    # from the existing base trim by only 0.10 mm, avoiding coplanar flicker.
    rim=surface('Camera_BatteryDoorRim',[(.15,.15),(0,.30),(0,1.35),(.45,1.35),(.45,.15)])
    door=surface('Camera_BatteryDoor',[(.80,.17),(.65,.32),(.65,1.15),(.80,1.30)],
                 cap=True,pivot=(45,-9.35,1.15))
    door['note']='Independent fitted hatch; pivot at rear edge. Closed model, no opening animation.'
    door['future_hinge_axis']='local -X opens outward beneath camera'
    return rim,door
