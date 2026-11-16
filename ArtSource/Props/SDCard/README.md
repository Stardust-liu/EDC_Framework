# Low-poly SD card — Blender source only

Native scene: `SDCard_LowPoly.blend`, compatible with the installed Blender 2.92.
Reference silhouette and dimensions: 24 × 32 × 2.1 mm. The front label is an original simplified design.

## Modelling decisions

- Metres internally; Metric scene, unit scale 1.0, millimetres displayed.
- Root at the card centre; Blender +Z is the label-facing normal and +Y is insertion.
- Four editable meshes: body, label, nine joined gold contacts, independent write-protect slider.
- Slider origin is local to the slider; unlocked Y = 0.00595 m, locked Y = 0.00295 m.
- Rotation and scale baked into the mesh. Real geometric bevels and weighted normals.
- UVs on each mesh. The 1024 × 1280 sRGB label image is packed into the blend.
- Presentation camera, lights and floor are isolated in `STUDIO_PreviewOnly`.
- `model_check.json` records final geometry counts, dimensions, transforms and closed-edge checks.

The scene is outside Unity's `Assets` directory so it does not trigger Unity's automatic Blender conversion. No FBX, GLB, Unity material, prefab or scene is exported or modified.

## Rebuild

Run `make_label.ps1`, then run Blender in background mode with `--python build_sd_card.py`.
The builder creates the native scene and two preview renders.

## Official guidance consulted

- [Unity: Preparing Assets for Unity](https://docs.unity3d.com/es/current/Manual/BestPracticeMakingBelievableVisuals1.html): metre-based scale and explicit size verification.
- [Unity: Art Asset best practice guide](https://docs.unity3d.com/Manual/HOWTO-ArtAssetBestPracticeGuide.html): meaningful pivots, transforms, geometry and naming.
- [Blender: Apply transforms](https://docs.blender.org/manual/en/3.3/scene_layout/object/editing/apply.html): bake rotation and scale into geometry.

The polygon budget and part separation are production choices for this prop, not mandatory Unity limits. Axis conversion and material import will be verified separately if export is requested later.
