# Unbranded low-poly telephoto zoom lens

Open **`ZoomLens_LowPoly_v3.blend`** in Blender 2.92 or newer. This adds three independent sliding switches and retains the corrected front-extension mechanism. Earlier native files, including v2, are retained; no Unity export has been created.

## Sliding switches (v3)

The three former push-button shapes are replaced by recessed horizontal slots and narrow ivory paddles with three modeled grip channels. Each paddle is a separate mesh; the fixed bezel and recessed slot floors form `Lens_SwitchHousing`.

Select `Switch_Upper_CTRL`, `Switch_Middle_CTRL` or `Switch_Lower_CTRL`, then adjust **Object Properties > Custom Properties > position** from **0 (left)** to **1 (right)**. Each `Lens_Switch_Upper/Middle/Lower` paddle travels **6 mm** along its local **Y** axis, from **-0.003 m** to **+0.003 m**, with no inward pressing motion. The three controls are independent of one another and of zoom. Their default positions are left/right/left. `detents` records endpoint positions for later game logic; snap feedback is not implemented here.

`Preview_v3_Switches.png` shows the closeup; `Preview_v3_Lens.png` shows the whole lens. `Switches_Preview_v3.mp4` shows independent sliding, including intermediate positions. The native file retains the existing zoom timeline and exposes the switches through custom properties; the switch video animation is not baked into that file.

`switch_model_check.json` records **10 meshes / 9,292 triangles**, closed mesh surfaces, unit scales and UVs. `slider_reopen_check.json` verifies independent continuous/clamped switch travel, unchanged zoom behavior and decoding of the saved preview. Blender drivers preview the motion; later Unity control should drive each paddle transform along the same axis.

`rebuild_slider_switches.py` loads the saved v2 and surgically replaces only the original plate/button mesh islands, preserving the other saved geometry. It saves a separate v3. Run `make_switch_preview.py`, then `check_slider_lens.py` in Blender background mode to regenerate and verify the slider preview.

## Look and dimensions

Rounded, low-poly ivory housing, charcoal rubber, a green accent shared with the SD card, and simplified coated front glass. No manufacturer logo or product-family branding appears on the model. Generic focal length and aperture markings are retained.

- Collapsed envelope: diameter **83.5 mm**, length **119 mm**.
- Extended length: **174 mm**. The **55 mm stroke is an adjustable game-design choice**, not a claim about the reference product's measured extension.
- Metre-based geometry; unit object scales. Root origin is the rear mounting plane.
- Blender local **+Z** is the optical and extension axis. Unity axis conversion remains a later export step.
- Decals use a packed **2048 × 1024 sRGB** atlas; no floating font objects or add-ons are needed.

## Continuous zoom

Scrub frames **1–101** to inspect the full motion. `Zoom_CTRL.zoom` is the single normalized input. Its preview action is linear; remove or mute that action to edit the custom property freely without timeline evaluation restoring it.

`Zoom_Preview_v2.mp4` is a four-second motion preview. `Preview_v2_70mm.png`, `Preview_v2_135mm.png` and `Preview_v2_200mm.png` show three poses at the same presentation scale.

| Target | Mapping from `zoom` in [0,1] |
|---|---|
| Focal length | `70 + 130 * zoom` mm |
| `Lens_ZoomRing` local Z rotation | `-100 * zoom` degrees |
| `FrontBarrel_SLIDE` local Z position | `0.055 * zoom` metres |
| Front optic extension relative to the body | `0.055 * zoom` metres |
| `Lens_FrontHousing` (focus ring, front outer collar and accent) | Fixed to `Lens_ROOT`; no axial movement |

The **70 / 100 / 135 / 200** numbers are printed around the rotating zoom ring and move past the fixed green index. Both rubber rings, the ivory front outer collar and the green accent keep the same axial position throughout zoom. A narrower **white inner barrel emerges from the very front of that fixed collar**. Only that inner barrel, the small black filter rim and the front glass translate together on `FrontBarrel_SLIDE`. No expanding gap is created between the two rubber rings.

Blender drivers demonstrate the mechanism; they are **not Unity runtime scripts** and should not be assumed to transfer through an exporter. Later, Unity should map the mouse/touch gesture to the same normalized value and drive the zoom ring rotation and the single front slide transform directly. A continuously changing digital numerical display is not part of this mechanical printed-scale design.

## Organisation and checks

`MODEL_ZoomLens` contains the reusable meshes and mechanical pivots. `STUDIO_PreviewOnly` contains presentation camera, lights and floor. `model_check.json` records mesh counts, manifold checks, scales, dimensions and five sampled zoom states.

`reopen_check.json` verifies arbitrary values and reversal after reopening the saved blend and removing only its preview action. It also checks every vertex of the fixed front housing remains stationary while the front inner barrel, rim and glass move together. Keep the drivers when removing the action. The inner barrel has at least **0.35 mm radial clearance** and **8.5 mm axial overlap** within the fixed front collar at full extension.

Rebuild by running `make_decals.ps1`, followed by Blender background mode with `--python build_lens.py`.

## Sources

- [Reference dimensions and extending-barrel construction](https://global.canon/en/c-museum/product/rf501.html).
- [Blender drivers](https://docs.blender.org/manual/en/2.93/animation/drivers/index.html).
- [Unity: asset scale and units](https://docs.unity3d.com/es/current/Manual/BestPracticeMakingBelievableVisuals1.html).

The rotation angle, linear focal-length mapping, geometry budget and extension stroke are choices for this game's interaction prototype.
