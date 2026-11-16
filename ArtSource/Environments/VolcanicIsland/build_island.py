"""Editable low-poly volcanic island scene. Blender 2.92, metres, no exports."""
import bpy
import bmesh
import json
import math
import random
import sys
from pathlib import Path
from mathutils import Vector

OUT=Path(__file__).resolve().parent
DETAIL='--detail' in sys.argv
RNG=random.Random(2641)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=1
scene.unit_settings.length_unit='METERS'
scene.render.engine='CYCLES'
scene.cycles.samples=32
scene.cycles.max_bounces=5
scene.cycles.volume_bounces=1
scene.cycles.use_denoising=True
scene.render.resolution_x=1600
scene.render.resolution_y=900
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='Filmic'
scene.view_settings.look='Medium High Contrast'
scene.view_settings.exposure=.3
scene.render.film_transparent=False


def coll(name):
    c=bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c


main=coll('01_MainIsland')
arch_coll=coll('02_ForegroundArch')
coast=coll('03_ShoreRocks')
far=coll('04_DistantIslands')
ocean=coll('05_OceanAndFoam')
atmos=coll('06_CloudsAndSeaMist')
rig=coll('07_LightingAndCameras')
markers=coll('08_ExplorationViewpoints')


def mat(name,color,rough=.9,metal=0):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    m.diffuse_color=(*color,1)
    shader=m.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value=m.diffuse_color
    shader.inputs['Roughness'].default_value=rough
    shader.inputs['Metallic'].default_value=metal
    return m


rocks=[mat('M_Basalt_'+str(i),c) for i,c in enumerate((
    (.055,.071,.079),(.071,.085,.091),(.086,.100,.103),(.065,.077,.080),
    (.101,.109,.105),(.076,.086,.085)))]
grasses=[mat('M_Grass_'+str(i),c) for i,c in enumerate((
    (.095,.155,.046),(.120,.180,.055),(.080,.137,.038),(.135,.185,.063)))]
far_rock=mat('M_DistantBasalt',(.14,.18,.20))
far_grass=mat('M_DistantGrass',(.155,.20,.18) if DETAIL else (.14,.21,.12))
water=mat('M_ColdBlueSea',(.065,.125,.155),.34,.14)
foam=mat('M_SparseFoam',(.43,.56,.57),.85)


def detailed_materials():
    # Metre-scale procedural strata and cracks remain fully editable in Blender.
    for material in rocks:
        nodes=material.node_tree.nodes; links=material.node_tree.links
        base=material.diffuse_color[:3]
        shader=nodes['Principled BSDF']
        coord=nodes.new('ShaderNodeNewGeometry')
        noise=nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=.023; noise.inputs['Detail'].default_value=3
        links.new(coord.outputs['Position'],noise.inputs['Vector'])
        tint=nodes.new('ShaderNodeValToRGB')
        tint.color_ramp.elements[0].position=.18
        tint.color_ramp.elements[0].color=tuple(v*.52 for v in base)+(1,)
        tint.color_ramp.elements[1].position=.83
        tint.color_ramp.elements[1].color=tuple(v*1.25 for v in base)+(1,)
        links.new(noise.outputs['Fac'],tint.inputs[0])
        mapping=nodes.new('ShaderNodeVectorMath'); mapping.operation='MULTIPLY'
        mapping.inputs[1].default_value=(.018,.018,.0025)
        links.new(coord.outputs['Position'],mapping.inputs[0])
        cracks=nodes.new('ShaderNodeTexVoronoi'); cracks.feature='DISTANCE_TO_EDGE'
        cracks.inputs['Scale'].default_value=1
        links.new(mapping.outputs['Vector'],cracks.inputs['Vector'])
        crack_ramp=nodes.new('ShaderNodeValToRGB')
        crack_ramp.color_ramp.elements[0].position=.012
        crack_ramp.color_ramp.elements[0].color=(.16,.16,.16,1)
        crack_ramp.color_ramp.elements[1].position=.085
        crack_ramp.color_ramp.elements[1].color=(1,1,1,1)
        links.new(cracks.outputs['Distance'],crack_ramp.inputs[0])
        blend=nodes.new('ShaderNodeMixRGB'); blend.blend_type='MULTIPLY'
        blend.inputs[0].default_value=.30
        links.new(tint.outputs[0],blend.inputs[1]); links.new(crack_ramp.outputs[0],blend.inputs[2])
        sep=nodes.new('ShaderNodeSeparateXYZ'); links.new(coord.outputs['Position'],sep.inputs[0])
        scale=nodes.new('ShaderNodeMath'); scale.operation='MULTIPLY'; scale.inputs[1].default_value=.14
        links.new(sep.outputs['Z'],scale.inputs[0])
        sine=nodes.new('ShaderNodeMath'); sine.operation='SINE'; links.new(scale.outputs[0],sine.inputs[0])
        bands=nodes.new('ShaderNodeMapRange')
        bands.inputs['From Min'].default_value=-1; bands.inputs['From Max'].default_value=1
        bands.inputs['To Min'].default_value=.64; bands.inputs['To Max'].default_value=1
        links.new(sine.outputs[0],bands.inputs['Value'])
        layer=nodes.new('ShaderNodeMixRGB'); layer.blend_type='MULTIPLY'; layer.inputs[0].default_value=.30
        links.new(blend.outputs[0],layer.inputs[1]); links.new(bands.outputs[0],layer.inputs[2])
        links.new(layer.outputs[0],shader.inputs['Base Color'])
        bump=nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.15
        bump.inputs['Distance'].default_value=1.5
        links.new(crack_ramp.outputs[0],bump.inputs['Height']); links.new(bump.outputs[0],shader.inputs['Normal'])
    for material in grasses:
        nodes=material.node_tree.nodes; links=material.node_tree.links
        base=material.diffuse_color[:3]
        material.diffuse_color=tuple(v*.72 for v in base)+(1,)
        shader=nodes['Principled BSDF']
        coord=nodes.new('ShaderNodeNewGeometry')
        noise=nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=.022
        noise.inputs['Detail'].default_value=3
        links.new(coord.outputs['Position'],noise.inputs['Vector'])
        colors=nodes.new('ShaderNodeValToRGB')
        colors.color_ramp.elements[0].color=tuple(v*.30 for v in base)+(1,)
        colors.color_ramp.elements[1].color=tuple(v*.80 for v in base)+(1,)
        links.new(noise.outputs['Fac'],colors.inputs[0]); links.new(colors.outputs[0],shader.inputs['Base Color'])
        bump=nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.2
        bump.inputs['Distance'].default_value=.38
        links.new(noise.outputs['Fac'],bump.inputs['Height']); links.new(bump.outputs[0],shader.inputs['Normal'])
    shader=water.node_tree.nodes['Principled BSDF']
    shader.inputs['Base Color'].default_value=(.022,.055,.074,1)
    shader.inputs['Roughness'].default_value=.25
    shader.inputs['Metallic'].default_value=.22
    nodes=water.node_tree.nodes; links=water.node_tree.links
    coord=nodes.new('ShaderNodeNewGeometry')
    noise=nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=.19
    noise.inputs['Detail'].default_value=2
    links.new(coord.outputs['Position'],noise.inputs['Vector'])
    bump=nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.36
    bump.inputs['Distance'].default_value=.4
    links.new(noise.outputs['Fac'],bump.inputs['Height']); links.new(bump.outputs[0],shader.inputs['Normal'])
    nodes=foam.node_tree.nodes; links=foam.node_tree.links
    output=nodes['Material Output']; shader=nodes['Principled BSDF']
    coord=nodes.new('ShaderNodeNewGeometry')
    noise=nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=.16
    noise.inputs['Detail'].default_value=2
    links.new(coord.outputs['Position'],noise.inputs['Vector'])
    ramp=nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position=.42
    ramp.color_ramp.elements[1].position=.67
    links.new(noise.outputs['Fac'],ramp.inputs[0])
    transparent=nodes.new('ShaderNodeBsdfTransparent')
    mix=nodes.new('ShaderNodeMixShader')
    links.new(ramp.outputs[0],mix.inputs[0]); links.new(transparent.outputs[0],mix.inputs[1])
    links.new(shader.outputs[0],mix.inputs[2]); links.new(mix.outputs[0],output.inputs['Surface'])


if DETAIL:
    detailed_materials()


def empty(name,collection,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None)
    collection.objects.link(o)
    o.location=loc
    o.empty_display_size=25
    return o


def mesh(name,verts,faces,mats,collection,parent=None,indices=None,smooth=False):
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
    for material in mats:
        data.materials.append(material)
    for polygon in data.polygons:
        polygon.use_smooth=smooth or DETAIL
        if indices:
            polygon.material_index=indices[polygon.index]%len(mats)
    # Simple cubic metre-based tiling UVs; all native materials use solid colors.
    uv=data.uv_layers.new(name='UV_Tiling')
    for polygon in data.polygons:
        normal=polygon.normal
        drop=max(range(3),key=lambda i:abs(normal[i]))
        axes=[i for i in range(3) if i!=drop]
        for loop in polygon.loop_indices:
            p=data.vertices[data.loops[loop].vertex_index].co
            uv.data[loop].uv=(p[axes[0]]/256,p[axes[1]]/256)
    return obj


def point_at(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()


# Loft a solid asymmetric mountain: a vertical seaward wall and a broad grassy
# back slope. Fine erosion noise and tiny triangles are deliberately omitted.
main_root=empty('MainIsland_ROOT',main,(550,500,0))
main_root['summit_height_m']=880.0
main_root['note']='Solid rock mass, separate editable grassy faces, metre geometry.'
along=Vector((.52,1.2,0) if DETAIL else (1,.6,0)).normalized()
back=Vector((along.y,-along.x,0)) if DETAIL else Vector((-along.y,along.x,0))
sections=97 if DETAIL else 33
start=-.55 if DETAIL else -.19
end=1.08


def section(u):
    envelope=max(0,math.sin(math.pi*(u-start)/(end-start)))**.68
    height=(1000 if DETAIL else 880)*((u-start)/(-start) if u<0 else max(0,1-u)**(1.04 if DETAIL else 1.14))
    if DETAIL:
        height+=(25*math.sin(u*19)+11*math.sin(u*43))*max(0,1-abs(u))
    height=max(5,height)
    ridge=Vector((520*u+13*math.sin(u*25),1200*u,0)) if DETAIL else Vector((1000*u,600*u,0))
    front_width=(20+45*envelope) if DETAIL else (35+75*envelope)
    back_width=30+(930 if DETAIL else 570)*envelope
    return ridge,height,front_width,back_width


def wall_point(u,fraction,row):
    ridge,height,width,_=section(u)
    extra=(1-fraction)*(70 if DETAIL else 35)+9*math.sin(u*44+row*.9)
    p=ridge-back*(width+extra)
    p.z=-20+(height+20)*fraction
    if DETAIL:
        displacement=4*math.sin(p.z*.15)+5*math.sin(u*92+fraction*8)+2*math.sin(u*183-fraction*21)
        p-=back*displacement
    return p


def slope_point(u,t):
    ridge,height,_,width=section(u)
    p=ridge+back*width*t
    factor=max(0,1-t**(1.10 if DETAIL else 1.35))
    p.z=height*factor-15*t
    p.z+=math.sin(u*31+t*13)*7*math.sin(t*math.pi)
    if DETAIL:
        p.z+=(10*math.sin(u*83+t*23)+6*math.cos(u*39-t*42))*math.sin(t*math.pi)
    return p


verts=[]
rows=[]
us=([start+(-start)*i/16 for i in range(16)]+[end*i/80 for i in range(81)]
    if DETAIL else [start+(end-start)*i/(sections-1) for i in range(sections)])
front_fractions=([i/25*.98 for i in range(26)] if DETAIL else [0,.12,.25,.39,.53,.67,.80,.91,.98])
back_ts=([i/24 for i in range(1,25)] if DETAIL else [.12,.28,.46,.65,.83,1.0])
for i,u in enumerate(us):
    ring=[wall_point(u,f,j) for j,f in enumerate(front_fractions)]
    ring.append(slope_point(u,0))
    ring.extend(slope_point(u,t) for t in back_ts)
    # Close underground; no open bottom on the reusable main island mesh.
    p=ring[-1].copy(); p.z=-40; ring.append(p)
    p=ring[0].copy(); p.z=-40; ring.append(p)
    rows.append(ring)
    verts.extend(tuple(p) for p in ring)
n=len(rows[0])
faces=[]
indices=[]
for i in range(sections-1):
    for j in range(n):
        a=i*n+j; b=(i+1)*n+j; c=(i+1)*n+(j+1)%n; d=i*n+(j+1)%n
        faces.extend(((a,b,c),(a,c,d)))
        choice=(i//3+j//2)%4
        indices.extend((choice,choice if i%3 else (choice+1)%4))
faces.extend((tuple(reversed(range(n))),tuple(range((sections-1)*n,sections*n))))
indices.extend((0,1))
rock=mesh('MainIsland_BasaltMass',verts,faces,rocks,main,main_root,indices)

grass_verts=[]; grass_faces=[]; grass_indices=[]
for i in range(sections-1):
    for j in range(len(front_fractions)-1,len(front_fractions)+len(back_ts)):
        a,b,c,d=rows[i][j],rows[i+1][j],rows[i+1][j+1],rows[i][j+1]
        if min(p.z for p in (a,b,c,d))<18:
            continue
        if DETAIL and abs((b-a).cross(d-a).normalized().z)<.40:
            continue
        count=len(grass_verts)
        grass_verts.extend(tuple(p+Vector((0,0,1.1))) for p in (a,b,c,d))
        grass_faces.extend(((count,count+1,count+2),(count,count+2,count+3)))
        choice=((i//12+j//8) if DETAIL else (i//4+j//2))%len(grasses)
        grass_indices.extend((choice,choice))
grass=mesh('MainIsland_GrassCap',grass_verts,grass_faces,grasses,main,main_root,grass_indices)

if DETAIL:
    # A connected lower headland broadens the island's right-hand coast and
    # provides a gentler exploration area below the principal mountain.
    headland=empty('MainIsland_LowerHeadland_ROOT',main,(1220,80,0))
    ring_sides=64
    levels=[(1.03,-25),(1.02,0),(.98,25),(.90,50),(.72,85),(.45,110),(.15,120)]
    hv=[]
    for radius,height in levels:
        for i in range(ring_sides):
            a=2*math.pi*i/ring_sides
            irregular=1+.08*math.sin(3*a)+.04*math.cos(7*a)
            z=height+(10*math.sin(3*a)+8*math.cos(2*a))*radius if height>0 else height
            hv.append((650*radius*math.cos(a)*irregular,420*radius*math.sin(a)*irregular,z))
    hf=[tuple(reversed(range(ring_sides)))]; hi=[0]
    for row in range(len(levels)-1):
        for i in range(ring_sides):
            a=row*ring_sides+i; b=row*ring_sides+(i+1)%ring_sides
            hf.extend(((a,b,b+ring_sides),(a,b+ring_sides,a+ring_sides)))
            hi.extend((row%4,row%4))
    hf.append(tuple(range((len(levels)-1)*ring_sides,len(levels)*ring_sides))); hi.append(1)
    mesh('MainIsland_LowerHeadland_Basalt',hv,hf,rocks,main,headland,hi)
    gv=[tuple(Vector(v)+Vector((0,0,.7))) for v in hv]
    gf=[]; gi=[]
    for row in range(3,len(levels)-1):
        for i in range(ring_sides):
            a=row*ring_sides+i; b=row*ring_sides+(i+1)%ring_sides
            gf.extend(((a,b,b+ring_sides),(a,b+ring_sides,a+ring_sides)))
            gi.extend((row%4,row%4))
    gf.append(tuple(range((len(levels)-1)*ring_sides,len(levels)*ring_sides))); gi.append(0)
    mesh('MainIsland_LowerHeadland_Grass',gv,gf,grasses,main,headland,gi)


def crag(name,position,rx,ry,height,collection,parent=None,seed=0,cap=True,sides=9):
    local=random.Random(seed)
    jitter=[local.uniform(.73,1.17) if DETAIL else local.uniform(.83,1.12) for _ in range(sides)]
    vertices=[]
    for level,scale in ((-12,1.12),(0,1.04),(.28*height,1),(.72*height,.88),(height,.72)):
        for i in range(sides):
            angle=2*math.pi*i/sides
            x=rx*math.cos(angle)*jitter[i]*scale
            y=ry*math.sin(angle)*jitter[i]*scale
            z=level if level<=0 else level*(.94+.06*math.sin(angle+seed))
            vertices.append((x,y,z))
    faces=[tuple(reversed(range(sides)))]
    for j in range(4):
        for i in range(sides):
            a=j*sides+i; b=j*sides+(i+1)%sides
            c=(j+1)*sides+(i+1)%sides; d=(j+1)*sides+i
            faces.extend(((a,b,c),(a,c,d)))
    faces.append(tuple(range(4*sides,5*sides)))
    obj=mesh(name,vertices,faces,rocks,collection,parent,
             [(j//(sides*2)+seed)%len(rocks) for j in range(len(faces))])
    obj.location=position
    if cap:
        top=vertices[4*sides:]
        cap_obj=mesh(name+'_Grass',[tuple(Vector(p)+Vector((0,0,.8))) for p in top],
                     [tuple(range(sides))],grasses,collection,parent,[seed%len(grasses)])
        cap_obj.location=position
    return obj


# Broad cliff buttresses, rather than dense small rock scatter.
for i in range(10):
    u=.02+i*.082
    p=wall_point(u,.0,0)
    p+=back*-4
    p.z=0
    height=section(u)[1]*((.13+.05*math.sin(i*1.7)) if DETAIL else (.18+.08*math.sin(i*1.7)))
    crag('Coast_Buttress_%02d'%i,tuple(p+main_root.location),
          RNG.uniform(35,60),RNG.uniform(30,47),height,coast,seed=60+i,sides=11 if DETAIL else 7,cap=not DETAIL)

# Foreground arch: a real open tunnel cut into an independently editable stack.
arch_root=empty('SeaArch_ROOT',arch_coll,(-300,-950,0))
arch_root['note']='Real boolean-applied opening; not a dark decal or background card.'
sides=64 if DETAIL else 20
vertices=[]
arch_levels=([(-.10,1.06),(0,1.06),(.12,1.02),(.28,1.04),(.46,.99),(.65,.96),(.84,.94),(1,.90)]
             if DETAIL else [(-.10,1.06),(0,1.06),(.32,1.0),(.67,.96),(1,.90)])
for t,scale in arch_levels:
    for i in range(sides):
        a=2*math.pi*i/sides
        radius=1+.045*math.sin(a*3+.8)
        if DETAIL: radius+=.07*math.sin(a*5)+.035*math.sin(a*11+t*7)
        x=142*math.cos(a)*radius*scale
        y=(76 if DETAIL else 67)*math.sin(a)*radius*scale
        height=196-.31*x+8*math.sin(a*2)
        vertices.append((x,y,t*height))
faces=[tuple(reversed(range(sides)))]
for j in range(len(arch_levels)-1):
    for i in range(sides):
        a=j*sides+i; b=j*sides+(i+1)%sides
        faces.append((a,b,(j+1)*sides+(i+1)%sides,(j+1)*sides+i))
if DETAIL:
    arch_top=vertices[(len(arch_levels)-1)*sides:]
    arch_centre=sum((Vector(p) for p in arch_top),Vector())/sides
    centre_index=len(vertices)
    vertices.append(tuple(arch_centre))
    faces.extend((centre_index,(len(arch_levels)-1)*sides+i,
                  (len(arch_levels)-1)*sides+(i+1)%sides) for i in range(sides))
else:
    faces.append(tuple(range((len(arch_levels)-1)*sides,len(arch_levels)*sides)))
arch=mesh('SeaArch_Basalt',vertices,faces,rocks,arch_coll,arch_root,
          [(i//sides)%4 for i in range(len(faces))])
hole_verts=[]
for y in (-180,180):
    for i in range(24):
        a=2*math.pi*i/24
        distort=1+(.08*math.sin(5*a+.5) if DETAIL else 0)
        hole_verts.append((28+55*math.cos(a)*(1+.04*math.sin(3*a))*distort,y,32+80*math.sin(a)*distort))
hole_faces=[tuple(reversed(range(24))),tuple(range(24,48))]
hole_faces.extend((i,(i+1)%24,(i+1)%24+24,i+24) for i in range(24))
cut=mesh('TEMP_ArchTunnel',hole_verts,hole_faces,[rocks[0]],arch_coll,arch_root)
for obj in bpy.context.selected_objects: obj.select_set(False)
arch.select_set(True)
bpy.context.view_layer.objects.active=arch
mod=arch.modifiers.new('Natural open sea arch','BOOLEAN')
mod.operation='DIFFERENCE'; mod.solver='EXACT'; mod.object=cut
bpy.ops.object.modifier_apply(modifier=mod.name)
bpy.data.objects.remove(cut,do_unlink=True)
top=vertices[(len(arch_levels)-1)*sides:(len(arch_levels))*sides]
top_centre=sum((Vector(p) for p in top),Vector())/sides
gverts=[tuple(top_centre+Vector((0,0,1.0)))]+[tuple(Vector(p)+Vector((0,0,1.0))) for p in top]
gfaces=[(0,i+1,(i+1)%sides+1) for i in range(sides)]
mesh('SeaArch_GrassCap',gverts,gfaces,grasses,arch_coll,arch_root,[i//5%4 for i in range(sides)])
crag('SeaArch_CompanionNeedle',(175,25,0),19,26,133,arch_coll,arch_root,seed=81,sides=8)


def foam_ribbon(name,points,width,skip_arch=False):
    centre=sum((Vector(p) for p in points),Vector())/len(points)
    vertices=[]
    faces=[]
    for i,p in enumerate(points):
        p=Vector(p); p.z=1.2
        if DETAIL: p.z=1.2*math.sin(p.x*.040+p.y*.026)+.46*math.sin(p.x*.091-p.y*.045)+.12
        direction=p-centre; direction.z=0
        direction.normalize()
        for distance in (3,width):
            q=p+direction*distance
            vertices.append(tuple(q))
    for i,p in enumerate(points):
        if i%7 in (0,1): continue
        if skip_arch and abs(p[0]-(-300+28))<58: continue
        j=(i+1)%len(points)
        faces.append((2*i,2*i+1,2*j+1,2*j))
    return mesh(name,vertices,faces,[foam],ocean)


coastline=[tuple(main_root.location+row[0]) for row in rows]
coastline+= [tuple(main_root.location+row[len(front_fractions)+len(back_ts)]) for row in reversed(rows)]
foam_ribbon('MainIsland_BrokenShoreFoam',coastline,13)
arch_foot=[tuple(Vector(p)+arch_root.location) for p in vertices[:sides]]
foam_ribbon('SeaArch_BrokenShoreFoam',arch_foot,8,True)
for i in range(32):
    u=RNG.uniform(-.12,.96)
    p=wall_point(u,0,0)+main_root.location-back*RNG.uniform(40,145)
    p.z=-RNG.uniform(0,4)
    crag('ShoreRock_%02d'%i,tuple(p),RNG.uniform(7,19),RNG.uniform(6,18),
          RNG.uniform(6,22),coast,seed=120+i,cap=False,sides=6)

# Low-resolution water geometry gives broad, quiet polygonal waves.
N=384 if DETAIL else 144
extent=10500
vertices=[]
for j in range(N+1):
    y=-4300+extent*j/N
    for i in range(N+1):
        x=-extent/2+extent*i/N
        z=(1.2*math.sin(x*.040+y*.026)+.46*math.sin(x*.091-y*.045) if DETAIL
           else .8*math.sin(x*.022+y*.033)+.35*math.sin(x*.053-y*.018))
        vertices.append((x,y,z))
faces=[]
for j in range(N):
    for i in range(N):
        a=j*(N+1)+i; b=a+1; c=a+N+2; d=a+N+1
        faces.extend(((a,b,c),(a,c,d)))
mesh('Ocean_PolygonalNearWater',vertices,faces,[water],ocean)
mesh('Ocean_FarHorizon',[(-180000,-180000,-1.3),(180000,-180000,-1.3),
                          (180000,180000,-1.3),(-180000,180000,-1.3)],
     [(0,1,2,3)],[water],ocean)

# Three genuine distant land masses, rather than a flat backdrop image.
for index,(centre,rx,ry,height) in enumerate((
        ((-2700,6200,0),1900,1250,540),
        ((-500,8600,0),2200,1200,720),
        ((3200,9400,0),2700,1500,860))):
    far_root=empty('DistantIsland_%02d_ROOT'%index,far,centre)
    ring_count=18 if DETAIL else 7; count=64 if DETAIL else 22
    vv=[]
    for j in range(ring_count):
        t=j/(ring_count-1)
        r=max(.015,1-t)
        for i in range(count):
            a=2*math.pi*i/count
            radial=1+.10*math.sin(3*a+index)
            z=height*t**.85*(.80+.20*math.cos(a*2+index)*(1-t if DETAIL else 1)) if j else -20
            if DETAIL and j:
                z*=.80+(.15*math.sin(a*5+t*4)+.12*math.sin(a*9-t*8))*(1-t)
            vv.append((rx*r*math.cos(a)*radial+80*t,ry*r*math.sin(a)*radial,z))
    ff=[tuple(reversed(range(count)))]; ii=[0]
    for j in range(ring_count-1):
        for i in range(count):
            a=j*count+i; b=j*count+(i+1)%count; c=b+count; d=a+count
            ff.extend(((a,b,c),(a,c,d))); ii.extend((0 if j<2 else 1,0 if j<2 else 1))
    ff.append(tuple(range((ring_count-1)*count,ring_count*count))); ii.append(1)
    mesh('DistantIsland_%02d_Land'%index,vv,ff,[far_rock,far_grass],far,far_root,ii)

# A low-frequency procedural overcast sky. No photo cards or external images.
world=bpy.data.worlds.new('WORLD_OvercastNorthAtlantic')
world.use_nodes=True
nodes=world.node_tree.nodes; links=world.node_tree.links
background=nodes['Background']; background.inputs['Strength'].default_value=.55
tex=nodes.new('ShaderNodeTexCoord')
noise=nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=5.5 if DETAIL else 3.2
noise.inputs['Detail'].default_value=3 if DETAIL else 1
links.new(tex.outputs['Normal'],noise.inputs['Vector'])
ramp=nodes.new('ShaderNodeValToRGB')
ramp.color_ramp.elements[0].position=.20
ramp.color_ramp.elements[0].color=(.26,.31,.37,1)
ramp.color_ramp.elements[1].position=.78
ramp.color_ramp.elements[1].color=(.70,.73,.75,1)
links.new(noise.outputs['Fac'],ramp.inputs[0])
links.new(ramp.outputs['Color'],background.inputs['Color'])
scene.world=world

if DETAIL:
    # Broad procedural clouds on a shallow deformed ceiling, no photograph.
    cloudmat=bpy.data.materials.new('M_OvercastCloudCeiling')
    cloudmat.use_nodes=True
    ns=cloudmat.node_tree.nodes; ns.clear(); ls=cloudmat.node_tree.links
    output=ns.new('ShaderNodeOutputMaterial'); emission=ns.new('ShaderNodeEmission')
    emission.inputs['Strength'].default_value=1.1
    coord=ns.new('ShaderNodeNewGeometry')
    noise=ns.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=.00037
    noise.inputs['Detail'].default_value=3.2; noise.inputs['Roughness'].default_value=.65
    ls.new(coord.outputs['Position'],noise.inputs['Vector'])
    ramp=ns.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position=.25; ramp.color_ramp.elements[0].color=(.16,.20,.25,1)
    ramp.color_ramp.elements[1].position=.74; ramp.color_ramp.elements[1].color=(.72,.75,.77,1)
    ls.new(noise.outputs['Fac'],ramp.inputs[0]); ls.new(ramp.outputs[0],emission.inputs['Color'])
    ls.new(emission.outputs[0],output.inputs['Surface'])
    cv=[]; cf=[]; count=30
    for j in range(count+1):
        for i in range(count+1):
            x=-50000+100000*i/count; y=-30000+100000*j/count
            cv.append((x,y,1650+80*math.sin(x*.0006+y*.0003)))
    for j in range(count):
        for i in range(count):
            a=j*(count+1)+i; cf.append((a,a+1,a+count+2,a+count+1))
    ceiling=mesh('Clouds_OvercastCeiling',cv,cf,[cloudmat],atmos)
    ceiling.cycles_visibility.shadow=False
    ceiling.cycles_visibility.diffuse=False


def volume_box(name,location,dimensions,density,local=False):
    material=bpy.data.materials.new('M_'+name)
    material.use_nodes=True
    ns=material.node_tree.nodes; ns.clear(); ls=material.node_tree.links
    out=ns.new('ShaderNodeOutputMaterial')
    vol=ns.new('ShaderNodeVolumePrincipled')
    vol.inputs['Color'].default_value=(.72,.78,.82,1)
    vol.inputs['Density'].default_value=density
    vol.inputs['Anisotropy'].default_value=.15
    ls.new(vol.outputs['Volume'],out.inputs['Volume'])
    if local:
        coord=ns.new('ShaderNodeTexCoord')
        noise=ns.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=3.0
        noise.inputs['Detail'].default_value=0
        ls.new(coord.outputs['Generated'],noise.inputs['Vector'])
        ramp=ns.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position=.40; ramp.color_ramp.elements[0].color=(0,0,0,1)
        ramp.color_ramp.elements[1].position=.68; ramp.color_ramp.elements[1].color=(density,)*3+(1,)
        ls.new(noise.outputs['Fac'],ramp.inputs[0]); ls.new(ramp.outputs[0],vol.inputs['Density'])
    x,y,z=(d/2 for d in dimensions)
    v=[(a*x,b*y,c*z) for a,b,c in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),
                                  (-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]
    f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    obj=mesh(name,v,f,[material],atmos)
    obj.location=location
    obj.display_type='WIRE'
    obj.hide_select=True
    return obj


volume_box('Atmosphere_SeaHaze',(0,16000,500 if DETAIL else 900),
           (65000,62000,1800 if DETAIL else 2600),.000023 if DETAIL else .000065)
volume_box('Mist_MainIslandBackSlope',(950,1350,280),(2200,1100,230),.00022 if DETAIL else .00065,True)
volume_box('Mist_DistantCloudBelt',(-600,7600,390),(11000,4000,350),.00018 if DETAIL else .00030,True)

# Broad, very soft right-side illumination through an unbroken cloud ceiling.
sun_data=bpy.data.lights.new('LIGHT_DiffuseOvercast','SUN')
sun_data.energy=1.35; sun_data.angle=math.radians(30)
sun=bpy.data.objects.new('LIGHT_DiffuseOvercast',sun_data); rig.objects.link(sun)
sun.location=(2500,1200,3500); point_at(sun,(550,500,0))
fill_data=bpy.data.lights.new('LIGHT_SkyFill','AREA')
fill_data.energy=45000000 if DETAIL else 90000000; fill_data.shape='DISK'; fill_data.size=4500
fill=bpy.data.objects.new('LIGHT_SkyFill',fill_data); rig.objects.link(fill)
fill.location=(-1600,-1800,2400); point_at(fill,(500,500,150))


def camera(name,position,target,lens):
    data=bpy.data.cameras.new(name)
    data.lens=lens; data.sensor_width=36; data.clip_start=.2; data.clip_end=250000
    obj=bpy.data.objects.new(name,data); rig.objects.link(obj)
    obj.location=position; point_at(obj,target)
    return obj


hero=camera('CAM_MainComposition_24mm',(-1500,-1200,320) if DETAIL else (0,-1800,320),
            (390,1500,100) if DETAIL else (0,1000,100),24)
if DETAIL:
    # Keep the independent foreground arch in the lower-left of the new view.
    old=arch_root.location.copy()
    arch_root.location=(-1290,-300,0)
    foam_arch=bpy.data.objects['SeaArch_BrokenShoreFoam']
    foam_arch.location=arch_root.location-old
    main_root['summit_height_m']=1000.0
overview=camera('CAM_Overview',(-2300,-3200,2100),(400,400,0),35)
pov=slope_point(.68,.35)+main_root.location+Vector((0,0,2.8))
eye=empty('Explore_GrassRidge_EyeHeight',markers,tuple(pov))
eye['eye_height_above_grass_m']=1.7
ground=camera('CAM_GrassRidge_POV_28mm',tuple(pov),(550,500,790),28)
scene.camera=hero
scene['scene_type']='Detailed stylized-realistic 3D environment' if DETAIL else 'Low-poly editable 3D environment blockout / art pass'
scene['scale']='Metres; main summit %s m; real separated foreground arch.'%(1000 if DETAIL else 880)
scene['note']='No Unity export, gameplay code, player rig, navigation or baked terrain.'
notes=bpy.data.texts.new('README_VOLCANIC_ISLAND')
notes.write(('DETAILED VOLCANIC ISLAND\n\n' if DETAIL else 'LOW-POLY VOLCANIC ISLAND\n\n')+
    'All landforms and the arch opening are editable 3D meshes, in metres.\n'
    'Collections separate main rock, grass, sea arch, distant islands, water and atmosphere.\n'
    'CAM_MainComposition_24mm is the requested elevated wide composition.\n'
    'CAM_Overview and CAM_GrassRidge_POV_28mm provide alternate inspection views.\n'
    'Ocean is a static low-poly wave surface. Fog is Blender volume shading.\n'
    'Solid grass colors, broad rock facets, no individual grass blades or photo textures.\n'
    'This is a visual scene prototype; gameplay traversal and Unity conversion are later work.\n')

# Camera-ready viewport, with uncluttered low-poly material colors.
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            space=area.spaces.active
            space.clip_start=.5; space.clip_end=250000
            space.region_3d.view_perspective='CAMERA'
            space.overlay.show_overlays=False
            space.shading.type='SOLID'; space.shading.color_type='MATERIAL'

stats=[]
for obj in bpy.data.objects:
    if obj.type!='MESH': continue
    assert all(abs(s-1)<1e-6 for s in obj.scale),obj.name
    obj.data.calc_loop_triangles()
    stats.append({'name':obj.name,'vertices':len(obj.data.vertices),'triangles':len(obj.data.loop_triangles)})
native='VolcanicIsland_Detailed_v2.blend' if DETAIL else 'VolcanicIsland_LowPoly_v1.blend'
report={'native_file':native,'metres':True,'main_summit_m':1000 if DETAIL else 880,
        'camera_lens_mm':24,'mesh_count':len(stats),'triangles':sum(o['triangles'] for o in stats),
        'meshes':stats,'arch_boolean_applied':not arch.modifiers,'external_images':len(bpy.data.images)}
(OUT/('scene_check_detailed.json' if DETAIL else 'scene_check.json')).write_text(json.dumps(report,indent=2),encoding='utf-8')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/native))
scene.render.resolution_percentage=60
scene.cycles.samples=24 if DETAIL else 16
scene.render.filepath=str(OUT/('Preview_Draft_Detailed.png' if DETAIL else 'Preview_Draft_Main.png'))
bpy.ops.render.render(write_still=True)
print('ISLAND_SCENE_OK',json.dumps({k:v for k,v in report.items() if k!='meshes'}))
