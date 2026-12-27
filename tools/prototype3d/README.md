# Little Leaf shared Godot 3D preview

This is a desktop review of one preset in an isolated checkout. It does not replace the default game. Use Godot 4.6.3 with Compatibility rendering. Import the game once before running the preview in a clean checkout. Use preview.ps1 with Python 3 and Git on PATH. The launcher applies cafe-stage.patch to a temporary copy of the imported café, then discards that copy on exit. The production renderer stays unchanged. Set GODOT4 to the console executable or pass -Godot.

```powershell
& $env:GODOT4 --headless --path game --import
./tools/prototype3d/preview.ps1
./tools/prototype3d/preview.ps1 -Mode Original
./tools/prototype3d/preview.ps1 -Mode Record
./tools/prototype3d/preview.ps1 -Mode Tour
./tools/prototype3d/preview.ps1 -Mode Baseline
./tools/prototype3d/preview.ps1 -Mode Benchmark
```

Preview and Original play one service at a nominal 30 Hz. In Preview use Q/E to orbit, W/S to zoom and R to reset. The camera cuts away the wall facing it. Camera motion is for inspection only. Gameplay input, rearrangement and picking are outside this preview. Keep the window at 1280 x 800. All modes use a disposable profile and skip music, intro and file saves. Record stores every rendered frame. Tour records short arcs from a continuous run. The two timing modes disable frame capture and run the same 1/30 s simulation steps as fast as possible.

The runner seeds the real café model with 7431. One visitor starts in the exterior lane. Further arrivals are held until the first wash cycle completes. Compare the resulting service.csv files byte for byte. Each row contains the simulation step, visitor phase and X/Z, followed by role, action and X/Z for each employee. This does not prove identical poses, shading, clipping or input behavior.

## Source and scope

The default UI and service code remain in Godot. The original live cast samples the same bones and clips. A single world camera renders the rigs, rigid props, shell and furniture. Individual actor render targets are disabled in this mode. The guest and server use the same table and the waiter picks up the same cloche node rendered on the stove. Art-directed page and checkout effects use the original fixed-view canvas at the reference angle. They are suppressed on alternate cameras. The outdoor setting is a static stand-in. This preview has no street simulation, construction editor or multi-table prop management. Do not treat timings as a whole-game benchmark.

### Service review

Run from the checkout root with three fresh output directories.

```powershell
./tools/prototype3d/preview.ps1 -Mode Record -RecordOriginal
./tools/prototype3d/preview.ps1 -Mode Record
./tools/prototype3d/preview.ps1 -Mode Record -ServiceDetails
python tools/prototype3d/check_service.py QA3D/Record-Original QA3D/Record QA3D/Record-Details
```

The detail camera saves the water station (2010-2189), delivery (2220-2339), cup recall and pickup (3230-3289) and washing (3405-4079). All intermediate poses are evaluated. Keep the entire sequence for timing review. Inspect overlap in both camera views. Matching simulation traces alone cannot detect a missing prop.

The glass lift and fill use the shipped 16 lift frames and 119 intermediate Pour poses. The tray carries the actual Blender glass. Cup recall uses the original Honey-Spiral animation in CupRecall.png and the same frame selection as the original renderer. The water stream, spray, foam, ground mess and tray sparkle reuse Godot drawing routines through service_art.gd. These effects use camera-facing artwork or projected ground geometry in the shared depth buffer. They are not simulations of fluids. Floor contact shadows use the 33 Blender placements and the existing soft shader. convert.py writes motion.json beside furniture.bin and validates its layout.

### Cooking review

Run the same preset from the employee walk-in through the first pickup. Each recording covers 1,890 simulation steps at 30 Hz. Compare the service traces before encoding.

```powershell
./tools/prototype3d/preview.ps1 -Mode Record -Cooking -RecordOriginal
./tools/prototype3d/preview.ps1 -Mode Record -Cooking
./tools/prototype3d/preview.ps1 -Mode Record -InspectStove
Get-FileHash QA3D/Record-Original-Cook/service.csv, QA3D/Record-Cook/service.csv, QA3D/Record-Orbit/service.csv
```

The original gameplay work tile and shared hat outline define the floor insert. The prototype uses the first default stove. The cooker, handle, pan, lid and 12 pairs of gas jets are solid geometry. The front material samples the original bake at the authored camera angle and fades to the mesh palette during orbit. Steam uses transparent passes facing the camera. The original completion event drives the seven pairs of front and rear steam cells from Covered-Rim, with the same 0.42 second dish landing. Check the grip near 23 s, the final vent and closure at 58-59 s, then the pickup at 61 s.

### Furniture audit

The service preset uses the following editable project models directly. Exporting reads the evaluated geometry including curves and corner normals. The display palette approximates the fixed studio light with vertex colours. It does not reproduce the whole Cycles material graph.

| In game | Blender file | Use |
| --- | --- | --- |
| Basic oak table, chair, plant and lamp | Oak | Include hidden authored groups, retain floor contact positions, sizes and opacity |
| Bookshelf | Leaf-Bookcase | Reuse shelves and books |
| Cooker, handle, pan and lid | Little-Leaf-Simmer | Rest geometry at frame 5. Export 26 vent poses, 43 flame samples and 24 closing samples using the original Stove B recipe |
| Water station | Aligned/Water | Keep switch and lift separate |
| Sink | Aligned/Sink | Recessed basin, drain, curved tap, real depth |
| Glass, liquid and jet | Soft/Glass and Soft/Pour | Fill and lift on the original service clock |
| Tray | NativeIso | Tray with rolled rim by parent, plus the original live cast glints |
| Covered meal, clean plate and dirty plate | Dish-T1-B | Split the existing lathe at its part boundary. Reuse porcelain at the hand span of the original empty plate |
| Retro set and record player | MintHD, CoralHD and Little-Leaf-Vinyl | Optional display with a separate spindle and 36 leaf poses. The label follows the game music player, so it stays still during silent recording. Use -Showroom to substitute the second setting and display the cabinet beside the bookcase |

The game catalogue also has a set wrapper, individual hidden items and a retired bench set. Cottage and Refined use dining_style_art.gd. The divider and bench use illustrated_furniture.gd. No matching editable model was found for those items. They are not in this service preset. The Daybook counter and bell retain the earlier 3D adaptation because the editable source matching the shipped frame pack was not located. Food, stain meshes, cleaning tools and environment retain prior representations. The shared wash artwork drives the rinse and scrub passes. No replacement models were authored. The showcase does not imply that shopping, rotating or editing furniture works in this preview.

The calibrated programme uses 23 groups from 12 Blender sources and 7 retained groups from the earlier Cafe.llm export. See sources.json for input digests and frames. Rebuild from the checkout root with Blender 4.5.9 and Python with NumPy. Use the HD folder next to ServiceReview and the Retro HD source folder. Do not commit private archives or intermediate NPZ files.

```powershell
& $Blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python tools/prototype3d/export.py -- $HD $RetroHD QA3D/originals.npz
& $Blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python tools/prototype3d/simmer.py -- game/prototype3d/simmer.bin
python tools/prototype3d/convert.py $CafeLLM game/prototype3d/furniture.bin QA3D/originals.npz
./tools/prototype3d/preview.ps1 -Showroom
```

Verify source hashes and the service trace before using results. Check the glass handoff beside the cook, the tray swing, sink lip and drop, and plate clearance below the tap in both the fixed view and Tour. This review covers one scripted guest and the fixed default workstations. Multiple simultaneous orders and other layouts require separate integration.
