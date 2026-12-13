# Live cafe renderer selection

Draft #557, reference Main cbfe87b (includes #584, #587, #590 and #595). No replacement enabled in the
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

During service the candidate reuses dining depth rows and waiting poses,
invalidating on their live inputs. Workstation inputs are scoped to one
draw. The shared clip resolver selects a synchronized outfit and direction
when a matching clip exists. Current art still uses the retained pose path.
The revised pack includes blocked and impatient bubbles and 256 projected
rotations per dry litter kind. The nearest projected angle differs by at
most 0.704 degrees. World positions, depth and collision geometry stay
authoritative. Allow up to 64 Mi pixels in total with the existing 4096
page ceiling. Use the digest from the matching export for each run.

## Production texture path

The terrain installer from [#584](https://github.com/yiyousiow000814/little-leaf/pull/584)
is inactive on Main. Set `little_leaf/render/terrain_sha256` only for the matching
`res://terrain.bin`. The live foreground uses the wall and steam inputs below
plus `little_leaf/render/atlas_layers=true` and the SHA-256 of `res://traffic.bin`
in `little_leaf/render/traffic_sha256`. Clear the selection settings and restart
to roll back. No pack or enabled setting ships here.

The W importer keeps crops, local pivots and source density. It discards
recorded slots, movement and simulation. One resource owner decodes each page
once and retains the alpha plane for hit tests. Straight-alpha pages carry
edge RGB into transparent samples before linear filtering. Crops have two
texels of separation. Continuous terrain instead uses premultiplied pages and
samples the corresponding neighbour. High zoom uses the detailed dining and
pose sources. The narrower magnification filter applies to traffic, leaving
interactive cells on the same clipped bilinear kernel as the picker.

The native floor uses one isometric sprite with a texel per lot cell.
Nearest sampling keeps unowned land and removed finishes transparent. A
second page supplies grout colour and the original wood grain mask.
Derivatives keep line widths in screen pixels. The floor content key controls
replacement of both pages. Pan, zoom and unrelated model revisions leave
them alone. Non-native canvas modes report a scoped floor fallback.

The exporter covers the eight standard shirt colours across three species
and two torso orientations even when the pressure cast omits an outfit.
Fixed-length arm and leg strokes use single source crops. Variable reaches
retain their two end caps and a stretchable centre.

Table identity includes the live vase position, style and rotation. Meals stay
live. Register states select independent idle, paying and recent frames.
The pose solver still owns joints, contacts, gaze, reach and occlusion. The
part atlas supplies the head, torso, apparel, shoes and capped limbs. Unsupported
poses, equipment and spill states retain their scoped artwork.
World props use the live greenery mesh identity. The renderer never selects a
screen crop by recorded tick.

### Retained workstations

The foreground borrows static furniture cells and retains ordered slots by
station identity. Motion comes from the live artist clocks. The stove uses
24 heat phases, separate pot, lid, output and tinted steam sprites. The sink
clips dishes and hit coverage at the basin and keeps the front tap above the
wash. The beverage station selects 33 fill states plus a separate pour and
front cut. The 1.5-second puddle fade remains independent. Pose crops use
pages up to 4096 square and other detail crops up to 2048. Check device
limits before distributing a pack.

Run the pinned engine against a disposable imported project with traffic.bin
using --headless --script and the absolute path of each diagnostic in
tools/diagnostics. Run check_station_layers.gd, check_shared_frames.gd,
check_packed_ring.gd and asset_stage/check_frame_contract.gd. The station
probe exercises all four turns, moving effects, reuse and removal.

### Moon and Astra handoff

The optional `frames` dictionary in the plane pack uses format 1. Supply
`pages` with straight RGBA PNG bytes and named `cells`. Each cell gives a
pixel Rect2 region, local pixel Vector2 pivot, positive float pixels_per_unit
and optional local pixel anchors for reach and carry. Each asset gives an id,
positive integer version, Vector2i footprint and four direction dictionaries
in front positive, front negative, back positive and back negative facing
order. Each must include idle. All slots in a step share its positive float
duration. The clip clock is progress, seconds or stride. Each ordered layer
binds a unique slot to a cell. The body slot is mandatory. Use the reach plane
for the separate hand pass and foreground for the station front. An attached
part must supply the corresponding anchor.

Register the actor species and use its exact action key. Seated actions have
the prefix `seated/`. Append nonempty equipment in art_shirt, art_hat, art_tool,
payload and staff role order, e.g. `walking/art_shirt=linen/role=chef`. The
full-body path takes priority when the entire pose is covered. No bare-body
substitution. Validate the production bookshelf and stove exports with the
artist before assigning visual references. The offscreen test uses existing
atlas bytes solely for timing, transform and ownership assertions.

### Windows fixture

Use absolute paths and a fresh external scratch directory. The optional
service source is the original 75-layer loose pack from the existing
`build_backend.py --sprites` recipe. The exporter checks its digest.

```powershell
$lab = (Resolve-Path tools/diagnostics/asset_stage).Path
python "$lab/stage.py" $scratch Jbake watch_sheets_native_planes_WM sheets_native_planes_WM watch_zoom_sheets_native_planes_WM watch_pan_apron_sharp_JEi watch_WM --texture-pack --service-parts $loose --planes $bundle --steam $steam
python "$lab/check_texture_edges.py" "$scratch/watch_WM" "$scratch/watch_sheets_native_planes_WM"
python "$lab/check_texture_edges.py" "$scratch/watch_WM" "$scratch/watch_pan_apron_sharp_JEi"
python "$lab/test_geometry_budget.py"
& $env:GODOT_BIN --headless --path "$scratch/stage" --script "$lab/check_frame_contract.gd" --quit-after 20
& $env:GODOT_BIN --headless --path "$scratch/stage" --script "$lab/../check_packed_ring.gd" --quit-after 20
```

For service, also bake WLbake before WLM so the live terrain manifest includes
both layouts. Verify each replay twice on separate profiles. Use the reviewed
witness gate in [INTEGRITY.md](INTEGRITY.md). The earlier bundled comparisons
below remain historical controls.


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

## Reproduce the shoe and dining comparison

Use the [ledger](costs.md) revisions in separate clean checkouts. Set
`PYTHONUTF8=1` on Windows. Use the same complete wall and steam bytes from
`build_backend.py` for both arms. For each checkout run `stage.py` as above
with just the bundled WLM, WM and W104M modes in a fresh external directory.
Exclude these pilot launches. Check the staged `candidate.sha` suffixes
before reusing the imported stages. The common prefix is the full SOURCE
commit in stage.py. Main 79660b1f has the same pinned game tree.

* A `af26cc26114b93315143fb8a59760fda4cb385e859dfee08c8393ac595b53bdf`
* B `2de129b51bdbb2123c79453ccdabccc984e92444f043374f0abfeb9c618f5b44`

The B stage includes the checkout's illustrated_cafe.gd in the digest
because it now supplies the extracted static furniture dispatch. Both
original and bundled replays within B use that same script.

For each scene in order WLM, WM, W104M launch A B B A from the two imported
stages. Use fresh output and profile directories every time. For example,
in a disposable PowerShell session with absolute paths and no other engine:

```powershell
$prefix = "bundled_packets_compiled_persistent_cast_planes_"
foreach ($scene in "WLM","WM","W104M") {
  foreach ($pass in "A0","B1","B2","A3") {
    $project = Join-Path $r ($pass.Substring(0,1) + "/stage")
    $env:PERF_SCENE = $prefix + $scene
    $env:PERF_OUTPUT = Join-Path $r "$pass/$env:PERF_SCENE"
    $profilePath = Join-Path $env:PERF_OUTPUT "profile"
    New-Item -ItemType Directory -Path $profilePath -ErrorAction Stop | Out-Null
    foreach ($key in "HOME","APPDATA","LOCALAPPDATA","XDG_CONFIG_HOME","XDG_DATA_HOME","XDG_CACHE_HOME") {
      Set-Item -Path "Env:$key" -Value $profilePath
    }
    & $env:GODOT_BIN --path $project --resolution 1360x880 --fixed-fps 60 --disable-vsync --audio-driver Dummy
    if ($LASTEXITCODE) { throw "Launch failed" }
  }
}
```

Run the same timing order on Linux without W104M. Import separate copies
without .godot on Xvfb 1600×1000×24, LIBGL_ALWAYS_SOFTWARE=1,
GALLIUM_DRIVER=llvmpipe, LP_NUM_THREADS=2. Do not pool devices.
Check engine logs, `measure.timings`, `verify_frames.read`, asset and source
pins, unique nonces and `paired.signature` per scene. Use data columns
0/1/2 in microseconds and 5/6 for counters. Report midpoint median and
nearest ranks 285 and 297 of 300. Keep all launches, including slow ones.
For each Windows WLM and WM repeat the launch with watch_ on both builds.
Use watch_zoom_ on B and the corresponding original modes without the
bundled prefix for compare_live.py. Check each timing against its own two
visual launches with qualify and check bind against original_slots.json.
These local checks do not substitute for the independent contract.

The detailed nested probe uses [the handoff instrumentation](https://github.com/yiyousiow000814/little-leaf/pull/557#issuecomment-7666843305)
on disposable copies. Map asset_cafe spans by unchanged boundary lines
from A to B before inserting timers. The projected triangle, topology,
AA and copy ranges in B are 1612, 1620–1647, 1648–1680 and 1681 inclusive.
In staged illustrated_cafe subtract five from boundaries at or after A
line 1770. Check item.bind encloses the static and dynamic branches.
Use the bundled prefix for each launch, with A then B at 52 and 104,
B then A in service. Sum exclusive microseconds over the 150 samples
and divide by 150000. Count child.build calls separately. For the frozen
family probe, grass_ranges maps index stride to region tests and retained
index count at the live window. The 72-index control must match the artist.

For supplemental Windows process sampling repeat the service and pressure
launches separately in A B B A order using the GUI binary paired with
the console build. Record wall time, first thread ID and cumulative user
and system seconds from psutil.Process.threads(), plus memory_info().private,
sleeping 6 ms between polls. Use the nearest observations to the last two
supervision phase timestamps. Require a stable thread ID across the window.
Report endpoint uncertainty and keep all these launches out of the primary pool.

For software visual isolation, compare watch_WM and watch_WLM with the
corresponding bundled watches on each revision separately. Do not use
Windows pins on Linux. In a disposable B copy only, set candidate.sha to
diagnostic-only/artist-shadow, bypass the call to _shadow in ellipse and
rerun both visual modes. In a second visual copy add 130 to the PNG offsets
in supervision.gd sample() for both renderers. This adds tick 178 without
changing the FPS mask or hash comparison. Compare the complete hash sequence
also against the packets control. Never pool modified copies or use them as
references. The C correction uses the original ellipse and footwear paths on llvmpipe
only. The stage suffix is
`59e9c8023daa5a7f0e622460962e96e379fcd3cf309c0dcf801730e8e957a115`.
Repeat the software launches in B C C B order. Confirm zero joined shoes,
compiled shoes and projected shadow hits and builds in the C receipts.
Keep Windows admission unchanged. Compare the new software visual arms
to their own original without changing the mask. C adds four lines above
the asset_cafe spans listed for B. Verify mapped boundaries before tracing.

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

Before drawing, the exporter checks unchanged catalog order, pivot, scale,
integer bounds and exact RGBA including two transparent black border texels
on every side of each decoded crop. This is a CPU-side packing check.
The four-page comparison keeps the register painter in both sprite arms.
The 15-page variant includes all twelve register states. The probe compares
actual texture use and moving-camera frames against loose layers and the
approved wall-only configuration. A packing match alone cannot pass. Inspect
`summary.json` for differences even when the command exits with a failure.
Do not pool these runs with gameplay timings.

## Installed layers and committed routes

On supported routed or unrouted live texture scenes, the foreground owns
installed fixed rows, independent moving layers and changed dining poses.
A layout revision compares committed records by ID. Picking before the
presentation tick resolves against the current revision. Shell changes,
renderer transitions and replacement materials can reinstall the world.
See costs.md for known limits. The existing original path remains available.

Routing is independently opt-in via little_leaf/navigation/precomputed
before constructing the model. Omit it to roll back. No route table is saved.
The live service and worker sweep share one snapshot. The controller never
opens that scope in decoration mode. Notifications suspend the snapshot
around synchronous listeners. A deep equality guard on committed inputs
handles direct mutations at scope entry. Only changed walkability, walls
or ownership rebuild the graph. Workfaces refresh separately. Assignment
and contact arbitration stay live, including shared stations and checkout.
Legacy searches remain available outside the scope, for dynamic exclusions
and for the default profile.
