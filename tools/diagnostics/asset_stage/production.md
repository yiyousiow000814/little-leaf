# Live cafe renderer selection

Draft #557, reference Main a7e3fc28 (#567). No replacement enabled in the
project. A disposable build may set `little_leaf/render/planes_sha256` to the
digest of a compiled `res://cafe_planes.bin` before the main scene starts.
Omit the setting to revert. Keep `res://steam.bin` alongside the bundle.
Missing or mismatched files leave the original artist in charge.

The live cafe subclass uses the production model, animation, input and painter
slots. At a layout change it matches walls and openings together. Preview,
edits, unsupported layouts, different depth cuts and translucent walls use the
original painter. A shared point table is projected on a camera change. Depth
and tie order come from live gameplay. Each slot submits its consecutive solid
faces together, preserving the original UVs on textured faces. There is no
overlap apron. Door furniture, entrance mat and threshold keep their original
slots. The two steam ribbons use the artist's arrays with live transforms,
release times and tint.

## Reproduce on a disposable profile

Use the original wall export from #567 and #566 steam arrays. Run the compiler
with the same Godot as the project, against an imported disposable copy.
Supply absolute paths. Keep generated assets and captures outside Git.

```powershell
$lab = (Resolve-Path tools/diagnostics/asset_stage).Path
& $env:GODOT_BIN --headless --path $game --script "$lab/compile_planes.gd" -- $walls $steam $bundle
python "$lab/stage.py" $scratch GLZ planes_GLZ GZ planes_GZ W104Z planes_W104Z WLM planes_WLM WM planes_WM --planes $bundle --steam $steam
& $env:GODOT_BIN --headless --path "$scratch/stage" --script "$lab/check_planes.gd"
python "$lab/test_planes.py"
```

Append the service parts directory and the additional shirt directory to the
compiler arguments for the separate sprite comparison. Use a fresh output
and stage. This pack can replace three-quarter shirts, aprons, staff rings and
registers along with waiter straps, cases and moving tablets. The live solver
owns hand placement. It changes pixels and is withheld. Do not substitute its performance
or its appearance for the wall pack. Only requested textures become resident.
The maximum admitted decoded area is 30 million texels per artist. Unchanged
slot contents may keep references until the artist is freed.

Use [benchmark admission](INTEGRITY.md) for every device. Timed native-artist
frames check a changing generation, scene visibility and a rotating submitted
slot. The wall variant also checks all 84 submissions and absence of fallback
in these fixtures. These signals cannot establish correct pixels in a timed
frame. Keep full replays and the eight fault and ten receipt controls separate.

## Live character candidate

In an isolated playable copy with the verified wall and steam bundle above,
add this second project setting before loading the normal main scene.

```ini
[little_leaf]
render/planes_sha256="7808948f6d94e98008e84e2b223dc2a54de2f754ade9670b3ac038bcd4b51164"
render/live_cast=true
```

Remove `render/live_cast` to revert just the cast and atlas retention changes.
Remove both settings to return to Main. Never use a player profile for QA.
The original model drives the live scene. No scripted poses, second viewport
or prototype scene run alongside it. The shared head, moving and furniture
atlases come from the game. This configuration does not load the 75-crop
alternative. That pack still changes the original edge sampling.

The character callback dispatches once per changed appearance. The rig uses
model ID, staff status and separate street/body/reach namespaces. Its state
expires after inactivity on a 60-draw sweep. The native painter slot still
owns the commands, pick order and contacts. A rig may reuse a shoe only on
the immediately following revision in the same slot with unchanged raster
basis, facing, axis and local command range. Color-specific joint meshes
are shared across rigs with a radius check. Zoom still selects the original
inspection detail beyond atlas coverage. Basic chair seats and backs keep
their own atlas keys including the effective dining turn.

Stock locomotion, seated waiting, sweeping, mopping, chef cooking with split
reach and selected carrying states use the new path. Other actions retain a
single original callback. Examples include payment, eating, washing, custom
appearance, pickup contact, wiping and active tablet gestures. Shared limb
caps, scalable torsos and apparel remain geometry where substituting raster
crops changes the result. Unchanged calls to the original wall, station and
street coordinators still have CPU cost.

For both `WM` and `WLM`, stage the bare mode and `cast_planes_` mode, plus
`watch_` and `watch_zoom_` versions of both. Use the same bundle, project,
device and presentation settings throughout. Run `compare_live.py` on each
original and candidate watch pair. Replay-only samples compare six local
alpha queries per visible character slot and contact hashes without transient
node IDs. The cast receipt records callback count, original fallback count,
shoe reuse, live rig count, fallback actions, shared cap hits, retained seat
or back slots and witnessed frames. Counts before the last field include
setup. The last field requires a current rig submission on each measured
frame in these moving-camera fixtures. Neither these probes nor matched
films prove pointer release or the absence of timed-only defects.

## Persistent backend review

In an isolated game with the wall and steam files above, set both
`little_leaf/render/live_cast` and `little_leaf/render/persistent` to true
before starting the scene. Removing only the second setting returns to Live
Cast. No exported setting selects either path by default.

Resident character nodes follow role, ID and reach layer. Separate furniture
parts and rings keep their own identities. Anonymous painter slots remain
available for duplicate or unidentified entries and edit previews. Stale
residents are checked every 60 presentation frames after a 60-frame grace
period. The displayed tree still drives picking. Interior limb endpoints
share two-instance meshes, with individual cap commands near viewport edges
to preserve the original culling and antialiasing. Ground packets preserve
the original contiguous index order and change visibility on camera changes.
The game still computes depth, visits the world and draws unsupported details
through the original artist. This does not provide a complete sprite renderer.

Reproduce from a full checkout with Godot 4.6.3 stable on PATH (or set
`GODOT_BIN`), Python 3.11+, NumPy and Pillow. From this directory run the
following in PowerShell with a fresh external output location. Keep the
native window focused throughout. Use the same device for every arm.

```powershell
$r = Join-Path $env:TEMP ("leaf-" + [guid]::NewGuid())
python build_backend.py "$r/assets"
if ($LASTEXITCODE) { throw "Asset generation failed" }
$assets = @("--planes","$r/assets/cafe_planes.bin","--steam","$r/assets/steam.bin")
$modes = @("WLM","cast_planes_WLM","persistent_cast_planes_WLM","WM","cast_planes_WM","persistent_cast_planes_WM")
$watch = @($modes | ForEach-Object { "watch_$_" })
$zoom = @($modes | ForEach-Object { "watch_zoom_$_" })
python stage.py "$r/first" @modes @watch @zoom @assets
if ($LASTEXITCODE) { throw "First pass failed" }
[array]::Reverse($modes)
python stage.py "$r/second" @modes @watch @assets
if ($LASTEXITCODE) { throw "Reverse pass failed" }
python review_backend.py "$r/first" "$r/second"
python trace_backend.py "$r/first/stage" "$r/trace"
python test_planes.py
```

The trace uses a copy and labels all runs diagnostic. Each cost triple is
calls, inclusive milliseconds and self milliseconds averaged over 150 frames.
Self subtracts only other timed scopes nested in the call. Character painting
uses `_paint_native_character` on Main and `present` on both alternatives.
`character` measures preparation separately. Child counts cover construction
inside `_child_at_cursor`, excluding other allocations. The two timing arms
per renderer use raw post-draw intervals. Replays compare every full frame
after masking the FPS label, plus three checkpoint images, alpha and contact
samples. The review script checks internal consistency only. Follow
[benchmark admission](INTEGRITY.md) separately for the fault controls and the
independently reviewed reference. Neither replay consistency nor the guards
can establish that every pixel of a timed run was correct.
