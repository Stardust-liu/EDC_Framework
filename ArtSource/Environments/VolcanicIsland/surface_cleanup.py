"""Remove underlying rock faces and align separate grass patches to their rim."""
import bpy
import bmesh
from mathutils import Vector
from mathutils.kdtree import KDTree

PAIRS=(('MainIsland_BasaltMass','MainIsland_GrassCap',(0,-.08,.12)),
       ('SeaArch_Basalt','SeaArch_GrassCap',(0,0,.14)),
       ('SeaArch_CompanionNeedle','CompanionNeedle_Grass',(0,0,1)))


def check_combined_surface(rock,grass):
    bm=bmesh.new()
    inverse=rock.matrix_world.inverted()
    for obj in (rock,grass):
        transform=inverse@obj.matrix_world
        vertices=[bm.verts.new(transform@v.co) for v in obj.data.vertices]
        for polygon in obj.data.polygons:
            bm.faces.new([vertices[i] for i in polygon.vertices])
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.002)
    bad=sum(not e.is_manifold for e in bm.edges)
    seen=set(); duplicates=0
    bm.verts.index_update()
    for face in bm.faces:
        key=tuple(sorted(v.index for v in face.verts))
        if key in seen: duplicates+=1
        seen.add(key)
    volume=bm.calc_volume(signed=True)
    bm.free()
    assert bad==0,(rock.name,'combined boundary is not closed',bad)
    assert duplicates==0,(rock.name,'duplicate faces',duplicates)
    assert volume>0,(rock.name,'inverted surface')
    return {'combined_non_manifold_edges':bad,'duplicate_faces':duplicates,
            'closed_combined_surface':True,'volume_m3':volume}


def fix_grass_surfaces():
    bpy.context.view_layer.update()
    report=[]
    for rock_name,grass_name,offset in PAIRS:
        if rock_name not in bpy.data.objects or grass_name not in bpy.data.objects:
            continue
        rock=bpy.data.objects[rock_name]; grass=bpy.data.objects[grass_name]
        if grass.get('single_layer_surface',False):
            report.append({'rock':rock_name,'grass':grass_name,'already_fixed':True,
                           **check_combined_surface(rock,grass)})
            continue
        tree=KDTree(len(rock.data.vertices))
        positions=[]
        for vertex in rock.data.vertices:
            position=rock.matrix_world@vertex.co
            positions.append(position)
            tree.insert(position,vertex.index)
        tree.balance()
        lookup={tuple(sorted(p.vertices)):p.index for p in rock.data.polygons}
        offset=Vector(offset)
        match={}
        distances=[]
        for vertex in grass.data.vertices:
            target=grass.matrix_world@vertex.co-offset
            position,index,distance=tree.find(target)
            assert distance<.004,(grass_name,vertex.index,'unmatched vertex',distance)
            match[vertex.index]=index
            distances.append(distance)
        delete=set()
        for polygon in grass.data.polygons:
            key=tuple(sorted(match[i] for i in polygon.vertices))
            assert key in lookup,(grass_name,polygon.index,'unmatched underlying rock face')
            delete.add(lookup[key])
        assert len(delete)==len(grass.data.polygons)
        original_count=len(rock.data.polygons)
        # Snap onto the exact original surface before removing it; both sides
        # now use precisely the same boundary, rather than an offset patch.
        inverse=grass.matrix_world.inverted()
        for vertex in grass.data.vertices:
            vertex.co=inverse@positions[match[vertex.index]]
        grass.data.update()
        bm=bmesh.new(); bm.from_mesh(rock.data); bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm,geom=[bm.faces[i] for i in sorted(delete)],context='FACES')
        bm.to_mesh(rock.data); bm.free(); rock.data.update()
        assert len(rock.data.polygons)==original_count-len(delete)
        grass['single_layer_surface']=True
        grass['surface_note']='Underlying rock removed. Boundary aligned exactly to the rock rim.'
        rock['grass_covered_faces_removed']=len(delete)
        report.append({'rock':rock_name,'grass':grass_name,'rock_faces_removed':len(delete),
                       'grass_faces_retained':len(grass.data.polygons),
                       'max_matching_error_m':max(distances),
                       **check_combined_surface(rock,grass)})
    return report
