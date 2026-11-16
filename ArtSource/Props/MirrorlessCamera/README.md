# Unbranded low-poly mirrorless camera

Latest: **MirrorlessCamera_LowPoly_v2.blend** is the independent camera and removable body cap. **Camera_WithLensAndHood_v2.blend** includes the user's saved lens and hood, fitted at a matching mount. The unnumbered earlier files are retained. Blender 2.92 native files only; no Unity export or project changes.

The shape follows the supplied front/rear/top references: a large rounded grip, trapezoidal viewfinder housing, open eyecup, metal lens mount, top dials, shutter, simplified rear buttons, hotshoe and two-axis flip screen. Manufacturer logos, EOS/RF lettering and tiny product labels are omitted. The charcoal/rubber/metal/green palette follows the existing props. Camera surfaces use plain materials; no camera texture files or add-ons are required.

The corrected camera and protective cap total **19 meshes / 10,104 triangles**. The cap accounts for 1,196 triangles and can be excluded when a lens is attached.

## Fitted battery hatch (v2)

The two broad rectangular hatch islands are replaced by a tapered, inset outline matching the grip. Every hatch/frame vertex stays inside the actual lowest grip outline, with at least **2.5 mm** clearance. `Camera_BatteryDoorRim` is a thin dark seat and `Camera_BatteryDoor` is a separate closed plate with a rear-edge pivot. This repair does not add an interior battery compartment or an opening animation.

`Preview_v2_BatteryDoor_Bottom.png` and `Preview_v2_BatteryDoor_Side.png` show the repair. `battery_door_check.json` records the source checksums, outline clearance and saved-file checks. The other meshes and their UVs are preserved. `repair_battery_door.py` migrates the earlier saved files to v2; `check_battery_door_saved.py` verifies those outputs. The base builder also uses the corrected shape from `battery_door_geometry.py` for subsequent rebuilds.

Reference proportions use the [R8 Mark II official dimensions](https://www.canon.com.cn/product/r8ii/spec.html) of **131.4 × 90 × 79.7 mm**. This is a stylized game prop with simplified geometry and a slightly projecting screen hinge, rather than an exact mechanical replica. The opening and rear sensor are modeled for viewing the body with its cap removed.

## Reusable parts

- `MODEL_CameraBody` contains the camera, mechanical pivots and controls.
- `MODEL_CameraCap` contains a separate rigid body cap, rooted at the same mating plane as the lens. Hide the collection to inspect the open mount. The cap is hidden in the combined file.
- `STUDIO_PreviewOnly` contains the camera, lights and floor used to render previews.
- `Camera_ROOT` is at the base-plane centre: Blender **+Y forward, +Z up, +X grip side**. The independent file has identity root transforms. Meshes use metre-based geometry, unit scales, UVs and closed surfaces.
- `LensMount_SOCKET` is at **(-0.009, 0.017, 0.0377) m**. Its local **+Z** points along camera **+Y**. The existing `Lens_ROOT` attaches here with zero local position/rotation and unit scale. The lens and hood keep their original internal hierarchy, including the user-edited front rim and all three sliding switches.
- `Camera_Display` has a separate material and UVs, so a later Unity screen/photo effect can replace its plain surface.
- `Camera_ModeDial`, `Camera_CommandDial`, `Camera_PowerLever`, `Camera_BackWheel`, `Camera_ShutterButton`, `Camera_RecordButton` and `Camera_LensRelease` remain separate meshes. The power lever and rear wheel have useful local origins but no custom-property preview driver yet.
- `Hotshoe_SOCKET` provides an optional accessory alignment point; no accessory is created.

## Blender interaction previews

Select **Camera_CTRL**, then edit **Object Properties > Custom Properties**:

| Input | Continuous preview |
|---|---|
| `screen_open` 0..1 | Side hinge rotates 0..175 degrees outward, around local Z |
| `screen_flip` 0..1 | Screen rotates 0..180 degrees around its local X axis |
| `mode_dial` 0..1 | Main dial rotates 0..330 degrees |
| `command_dial` 0..1 | Command dial rotates one turn |
| `shutter_press` 0..1 | Shutter moves 0.65 mm along its tilted press axis |

**Swing the screen open before flipping it.** The file provides the mechanical axes and continuous controls; it does not implement collision constraints or gesture logic. Closed screen, partially opened screen, fully opened screen, flipped open screen and closed reversed-screen endpoints are checked. Rotating the second axis while the screen is closed can pass through the body, as the preview inputs are independent.

The complete kit retains `Zoom_CTRL`, the three `Switch_*_CTRL` controls and `Hood_CTRL`. Frames 1–101 remain the original zoom preview. The combined file uses a six-degree presentation tilt, with the complete kit raised to the studio floor; this pose is not baked into the independent camera geometry.

All drivers are **Blender previews**, not Unity runtime code. Unity can later map gestures to the same transforms. Coordinate conversion and material import remain a later export step.

## Previews and verification

- `Preview_Camera_Front.png`: body with protective cap.
- `Preview_Camera_Mount.png`: cap removed, metal mount and inner sensor visible.
- `Preview_Camera_Back.png`: closed screen and rear controls.
- `Preview_Camera_ScreenOpen.png`: screen swung out and rotated for rear viewing.
- `Preview_Camera_CompleteKit.png`: mounted existing lens and hood.
- `Preview_Camera_ZoomExtended.png`: kit with fully extended lens.
- `camera_check.json`: geometry counts, closed-edge / positive-volume / unit-scale / UV checks, sampled screen positions and body/lens/hood intersection checks through zoom.
- `saved_file_check.json`: checks after reopening both delivered files, including control drivers, attachment axes and preservation of the source asset.

`build_camera.py` creates the camera, reads the existing `LensHood_WithLens.blend` to create the separate kit file, and renders previews. It does not overwrite either existing source prop. `verify_saved_camera.py` checks the saved files. Rebuilding replaces these new camera outputs, so preserve later manual camera edits separately first.
