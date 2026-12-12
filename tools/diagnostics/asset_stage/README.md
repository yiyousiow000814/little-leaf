# Finished artwork experiment for #528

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

## Moving camera and live layers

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
