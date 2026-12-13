# Texture renderer for #528

Start with the [opt-in runtime](production.md), [measured costs](costs.md)
and [admission checks](INTEGRITY.md). Main includes inactive terrain via
#584. #557 owns live foreground integration. Compare the two renderers for
specific defects at ordinary and inspection scales. Preserve deterministic
same-configuration replay and require separate approval for new references.

## Historical artwork experiment

See [live cafe selection and verification](production.md) for the #567 integration.
Read [incident analysis, comparable timings and blockers](integration.md) and the
[mandatory gameplay admission checks](INTEGRITY.md) first. Use paired.py with
`--diagnostic` for cost studies or with `--witnesses MANIFEST` after independent
review. Never use a visual replay, setup, suppression or bake as a timing arm.

To compare the high-detail path in the same stage, set GODOT_BIN and run

```powershell
python tools/diagnostics/asset_stage/stage.py C:/temp/leaf-pressure Qbake Wbake Gbake WM QE WEk pan_GEi pan_GZ pan_GVi GEi GZ GVi
python tools/diagnostics/asset_stage/stage.py C:/temp/leaf-service QLbake WLbake GLbake WLM QLE WLEk pan_GLEi pan_GLZ pan_GLVi GLEi GLZ GLVi
python tools/diagnostics/asset_stage/stage.py C:/temp/leaf-walls W104bake W104Z W104Vk apron_W104Vk
```

For the last command, run `wall_checks.py W104Z W104Vk apron_W104Vk` from the output directory using the script path in this lab. The report measures the two flat wall interiors and flags off-platform pose mismatches.

Repeat in reverse measurement order with fresh directories. Use the same
binaries for both directions and retain their hashes. The first four runtime
arms pan. GEi and GLEi traverse the zoom range. V captures the corresponding
artist comparison with the HUD hidden. Z is the original visual control.
Use watch_ for full HUD replays. Stage creates a fresh output directory for
each scenario, so use separate fresh profiles and directories when launching
the same staged project twice for the reference and replay.

This lab is isolated from the game. Run it from a clean checkout of the pinned game tree with Godot 4.6.3 and a working Compatibility display. Choose a fresh output directory outside the repository. SyntheticMain disables startup save loading, music and player writes. Each arm gets its own profile. The stage command refuses a changed game tree or an existing directory. Never open these fixtures as player saves.

```powershell
python tools/diagnostics/asset_stage/stage.py C:/temp/leaf-lab --engine C:/path/to/godot_console.exe
python tools/diagnostics/asset_stage/stage.py C:/temp/leaf-small Sbake SV SM SE
python tools/diagnostics/asset_stage/stage.py C:/temp/leaf-scale bake D13 D26 D D104
python tools/diagnostics/asset_stage/stage.py C:/temp/leaf-live Lbake LV LM LE
python tools/diagnostics/asset_stage/stage.py C:/temp/leaf-contact Hbake HD
```

The last four invocations expect GODOT_BIN or godot on PATH. Each command creates an independent copy of game, imports its resources and writes a log per arm. The generated script takes actor admission, projected anchors, table and workstation targets and the pose calculation directly from the pinned original painter. Updating the game revision requires review of the extraction boundaries and comparison to original inputs. No generated art, evidence, PCK or machine paths belong in the production project.

| Arm | What runs |
| --- | --- |
| bake | Capture 198 pressure ticks with HUD hidden. Group non-actor painter slots by depth and tie. Draw each layer once, crop transparent margins and save textures. Paint body, clothes, tools, vehicle directions and other parts on offline pages and pack one shared sheet. Store typed motion rows separately in the same binary. |
| A | Empty fixture with a viewport and frame timing. |
| B | Layer sprites including a single frozen traffic sample. |
| C | B with 52 cyclic walking poses at fixture positions. Seated people also exercise a walk cycle. This is an artificial transform load. |
| D | Recorded action inputs drive the live pose solver, textured limbs, gestures, rings, traffic and depth interleaving. The natural sample includes sweeping, walking, ordering, idle and standby. |
| D13, D26, D104 | Prefixes and two translated copies of the same stream. The short prefixes are guest-heavy. This measures display load only. |
| E | Normal service updates, AI and UI with live actor inputs. Suppress the artist draw path, hide original CanvasItems and load only the texture section. No prerecorded character motion drives E. |
| M | Original world on the same simulation. No sprite stage. |
| V | E with HUD hidden, input comparison and screenshots. Never use its timings. |
| L prefix | Two tables with a 24-second fixed-step pre-roll, including 30 original world ticks immediately before branching. The simulation runs throughout. |
| S prefix | Two tables at opening, four staff. This short run cannot qualify a busy shift. |
| Hbake, HD | Separate artificial meal clock and rotated seating to exercise reaching over a table. HD includes capture and geometric assertions. Exclude its timings. |

For each bake, calibration.json records part pivots in source pixels, atlas regions, screen origins, layer depth and tie, item identifiers and the model’s actual occupied cells. Each mask entry is a byte offset, width and height into coverage.a8. Values preserve 0–255 coverage before texture sampling. A8 extent checks do not qualify presented picking. Some layers hold more than one visual and a mask never substitutes for a logical footprint.

## Current world and seam checks

See [migration and timing ledger](qualification.md) for the current decision. Stage pins Main 05d5ff2c (#564), the same game tree and production axes measured on aa9cdfeb, including its square dining calibration and atlas history. The lab exports only to a new scratch directory. It requires the commit object locally even on a branch based on earlier Main. It gets world axes from the master geometry contract and product behavior from the original game.

Run each line from the repository root with a unique writable destination. Do not run two engine processes together. Use a new directory to reverse the timing order. Bake, V, Z, HD, X and Y are excluded from performance samples.

~~~powershell
$stage = "tools/diagnostics/asset_stage/stage.py"
python $stage C:/temp/leaf-terrain Qbake Wbake QV WV WVp WVk WM QE WE WEp WEk
python $stage C:/temp/leaf-service QLbake WLbake WLVk WLM QLE WLE WLEp WLEk WLS WLR WLY WLX
python $stage C:/temp/leaf-scale-live W13bake W13Vk W13M W13Ek W26bake W26Vk W26M W26Ek W104bake W104Vk W104M W104Ek
python $stage C:/temp/leaf-learn WLbake WLLong --requests C:/temp/leaf-soak/WLLong/result.json
python $stage C:/temp/leaf-pan Fbake FV
python $stage C:/temp/leaf-soak WLbake WLLong
python $stage C:/temp/leaf-floor Gbake GZ GVi GEi
python $stage C:/temp/leaf-zoom Jbake JZ JV JVa JVp JVk JVh JVi JEi
python tools/diagnostics/asset_stage/compare.py C:/temp/leaf-zoom/JZ C:/temp/leaf-zoom/JVi
~~~

The last command needs Pillow and NumPy and intentionally exits 1 on any differing pixel. Compare native results to native references and Web results to Web references. No browser readback timing is eligible. Web returns PNG data under captures in the response to the local fixture server. Compare the 198 same-browser original and V trace digests. Desktop comparison failures remain in info even if browser-to-browser hashes agree. Every V capture is diagnostic and never changes the game’s input path.

- W uses Q's moving trace with full-envelope terrain. The terrain writer samples the original local artist offscreen. Its 256-pixel cores use neighbors for two texels of filtering at each edge. The land, street and actor roots share a projection. Other outer props can still be clipped. F sweeps both zoom limits with broad pan. J centers a real seated guest for maximum zoom. The 48, 122 and 197 samples are min, normal and max. Never pool the three paths.
- L keeps the two-table pre-roll. WLS and WLR drive the actual pause button on the original and experimental service arms. WLY and WLX issue matched model transactions with a post-window resale and repeated cancel test. WLLong consumes the short WLbake inventory for 3,600 measured ticks, sampling lifetime counts every 120 ticks. Missing later actions reject the run. The optional requests flag validates the missing part specifications from a completed rejected trace. A new offline bake draws them with the same production artist. Do not use a runtime fallback or accept a generic mapped prop as visually correct. This is not a balanced timing sample. Numbered W uses Independent's synthetic staff/customer counts and actual updates. D104 remains a duplicated recording.
- E runs the replacement adapter and live inputs. M uses the original game renderer. Z captures the original without HUD. V uses a motion reference and presented center probes. The suffix a converts the actor sheet to straight alpha. The suffix p blends premultiplied RGBA directly. The suffix k adds fixed-radius caps via NinePatchRect, with a corresponding inverse mapping for hit inspection. In J, h also swaps to independently drawn high-density actor assets above two screen pixels per art unit. The i arm adds separate local directional dining sprites in the original painter slots. These dense sheets are deliberately eager in the experiment. They require residency and transition qualification.
- G repeats J with a separate floor texture, screen-width edge strips in native MultiMeshes, and local dry litter assets tied to current ownership. It only covers the fully expanded fixture. Use separate directories for G and J. They both produce close-up detail bundles.
- paired.py compares two or more raw timing receipts on each side with --control and --trial. The sets must be independent, balanced, same host configuration and same camera and simulation endpoints. A zero adapter input count in the Main control means the adapter was absent.
- To inspect a Foundation report with the same game tree, run python tools/diagnostics/asset_stage/handoff.py REPORT.json NEW_MANIFEST.json with Pillow installed. It verifies the atlas hash, actual empty alpha, turns, ordered parts and slot references. A null command remains unobserved. This step grants no release permission.


## Earlier Q moving camera and live layers

See [the paired results and open gates](results.md).

Use an absolute path to the console executable or set GODOT_BIN. Run sequentially in fresh output directories. A full sort control needs its own directory.

~~~powershell
python tools/diagnostics/asset_stage/stage.py C:/temp/leaf-world Qbake QV QM QE
python tools/diagnostics/asset_stage/stage.py C:/temp/leaf-shift QLbake QLV QLM QLE QLY QLX
python tools/diagnostics/asset_stage/measure.py C:/temp/leaf-world/QM/result.json C:/temp/leaf-world/QE/result.json
$env:LEAF_FULL_SORT='1'
python tools/diagnostics/asset_stage/stage.py C:/temp/leaf-order bake V E
Remove-Item Env:LEAF_FULL_SORT
~~~

Q drives the same continuous pan and zoom through the production projection and camera constraints. Capture returns to the initial projection for the offline bake. A single world transform maps the isometric plane to the viewport. Base chunks have a 512-pixel core and up to two pixels of neighboring samples. The loaded extent is finite. A camera crossing its boundary fails the run. This still needs independent sources beyond the initial extent, expansion, zoom-out, zoom-dependent sampling and interior edits. Never use the fixture as an export for players.

Street and shelter pedestrians share the original appearance and motion helpers. Background splits leave space for vehicles, shelter layers, ground markers and ordered trees. Parked vehicles, room surfaces, fixtures, meals and ground effects can still be frozen. The static images come from the original renderer, with the associated sampling and compositing errors. A positive input match does not establish pixel parity.

QLY and QLX are original and candidate **capture-only** layout probes. They dispatch the same model operations against a synthetic wallet. One bookshelf turns through all four orientations, moves, enters Storage and is placed back. Committed furniture events update only the supplied IDs. The adapter reads the game's own part sequence, atlas regions and pivots. It rejects unsupported dynamic assemblies. It does not implement drag, undo, every catalog entry, shared wall edges or a production event bridge.

The normal incremental path keeps the active prefix of native siblings in depth order and retires inactive rigs. Position search walks crossed neighbors. Godot can still shift siblings on a move. The reference path sorts all entries and assigns z indices. LEAF_FULL_SORT=1 uses the original capture rank to break exact static ties. LEAF_FULL_SORT=legacy reproduces the unstable comparison. Plain Y sorting would discard the original lexical ties, split reaches and layer offsets. Approximate equality in the inherited comparator can be non-transitive, so passing a finite replay is insufficient to certify arbitrary ties.

V also checks a synthetic reorder and reverse query sequence. Pressure V compares precomputed litter commands with direct production paint hits on vertices and grid samples. The bounded store rebuilds on camera, shape, visibility or spill input changes. These are nomination tests only. Neither source A8 nor a successful nomination proves final displayed ownership or a certified release.

In V, pick_samples records visible head or foreground sample centers and the frontmost stage layer at the completed draw. The probe uses live transforms, source atlas regions and the production bilinear texture-hit helper. Compare coordinates and outcomes across both order paths. Opaque scenery can own a sampled pixel. Compound layers, clipped edges, transparent overlap, GUI and certified releases still need the production lifecycle.

Set LEAF_CHECK_ALPHA=1 only for a separate V run. It unpremultiplies transparent captures before linear filtering, using the furniture atlas conversion math and native edge repair. This tests the original RGBA data and keeps A8. It does not change the measured E pipeline. Revert by clearing the variable.

For attribution, set LEAF_ISOLATE to indoor, cars, rings or street and run bake Z V. Z captures the original renderer. V captures the replacement. The original fixed-camera V already contains baked pedestrians, so only Z can suppress those. Compare both against intact captures at identical ticks. Category intersections overlap. Never benchmark these captures. Clear the variable before timing.

## Reading a run

At 1360 × 880, seed 13017, the harness advances 48 warmup ticks and records 150 consecutive post-draw intervals. The engine uses 60 Hz fixed simulation steps and uncapped rendering. Use actual time from the monotonic clock. Completed FPS is 150 million divided by summed interval microseconds. Chrome measures engine frames, not physical monitor presents.

The data arrays in result.json contain interval, process-frame to pre-draw, pre-draw to post-draw, presentation and live row collection in microseconds. These are followed by engine draw calls, reported primitives, object delta since warmup, tracked static bytes and reported video bytes. Nested timers overlap. Object delta misses allocate/free churn. In info, inspect action counts, missing texture keys, comparisons, mismatches, rig identities and skipped unchanged poses. Any missing keys, errors, changes of focus, wrong counts or mismatched motion inputs invalidate qualification. Treat these tests as experimental bounds.

## Boundaries

The lab uses persistent Sprite2D children and an explicit transform hierarchy. It retains two possible layers per actor, including a separate reach. Static projection is tied to this layout, viewport and zoom. Camera continuity, zoom, exterior pedestrians, live world effects, furniture edits and alpha picking are not qualified. A baked frame can still contain frozen dynamic objects. Attachment transforms do not prove silhouettes, stroke coverage or tool grip. The fixed pool and captured wardrobe are fixture limits, never production capacity rules. There is no fallback into the old painter for an unknown asset.

Keep Main, the packed comparison and the underlay comparison separate. Replacing the game would require the existing Geometry QA, original RGBA comparisons, pose and presented alpha picking, historical save and lifecycle tests, device and memory qualification, and owner acceptance. This directory installs no renderer and alters no settings or prices.

The six presentation_us fields record camera driver, root projection, pose inputs, traffic, order bookkeeping and remaining rig work. Ordering includes sequence insertion and sort or native moves. Inactive retirement is charged to the rig. Other update time includes simulation, UI, deferred work and instrumentation. The gap is the remainder outside the two engine intervals. Engine primitives and object deltas cannot measure driver triangles or total allocation frequency.

## Original prototype decision record

At game tree fa37d18c, the two-run mean of complete pressure medians moved from 39.53 to 14.45 ms on Windows OpenGL, 47.85 to 14.95 ms in Chrome ANGLE and 76.75 to 27.45 ms on Linux llvmpipe with two raster workers. Prototype P95 values were 18.71, 18.65 and 33.04 ms. The 24-second two-table software check measured 39.44 to 15.68 ms median and 44.40 to 18.59 ms P95 in one pair. These measurements used the same game source and fixture logic before adding the extra contact/calibration tests. They are short screening runs, with incomplete dynamic coverage.

No platform qualified the 14.17 ms pressure target. Three matched pressure captures changed 5.38–6.18% of pixels despite matching 10,296 actor inputs. The separate rotated dining fixture checked 5,940 spoon endpoints within 0.001 screen pixel. Next evaluate an independently reversible ground layer, exact sampled alpha picking and fewer per-frame pose allocations. Do not replace the production painter on these results.
