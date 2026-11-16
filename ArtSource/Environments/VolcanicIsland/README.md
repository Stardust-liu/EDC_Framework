# Volcanic island — editable Blender environment

Open **VolcanicIsland_Artpass_v5.blend** for the latest scene. This replaces the face-grid grass/rock boundaries with continuous, erosion-shaped material transitions on welded surfaces. Earlier files, including v4, are retained. This is a native 3D environment built and rendered in Blender 2.92. The concept image is retained separately under `Concept/`; it is not used as a background card or projected scene texture.

## Organic grass/rock transition (v5)

Each of the three affected landforms now has **one welded, closed surface** and a shared material, `ART_Terrain_OrganicGrassRock`. The old broad vegetation footprint is retained in the soft, paintable vertex color layer `TerrainCoverage`; its boundary is diffused and then varied by slope, warped rock ribs and finer erosion noise. The final blend is evaluated continuously at each shading point, so its edges do not follow the old rectangular face assignments. No second surface or alpha overlay is used.

The former `MainIsland_GrassCap`, `SeaArch_GrassCap` and `CompanionNeedle_Grass` mesh objects are joined into their respective rock meshes. Edit the **GRASS_ROCK_CONTROLS** group on the material to adjust **Grass coverage**, **Edge blend width**, **Macro patch scale** and **Edge breakup**. Vertex Paint on `TerrainCoverage` edits the broader vegetation footprint.

`Preview_v5_OrganicTransition_Main.png` shows the whole scene; `Preview_v5_OrganicTransition_Detail.png` shows the boundary close up. `CAM_GrassRock_Transition_Detail` is saved as an alternate inspection camera. `organic_transition_check.json` records closed/manifold checks, consistent face orientation, the absence of duplicate faces, the unchanged source v4 and preservation of unrelated meshes and UVs.

Run `organic_grass_transition.py` to migrate the saved v4 to v5, then `review_organic_transition.py` to reopen the result, check the saved coverage layer and render the focused closeup. The v5 previews use Cycles, 48–64 samples and OpenImageDenoise.

## Single-layer grass fix (v4)

In the retained v4, **6,205 underlying rock faces** were removed across the main island, arch top and companion needle. Its grass patches remain separate editable objects, snapped onto the original surface boundary. Each rock-plus-grass pair forms a closed combined shell with zero duplicate faces and no boundary gaps. In v5 those matching boundaries are welded into single meshes. The no-overlap repair is preserved.

`grass_surface_check.json` records exact face matching, combined-surface checks and reopening of the saved v4. `Preview_v4_SingleLayerGrass.png` shows the corrected scene. `fix_grass_overlap.py` repairs the saved v3 without overwriting it; `surface_cleanup.py` also runs in subsequent art-pass builds to prevent the overlapping layers from returning.

## Current art pass

The scene follows the supplied composition: a major triangular mountain on the right, a separate grass-capped sea arch on the lower left, a water channel between them, offshore rocks and distant islands. The latest pass emphasizes a steep western cliff, broader grassy flanks, irregular horizontal strata, exposed rocky ledges, subdued green vegetation, cold blue water and grey overcast light.

The principal summit design height is **1,300 metres**. The scene uses metres and unit object scales. The corrected geometry is approximately **340,000 triangles** across **73 mesh objects**; most triangles belong to the broad ocean surface. This is an environment art prototype. Production gameplay traversal, collision, LODs, ocean animation and Unity scene assembly remain separate tasks.

## Organisation

| Collection | Editable content |
|---|---|
| `01_MainIsland` | Closed welded terrain with continuous grass/rock material |
| `02_ForegroundArch` | Closed arch and companion needle with the same organic material |
| `03_ShoreRocks` | Coastal buttresses and smaller offshore boulders |
| `04_DistantIslands` | Three multi-peaked terrain meshes |
| `05_OceanAndFoam` | Static wave mesh, far ocean and broken coastal foam strips |
| `06_CloudsAndSeaMist` | Procedural sky dome and editable volume fog regions |
| `07_LightingAndCameras` | Overcast lighting and three viewpoints |
| `08_ExplorationViewpoints` | Eye-height marker for the terrain study |

Move `MainIsland_ROOT` or `SeaArch_ROOT` to reposition the corresponding principal landform. Coastal rocks and foam are separate world-space dressing, so adjust these with their island when changing the layout substantially. In v5, each main rock/grass landform is a single welded mesh.

## Views and renders

- `CAM_MainComposition_24mm`: the elevated composition, saved as the active scene camera.
- `CAM_Overview`: a higher view for inspecting the site's full 3D arrangement.
- `CAM_GrassRidge_POV_28mm`: a coastal eye-height study, placed 1.7 m above a small natural shelf overlooking the sea.
- `Preview_Artpass_Main.png`: the actual main-view Blender render.
- `Preview_Artpass_Overview.png`: the 3D site overview.
- `Preview_Artpass_GroundPOV.png`: the terrain-level render.

The main render uses Cycles with 128 samples, adaptive sampling, OpenImageDenoise and 1600 × 900 output. Secondary views use lower sample counts. The latest file starts in material-preview mode to show the packed rock texture. Press **Numpad 0** for the main camera; use **Z > Rendered** or **F12** to inspect the full Cycles atmosphere. The large fog boxes and sky dome are displayed as wireframes and cannot be selected accidentally. Overlays are hidden in the default camera view; toggle them when editing.

## Materials and portability

The scene needs no add-ons. A stylized basalt albedo texture was generated with the built-in image_gen tool and is included under `Textures/Basalt_Stylized_Albedo_v1.png`, packed into the native file, and applied with box projection. The texture prompt is recorded in [Textures/Basalt_Texture_Prompt.md](Textures/Basalt_Texture_Prompt.md). Vegetation uses coherent procedural color variation; clouds and mist use Blender shaders and volumes. The ocean is static geometry with procedural surface shading, rather than a simulated or animated sea. The packed file has no missing external-image dependency.

The native scene is stored outside Unity's `Assets` directory. No Unity asset, prefab or export has been created. For later Unity production, convert the axes at export, select the reusable geometry, author appropriate colliders/LODs, and bake or rebuild the procedural materials, water, foam, sky and fog for the chosen render pipeline.

## Iterations and reproduction

- `VolcanicIsland_LowPoly_v1.blend`: retained low-poly draft.
- `VolcanicIsland_Detailed_v2.blend`: retained earlier detailed terrain study.
- `VolcanicIsland_Artpass_v3.blend`: retained art pass before the overlapping-surface repair.
- `VolcanicIsland_Artpass_v4.blend`: corrected single-layer grass/rock surfaces, using the saved v3 as its source.
- `VolcanicIsland_Artpass_v5.blend`: continuous organic grass/rock blending on welded surfaces, using the saved v4.
- `build_island.py`: builds the low-poly draft. Pass `-- --detail` to build the earlier detailed version.
- `artpass_scene.py`: reads v2, replaces the principal landforms/dressing and saves v3.
- `render_scene.py -- --art`: reopens v3, verifies the true arch opening and closed principal rock meshes, sets the ground viewpoint, and produces final renders.
- `finalize_ground_view.py`: adds the small natural coastal shelf, sets the final eye-height camera and renders that view.
- `artpass_check.json` and `saved_artpass_check.json`: geometry counts and saved-file verification, including ray tests through the arch and camera composition checks.

Rebuilding replaces the corresponding generated iteration. Preserve subsequent hand edits in a separate file before rerunning a builder. The earlier image-generation prompt belongs only to the initial concept image, not the native scene construction.
