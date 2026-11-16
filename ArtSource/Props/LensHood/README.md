# Low-poly petal lens hood

Open **LensHood_WithLens.blend** to inspect the hood fitted to the saved, user-edited `ZoomLens_LowPoly_v3.blend`. Open **LensHood_LowPoly.blend** for the independent prop. The source lens file is retained unchanged. Blender 2.92 or newer; native files only, no Unity export.

The hood uses four rounded petals (two longer and two shorter), a shallow flared charcoal shell, a dark matte interior, a rounded lip, a simple grip band, three integrated inner mounting ramps and a small green alignment stroke. It shares the lens/SD-card palette and has no manufacturer branding. The simplified fitting is for a game prop, not manufacturing.

The hood is approximately **100 mm** across and **47 mm** tall, with a **1.9 mm** main wall. It has **2,444 triangles** across two meshes. These dimensions are chosen to fit the existing game lens in both orientations.

## Asset and attachment

- `MODEL_LensHood` contains the complete removable prop: `Hood_ROOT`, `Hood_Shell` and `Hood_AlignmentMark`.
- Geometry is in metres, with unit scales, outward normals, UVs and closed surfaces. There are no external textures or add-ons required for the hood.
- `Hood_ROOT` is at the mating plane; local **+Z** points forward along the optical axis. Move the root to attach/detach the whole hood.
- The combined file places `HoodMount_SOCKET` on `FrontBarrel_SLIDE`, at local Z **0.119 m**. The attached hood follows the moving front optic through the full **55 mm** zoom stroke.
- In the combined file select `Hood_CTRL`. **Custom Properties > mount** previews a **10 mm** axial lift and a **30-degree** twist from 0 (lifted/unlocked) to 1 (seated). It is a short fitting preview, not a free pickup animation.
- **reversed** toggles between forward use and a **180-degree** reverse-storage pose. This is a pose switch, not an animated flip through the lens.
- The independent file has no driver or parent dependency on the lens. It retains the same local attachment pivot.

Blender drivers demonstrate fitting only. Later Unity interaction can drive the same root transform and attach it to the corresponding moving socket; Blender drivers are not runtime game code. Axis conversion remains an export step.

## Previews and checks

- `Preview_Hood_Standalone.png`: independent hood.
- `Preview_Hood_Mounted.png`: forward mounted, collapsed lens.
- `Preview_Hood_ZoomExtended.png`: forward mounted, fully extended lens.
- `Preview_Hood_Reversed.png`: reversed for storage.
- `hood_check.json`: source-file checksum, geometry statistics, UV/normal/closed-surface checks and triangle-surface intersection checks against the saved lens at three zoom values in both mounting orientations.
- `saved_file_check.json`: checks after reopening both native files, including the independent pivot, attachment drivers, user-edited front rim and unchanged source lens. Regenerate with `verify_saved_hood.py`.

Run `build_hood.py` through Blender background mode to regenerate both native files and previews. It reads the saved v3 lens and writes only the new hood files. This rebuild replaces the hood outputs, so preserve any subsequent manual hood edits separately first.
