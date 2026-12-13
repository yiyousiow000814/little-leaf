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

## Compiled packets

In the persistent configuration, set `little_leaf/render/compiled` to true
before creating the cafe to enable this experiment. Removing that setting
restores the previous backend. The selected configuration uses original
geometry where small differences in pixel coverage remain visible.

Grass and the three ordered contour layers keep source vertices. Each
layer selects an ordered subset of triangle indices. Projection changes
within a conservative camera envelope reuse the mesh. Outside the envelope
the index subset changes. Shader offsets are screen pixels, so the contour
margin uses the smallest scale valid for the envelope. This reduces
submission at a CPU and memory cost and retains original depth breaks.

Quiet character slots retain the command list under the same local visual
state and refresh contact errors independently. Moving shoes can use a
shared compiled outline only at their canonical axis, inside the viewport
at small scales. Detail, rotation, contact work and viewport boundaries
keep the original compatible paths. Static Basic tables and unchanged
tree and litter spans can replay. A changed layout, frame discontinuity,
hover, edit or presentation change can still force a visit.

## Compact character layers and decorative batches

With compiled rendering enabled, set `little_leaf/render/packets` to true
before creating the scene. Remove this last switch for the compiled control.
No project defaults change. The new path keeps boundary samples for opaque
body ellipses and eligible convex apparel panels while simplifying their
interiors. Clothing, species, pose, contact, tool and foreground decisions
remain separate. Unsupported shapes and shoe rotations retain prior commands.
Ground ranges retain CPU data for camera changes and release duplicate source
mesh storage. World depth traversal still runs.

Eligible litter marks share ordered triangle submissions. Hover, spills
and cleanup keep the existing game logic. Bubble dots keep their separate
hit circles and original antialiased boundaries in one ordered mesh.
Tests must exercise both batches in pressure and actual opaque layers in
both scenes. A zero batch count is expected in the ordinary timing window.

### Bundled geometry experiment

Add `little_leaf/render/bundled` only to an external packet build. Removing
that last setting restores the packet control. Neither path is selected by
default. See the [measured cost ledger](costs.md) for the acceptance limits.

* At resource creation the renderer uses the existing circle and artist,
  keeping contour topology, UV conventions and exact colour precision.
  Translucent world ellipses under a translated unit basis reuse ordered
  triangles. Radius changes rebuild projected joins from both axes. They
  no longer allocate a separate mesh per tree shadow. Other bases retain
  the existing scalable shader.
* At a layout or visual change the artist rebinds wall callbacks, indexes
  live item and guest rows, and records dry contours in world coordinates.
  Piece snapshots include the saved geometry. A changed piece, fold or
  unsupported contour takes the original artist path. Spills and cleanup
  hover use the original paint sequence. Shells reuse only verified local
  placements, with marks transformed separately in raster coordinates.
* Simulation remains responsible for tasks, reservations and contacts.
  Per-frame work still includes the exact depth comparator, projection,
  movement, pose and attachment placement. Grounded shoes compile from
  the original outline and accent commands using the actual axis. The
  same triangle packet supplies coverage to the presented picker. Unsupported
  rotations and scales retain the original compatible commands.
* Bundle counters in order are enabled, joined shoes, index hits and builds,
  dry packet hits and builds, shadow hits and builds, bubble shell hits,
  source piece builds and contour replays. These include setup. Use timed
  and replay receipts from the same source and assets. Positive counters
  alone establish neither pixel equivalence nor useful frame savings.

The optional exporter can set `LITTLE_LEAF_PACK_PAGES=1` when running
`compile_planes.gd` with sprite folders in a staged project containing
`sprite_pages.gd`. The existing packer preserves separate layer keys,
pivots and scales with transparent black padding. Pages load on demand.
The artist holds two warm pages plus any textures still owned by live
commands. Compressed bytes remain in the bundle. This mode is for resource
testing only. It is excluded from all three configurations below.

Reproduce from a full checkout with Godot 4.6.3 stable on PATH (or set
`GODOT_BIN`), Python 3.11+, NumPy and Pillow. From this directory run the
following in PowerShell with a fresh external output location. Keep the
native window focused throughout. Use the same device for every arm.

```powershell
$r = Join-Path $env:TEMP ("leaf-" + [guid]::NewGuid())
python build_backend.py "$r/assets"
if ($LASTEXITCODE) { throw "Asset generation failed" }
$assets = @("--planes","$r/assets/cafe_planes.bin","--steam","$r/assets/steam.bin")
$modes = @("WLM","packets_compiled_persistent_cast_planes_WLM","bundled_packets_compiled_persistent_cast_planes_WLM","WM","packets_compiled_persistent_cast_planes_WM","bundled_packets_compiled_persistent_cast_planes_WM")
$watch = @($modes | ForEach-Object { "watch_$_" })
$zoom = @($modes | ForEach-Object { "watch_zoom_$_" })
python stage.py "$r/first" @modes @watch @zoom @assets
if ($LASTEXITCODE) { throw "First pass failed" }
[array]::Reverse($modes)
python stage.py "$r/second" @modes @watch @assets
if ($LASTEXITCODE) { throw "Reverse pass failed" }
$source = (Get-Content "$r/first/stage/candidate.sha" -Raw).Trim()
python propose_pins.py "$r/first" "$r/second" --expected-source $source --out "$r/proposal.json"
python review_backend.py "$r/first" "$r/second" --contract "$r/proposal.json"
python test_backend_contract.py
python test_pages.py "$r/first/stage"
python test_live_packets.py "$r/live" "$r/assets"
python family_probe.py "$r/first/stage" "$r/families"
python trace_backend.py "$r/first/stage" "$r/trace"
python test_planes.py
```

The proposal is a local consistency check only. For independent review,
rebuild the expected source separately and verify the reference pictures,
hashes and run IDs before supplying the reviewed file to `--contract`.
Do not regenerate pins in response to a failure. The slot inventory in
`original_slots.json` records original WM and WLM observations per checkpoint
and camera. It includes the specific Windows device and requires separate
review when adding a new device. An unknown alpha query, extra or absent
slot, unexpected switch, fallback or different asset is a failure.

`family_probe.py` pauses an isolated copy at tick 122. It reports marginal
changes when disabling a group and requires restoration of total counters.
Each row contains primitive and draw call differences, the remaining totals
and six pre-to-post intervals in microseconds. This intervention changes
batch boundaries. Character subgroups overlap their parent. The state rows
count active shape commands, transitions in texture, material, shader and
method, then adjacent identical states in child order. They omit direct
canvas commands and do not measure driver state changes. Bounds classify
submitted triangles as wholly outside, inside or crossing the viewport,
then sum projected areas for the inside triangles. This is geometric
coverage before occlusion, not a fragment count. CPU rows give calls and
inclusive microseconds over 74 preceding intervals. Never use paused or
suppressed frames for gameplay timing.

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

## Optional live atlas comparison

Regenerate the 75-layer bundle from the pinned #573 producer using the original
20 and 28 shirt requests. Use a fresh directory per invocation.

```powershell
python build_backend.py "$r/export" --sprites
if ($LASTEXITCODE) { throw "Producer or digest mismatch" }
$loose = "$r/export/loose.bin"
$original = "$r/first/watch_packets_compiled_persistent_cast_planes_WM"
python probe_live_pages.py "$r/first/stage" $loose $original "$r/pages"
python probe_live_pages.py "$r/first/stage" $loose $original "$r/full" --pages 15
```

The four-page comparison keeps the register painter in both sprite arms.
The 15-page variant includes all twelve register states. The probe compares
actual texture use and moving-camera frames against loose layers and the
approved wall-only configuration. A packing match alone cannot pass. Inspect
`summary.json` for differences even when the command exits with a failure.
Do not pool these runs with gameplay timings.
