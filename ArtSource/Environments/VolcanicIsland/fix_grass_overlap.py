"""Repair the saved scene, retain the source and render the corrected surface."""
import bpy
import hashlib
import json
import sys
from pathlib import Path

out=Path(__file__).resolve().parent
sys.path.insert(0,str(out))
from surface_cleanup import fix_grass_surfaces

source=out/'VolcanicIsland_Artpass_v3.blend'
dest=out/'VolcanicIsland_Artpass_v4.blend'
source_hash=hashlib.sha256(source.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(source))
scene=bpy.context.scene
affected={name for name in ('MainIsland_BasaltMass','MainIsland_GrassCap','SeaArch_Basalt',
                            'SeaArch_GrassCap','SeaArch_CompanionNeedle','CompanionNeedle_Grass')}


def unrelated_meshes():
    return {o.name:hashlib.sha256(repr(([tuple(v.co) for v in o.data.vertices],
         [tuple(p.vertices) for p in o.data.polygons])).encode()).hexdigest()
        for o in bpy.data.objects if o.type=='MESH' and o.name not in affected}


before=unrelated_meshes()
results=fix_grass_surfaces()
assert len(results)==3,results
assert unrelated_meshes()==before
assert hashlib.sha256(source.read_bytes()).hexdigest()==source_hash
notes=bpy.data.texts.new('README_SINGLE_LAYER_GRASS')
notes.write('SINGLE-LAYER GRASS / ROCK SURFACE\n\n'
            'Grass-covered rock faces have been removed from all three rock/grass pairs.\n'
            'Grass patches remain separate editable objects, aligned to the exact rock rim.\n'
            'Each rock+grass pair is a closed surface when combined; individual rock meshes\n'
            'contain the grass cutouts intentionally. No raised duplicate faces remain.\n')
for obj in bpy.context.selected_objects: obj.select_set(False)
grass=bpy.data.objects['MainIsland_GrassCap']
grass.select_set(True); bpy.context.view_layer.objects.active=grass
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dest))

# Reopening verifies that the saved mesh boundaries and packed texture survive.
bpy.ops.wm.open_mainfile(filepath=str(dest))
from surface_cleanup import check_combined_surface,PAIRS
for rock_name,grass_name,offset in PAIRS:
    check_combined_surface(bpy.data.objects[rock_name],bpy.data.objects[grass_name])
assert bpy.data.images['Basalt_Stylized_Albedo_Packed'].packed_file
report={'native_file':dest.name,'source_file':source.name,'source_sha256':source_hash,
        'source_unchanged':True,'unrelated_meshes_unchanged':True,'saved_file_reopened':True,
        'surfaces':results}
(out/'grass_surface_check.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
scene=bpy.context.scene
scene.cycles.samples=48
scene.render.resolution_percentage=75
scene.render.filepath=str(out/'Preview_v4_SingleLayerGrass.png')
bpy.ops.render.render(write_still=True)
print('GRASS_SURFACE_OK',json.dumps(report),flush=True)
