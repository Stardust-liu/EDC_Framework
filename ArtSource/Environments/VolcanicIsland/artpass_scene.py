"""Art-directed rock strata and grass planes, matching the supplied concept."""
import bpy
import bmesh
import json
import math
import random
import sys
from pathlib import Path
from mathutils import Vector

OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(OUT))
from surface_cleanup import fix_grass_surfaces
bpy.ops.wm.open_mainfile(filepath=str(OUT/'VolcanicIsland_Detailed_v2.blend'))
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
random.seed(934)


def clear_collection(name):
    c=bpy.data.collections[name]
    for obj in list(c.objects): bpy.data.objects.remove(obj,do_unlink=True)
    return c


main=clear_collection('01_MainIsland')
arch_collection=clear_collection('02_ForegroundArch')
shore=clear_collection('03_ShoreRocks')
far=clear_collection('04_DistantIslands')
for obj in list(bpy.data.collections['05_OceanAndFoam'].objects):
    if 'Foam' in obj.name: bpy.data.objects.remove(obj,do_unlink=True)
if 'Clouds_OvercastCeiling' in bpy.data.objects:
    bpy.data.objects.remove(bpy.data.objects['Clouds_OvercastCeiling'],do_unlink=True)


def mat(name,color):
    m=bpy.data.materials.new(name); m.use_nodes=True
    m.diffuse_color=(*color,1)
    bsdf=m.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value=m.diffuse_color
    bsdf.inputs['Roughness'].default_value=.93
    return m


rocks=[mat('ART_Basalt_%02d'%i,c) for i,c in enumerate((
    (.055,.077,.102),(.065,.087,.109),(.078,.099,.119),(.046,.065,.088),
    (.087,.103,.115),(.067,.087,.107),(.075,.089,.097),(.082,.095,.099)))]
greens=[mat('ART_Grass_%02d'%i,c) for i,c in enumerate((
    (.065,.111,.023),(.083,.132,.033),(.052,.097,.022),(.094,.137,.038),(.072,.121,.031)))]
for material in rocks:
    rgb=material.diffuse_color[:3]
    material.diffuse_color=(rgb[0]*.70,rgb[1]*.76,rgb[2]*.80,1)
    material.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=material.diffuse_color
for material in greens:
    material.diffuse_color=tuple(v*.47 for v in material.diffuse_color[:3])+(1,)
    material.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=material.diffuse_color
far_mats=[mat('ART_DistantRock',(.16,.21,.25)),mat('ART_DistantGrass',(.15,.21,.19))]
for material in far_mats:
    material.diffuse_color=(.040,.070,.105,1)
    material.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=material.diffuse_color
texture_path=OUT/'Textures'/'Basalt_Stylized_Albedo_v1.png'
basalt_image=bpy.data.images.load(str(texture_path))
basalt_image.name='Basalt_Stylized_Albedo_Packed'; basalt_image.pack()
for material in rocks:
    ns=material.node_tree.nodes; ls=material.node_tree.links
    coord=ns.new('ShaderNodeNewGeometry')
    noise=ns.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=.08
    noise.inputs['Detail'].default_value=1.5
    ls.new(coord.outputs['Position'],noise.inputs['Vector'])
    bump=ns.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.1
    bump.inputs['Distance'].default_value=.38
    ls.new(noise.outputs['Fac'],bump.inputs['Height'])
    ls.new(bump.outputs[0],ns['Principled BSDF'].inputs['Normal'])
    mapping=ns.new('ShaderNodeVectorMath'); mapping.operation='MULTIPLY'
    mapping.inputs[1].default_value=(.0037,.0037,.0037)
    ls.new(coord.outputs['Position'],mapping.inputs[0])
    image=ns.new('ShaderNodeTexImage'); image.image=basalt_image
    image.projection='BOX'; image.projection_blend=.22
    ls.new(mapping.outputs['Vector'],image.inputs['Vector'])
    tint=ns.new('ShaderNodeMixRGB'); tint.blend_type='MULTIPLY'; tint.inputs[0].default_value=1
    tint.inputs[2].default_value=(.78,.86,.94,1)
    ls.new(image.outputs[0],tint.inputs[1]); ls.new(tint.outputs[0],ns['Principled BSDF'].inputs['Base Color'])
for material in greens:
    ns=material.node_tree.nodes; ls=material.node_tree.links
    coord=ns.new('ShaderNodeNewGeometry')
    noise=ns.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=.0068
    noise.inputs['Detail'].default_value=2
    ls.new(coord.outputs['Position'],noise.inputs['Vector'])
    ramp=ns.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=.22; ramp.color_ramp.elements[0].color=(.025,.055,.010,1)
    ramp.color_ramp.elements[1].position=.78; ramp.color_ramp.elements[1].color=(.056,.104,.025,1)
    ls.new(noise.outputs['Fac'],ramp.inputs[0]); ls.new(ramp.outputs[0],ns['Principled BSDF'].inputs['Base Color'])


def empty(name,collection,position=(0,0,0)):
    obj=bpy.data.objects.new(name,None); collection.objects.link(obj)
    obj.location=position; obj.empty_display_size=25
    return obj


def mesh(name,vertices,faces,materials,collection,parent=None,indices=None,smooth=False):
    data=bpy.data.meshes.new(name+'_Mesh'); data.from_pydata(vertices,[],faces); data.update()
    bm=bmesh.new(); bm.from_mesh(data)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(data); bm.free()
    obj=bpy.data.objects.new(name,data); collection.objects.link(obj); obj.parent=parent
    for material in materials: data.materials.append(material)
    for p in data.polygons:
        p.use_smooth=smooth
        if indices: p.material_index=indices[p.index]%len(materials)
    uv=data.uv_layers.new(name='UV_Tiling')
    for p in data.polygons:
        drop=max(range(3),key=lambda i:abs(p.normal[i])); axes=[i for i in range(3) if i!=drop]
        for loop in p.loop_indices:
            co=data.vertices[data.loops[loop].vertex_index].co
            uv.data[loop].uv=(co[axes[0]]/256,co[axes[1]]/256)
    return obj


# Five asymmetrical mountain flanks, lofted in horizontal geological strata.
# The visible west cliff and south-east grassy slope meet along a strong crest.
peak=Vector((700,900,1300))
feet=[Vector(v) for v in ((300,700,0),(1130,390,0),(2380,1050,0),(1650,2350,0),(120,1380,0))]
root=empty('MainIsland_ROOT',main)
root['summit_height_m']=1300.0
sectors=22; count=5*sectors
heights=[-30,0,24]+[48+i*24 for i in range(52)]
height_count=len(heights)
vertices=[]
for row,z in enumerate(heights):
    t=max(0,z/1300)
    ring=[]
    for edge in range(5):
        def boundary(index):
            power=(.30,.86,1.30,1.1,.55)[index]
            p=feet[index].lerp(peak,t**power)
            if index in (0,1,2,4):
                p.x+=(18*math.sin(z*.018+index)+11*math.sin(z*.043))*(1-t)
                p.y+=(13*math.cos(z*.013+index)+9*math.sin(z*.032))*(1-t)
            p.z=z
            return p
        a=boundary(edge); b=boundary((edge+1)%5)
        outward=Vector((b.y-a.y,-(b.x-a.x),0)).normalized()
        for i in range(sectors):
            u=i/sectors
            u+=(.009*math.sin(row*.47+i*.13)+.005*math.sin(row*.9+i*.8))*math.sin(math.pi*u)
            p=a.lerp(b,u)
            column=8*math.sin((edge*sectors+i)*1.71)+5*math.cos((edge*sectors+i)*.61)
            ledge=6*math.sin(z*.13)+3*math.cos(z*.31+i*.12)
            coast_break=(36*math.sin((edge*sectors+i)*.9)+20*math.sin((edge*sectors+i)*.24))*(1-t)**3
            relief=(column+ledge+coast_break)*(1-t)*math.sin(math.pi*u)**.4
            p+=outward*relief
            if z>0:
                p.z+=(7*math.sin(i*.27+row*.12)+3*math.sin(i*.9))*(1-t)*math.sin(math.pi*u)
            ring.append(tuple(p))
    vertices.extend(ring)
faces=[tuple(reversed(range(count)))]; indices=[0]
grass_v=[]; grass_f=[]; grass_i=[]
for row in range(height_count-1):
    z=(heights[row]+heights[row+1])/2
    for j in range(count):
        a=row*count+j; b=row*count+(j+1)%count; c=b+count; d=a+count
        faces.extend(((a,b,c),(a,c,d)))
        edge=j//sectors; u=(j%sectors)/sectors
        warm=(int((z+12*math.sin(j*.12))/145)%4==1 and int(z/24)%6==2)
        color=6+(j%2) if warm else max(0,min(5,int(2.7+1.1*(math.sin(j*.19)+math.sin(j*.083+z*.008)+.6*math.sin(z*.004)))))
        indices.extend((color,color))
        # Broad grassy flanks with exposed ledges and occasional rocky gullies.
        if edge in (1,2,3) and z>55:
            irregular_z=z+24*math.sin(j*.15)+18*math.sin(j*.43)
            local=(j%sectors)/sectors
            rocky_ledge=(abs(irregular_z-280)<14 and (local<.3 or local>.58)) or (
                abs(irregular_z-620)<15 and local<.70) or (abs(irregular_z-910)<12 and local>.3)
            rocky_ledge=rocky_ledge or (math.sin(j*.18+z*.004)+.7*math.cos(j*.31-z*.003)>1.49)
            if not rocky_ledge:
                ps=[Vector(vertices[k]) for k in (a,b,c,d)]
                offset=Vector((0,-.08,.12))
                n=len(grass_v); grass_v.extend(tuple(p+offset) for p in ps)
                grass_f.extend(((n,n+1,n+2),(n,n+2,n+3)))
                grass_i.extend(((j//7+row//6)%5,)*2)
vertices.append(tuple(peak)); top=len(vertices)-1
for j in range(count):
    faces.append(((height_count-1)*count+j,(height_count-1)*count+(j+1)%count,top)); indices.append(j%6)
mount=mesh('MainIsland_BasaltMass',vertices,faces,rocks,main,root,indices)
grass=mesh('MainIsland_GrassCap',grass_v,grass_f,greens,main,root,grass_i,True)
bm=bmesh.new(); bm.from_mesh(grass.data)
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.001)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(grass.data); bm.free()
shoreline=[Vector(vertices[j]) for j in range(count)]


def rock_chunk(name,position,radius,height,collection,seed):
    rng=random.Random(seed); n=7; vertices=[]
    radial=[rng.uniform(.8,1.18) for _ in range(n)]
    for z,f in ((-6,1.06),(0,1),(.45*height,1.04),(height,.68)):
        for i in range(n):
            a=2*math.pi*i/n
            vertices.append((radius*math.cos(a)*radial[i]*f,
                             radius*.8*math.sin(a)*radial[i]*f,z*(.94+.06*math.sin(a+seed)) if z>0 else z))
    ff=[tuple(reversed(range(n)))]
    for row in range(3):
        for i in range(n):
            a=row*n+i; b=row*n+(i+1)%n
            ff.append((a,b,b+n,a+n))
    ff.append(tuple(range(3*n,4*n)))
    obj=mesh(name,vertices,ff,rocks,collection,indices=[(seed+i//4)%6 for i in range(len(ff))])
    obj.location=position
    return obj


# Large coastal shelves, buttresses and offshore rocks at the foot of the cliff.
for i in range(12):
    j=random.randrange(2*sectors)
    p=shoreline[j].copy()
    centre=Vector((1050,1150,0)); normal=p-centre; normal.z=0; normal.normalize()
    p+=normal*random.uniform(-10,18); p.z=0
    rock_chunk('Coastal_Buttress_%02d'%i,tuple(p),random.uniform(16,45),random.uniform(15,65),shore,i+30)
for i in range(45):
    j=random.randrange(count); p=shoreline[j].copy()
    normal=(p-Vector((1050,1150,0))).normalized()
    p+=normal*random.uniform(30,120); p.z=-random.uniform(1,7)
    rock_chunk('Shore_Boulder_%02d'%i,tuple(p),random.uniform(5,17),random.uniform(8,26),shore,i+90)

# Grass-capped arch with angular broken rock strata and a genuinely open tunnel.
arch_root=empty('SeaArch_ROOT',arch_collection,(-470,-950,0))
n=48; levels=14
av=[]
for row in range(levels):
    t=row/(levels-1)
    for i in range(n):
        a=2*math.pi*i/n
        r=1+.065*math.sin(a*5)+.035*math.sin(a*11+row*.15)
        scale=1.04-.11*t+.035*math.sin(row*1.7)
        x=185*math.cos(a)*r*scale; y=110*math.sin(a)*r*scale
        h=260-.36*x+.56*y+14*math.sin(a*3)+8*math.cos(a*5)
        z=-25+(h+25)*t
        av.append((x,y,z))
af=[tuple(reversed(range(n)))]; ai=[0]
for row in range(levels-1):
    for i in range(n):
        a=row*n+i; b=row*n+(i+1)%n
        af.extend(((a,b,b+n),(a,b+n,a+n)))
        color=6 if row==5 else max(0,min(5,int(2.7+1.1*(math.sin(i*.27)+math.sin(i*.13+row*.42)))))
        ai.extend((color,color))
arch_top=av[(levels-1)*n:]
centre=sum((Vector(p) for p in arch_top),Vector())/n
centre.z+=25
av.append(tuple(centre)); ci=len(av)-1
for i in range(n):
    af.append((ci,(levels-1)*n+i,(levels-1)*n+(i+1)%n)); ai.append(i%6)
arch=mesh('SeaArch_Basalt',av,af,rocks,arch_collection,arch_root,ai)
profile=[(-48,-35),(53,-35),(55,24),(43,61),(17,94),(-5,110),(-30,91),(-49,53)]
cv=[(28+x,y,z) for y in (-210,210) for x,z in profile]
cf=[tuple(reversed(range(8))),tuple(range(8,16))]+[(i,(i+1)%8,(i+1)%8+8,i+8) for i in range(8)]
cutter=mesh('TEMP_ArchOpening',cv,cf,[rocks[0]],arch_collection,arch_root)
for obj in bpy.context.selected_objects: obj.select_set(False)
arch.select_set(True); bpy.context.view_layer.objects.active=arch
mod=arch.modifiers.new('Eroded natural opening','BOOLEAN'); mod.solver='EXACT'
mod.operation='DIFFERENCE'; mod.object=cutter
bpy.ops.object.modifier_apply(modifier=mod.name)
bpy.data.objects.remove(cutter,do_unlink=True)
gv=[tuple(centre+Vector((0,0,.14)))]+[tuple(Vector(p)+Vector((0,0,.14))) for p in arch_top]
mesh('SeaArch_GrassCap',gv,[(0,i+1,(i+1)%n+1) for i in range(n)],greens,arch_collection,arch_root,
     [(i//8)%5 for i in range(n)],True)
needle=rock_chunk('SeaArch_CompanionNeedle',tuple(arch_root.location+Vector((230,32,0))),28,190,arch_collection,123)
capv=[tuple(needle.location+v.co+Vector((0,0,1))) for v in needle.data.vertices[-7:]]
mesh('CompanionNeedle_Grass',capv,[tuple(range(7))],greens,arch_collection)

# Foam follows actual coastlines in several broken, narrow strips.
foam=bpy.data.materials['M_SparseFoam']
def foam_strip(name,points,width,offset=0,arch_hole=False):
    centre=sum((Vector(p) for p in points),Vector())/len(points)
    vv=[]; ff=[]
    for p in points:
        p=Vector(p); direction=p-centre; direction.z=0; direction.normalize()
        for d in (offset,offset+width):
            q=p+direction*d; q.z=.75*math.sin(q.x*.04+q.y*.026)+.12
            vv.append(tuple(q))
    for i in range(len(points)):
        if i%9 in (0,1): continue
        if arch_hole and abs(points[i][0]-(arch_root.location.x+28))<57: continue
        j=(i+1)%len(points); ff.append((2*i,2*i+1,2*j+1,2*j))
    return mesh(name,vv,ff,[foam],bpy.data.collections['05_OceanAndFoam'])
foam_strip('MainIsland_ContactFoam',shoreline,9,2)
foam_strip('MainIsland_Breakers',shoreline,6,32)
archshore=[Vector(p)+arch_root.location for p in av[:n]]
foam_strip('SeaArch_ContactFoam',archshore,7,2,True)

# Multi-peaked distant heightfields, kept lower in contrast than the foreground.
for index,(position,rx,ry,h) in enumerate((((-2200,7000,0),2300,1200,700),
                                        ((700,9600,0),2700,1500,950),((4200,7000,0),1900,1300,1000))):
    far_root=empty('DistantIsland_%02d_ROOT'%index,far,position)
    N=64; vv=[]; ff=[]
    for j in range(N+1):
        y=-ry+2*ry*j/N
        for i in range(N+1):
            x=-rx+2*rx*i/N; r=(x/rx)**2+(y/ry)**2
            z=-25
            if r<1:
                ridge=.50+.22*math.sin(x/rx*7+index)+.17*math.cos(y/ry*5-x/rx*3)
                z=h*(1-r)**.7*ridge
            vv.append((x,y,z))
    for j in range(N):
        for i in range(N):
            a=j*(N+1)+i; ff.extend(((a,a+1,a+N+2),(a,a+N+2,a+N+1)))
    mesh('DistantIsland_%02d_Land'%index,vv,ff,far_mats,far,far_root,[0 if i%17 else 1 for i in range(len(ff))],True)

water=bpy.data.materials['M_ColdBlueSea']; bsdf=water.node_tree.nodes['Principled BSDF']
bsdf.inputs['Base Color'].default_value=(.012,.032,.052,1)
bsdf.inputs['Roughness'].default_value=.48; bsdf.inputs['Metallic'].default_value=.0
bsdf.inputs['Specular'].default_value=.18

# A procedural sky dome avoids the stretched clouds of a grazing ceiling plane.
cloudmat=bpy.data.materials.new('ART_CloudDome'); cloudmat.use_nodes=True
ns=cloudmat.node_tree.nodes; ns.clear(); ls=cloudmat.node_tree.links
output=ns.new('ShaderNodeOutputMaterial'); emission=ns.new('ShaderNodeEmission')
emission.inputs['Strength'].default_value=1.1
coord=ns.new('ShaderNodeTexCoord'); noise=ns.new('ShaderNodeTexNoise')
noise.inputs['Scale'].default_value=9; noise.inputs['Detail'].default_value=3.4
noise.inputs['Roughness'].default_value=.63
ls.new(coord.outputs['Generated'],noise.inputs['Vector'])
ramp=ns.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position=.24; ramp.color_ramp.elements[0].color=(.20,.26,.34,1)
ramp.color_ramp.elements[1].position=.76; ramp.color_ramp.elements[1].color=(.76,.79,.82,1)
ls.new(noise.outputs['Fac'],ramp.inputs[0]); ls.new(ramp.outputs[0],emission.inputs['Color'])
ls.new(emission.outputs[0],output.inputs['Surface'])
bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=100000,location=(0,0,0))
dome=bpy.context.object; dome.name='Clouds_ProceduralSkyDome'
for c in list(dome.users_collection): c.objects.unlink(dome)
bpy.data.collections['06_CloudsAndSeaMist'].objects.link(dome)
dome.data.materials.append(cloudmat)
for p in dome.data.polygons: p.use_smooth=True
dome.cycles_visibility.shadow=False; dome.cycles_visibility.diffuse=False
dome.hide_select=True; dome.display_type='WIRE'
fog=bpy.data.materials['M_Mist_DistantCloudBelt']
for node in fog.node_tree.nodes:
    if node.type=='VALTORGB':
        for element in node.color_ramp.elements:
            if element.color[0]>0: element.color=(.00006,.00006,.00006,1)

def point_at(obj,target): obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
hero=bpy.data.objects['CAM_MainComposition_24mm']
hero.location=(-100,-2100,430); point_at(hero,(0,1000,150)); hero.data.lens=24
scene.camera=hero
overview=bpy.data.objects['CAM_Overview']; overview.location=(-2300,-3600,2600)
point_at(overview,(800,500,180))
pov=bpy.data.objects['CAM_GrassRidge_POV_28mm']
pov.location=(1650,730,300); point_at(pov,(700,900,1180))
bpy.data.objects['Explore_GrassRidge_EyeHeight'].location=pov.location
scene['scene_type']='Art-directed island environment: planar basalt strata, grass shelves and mist'
scene['scale']='Metres; principal summit design height 1300 m'
scene.cycles.samples=72
scene.render.resolution_x=1600; scene.render.resolution_y=900
scene.render.resolution_percentage=100
fix_grass_surfaces()
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'VolcanicIsland_Artpass_v3.blend'))
report={'native_file':'VolcanicIsland_Artpass_v3.blend','mesh_count':0,'triangles':0,'packed_basalt_texture':True}
for obj in bpy.data.objects:
    if obj.type=='MESH':
        obj.data.calc_loop_triangles(); report['mesh_count']+=1; report['triangles']+=len(obj.data.loop_triangles)
(OUT/'artpass_check.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
scene.render.resolution_percentage=60; scene.cycles.samples=24
scene.render.filepath=str(OUT/'Preview_Draft_Artpass.png')
bpy.ops.render.render(write_still=True)
print('ARTPASS_DRAFT_OK',json.dumps(report),flush=True)
