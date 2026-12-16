# World presentation qualification · #528 and Draft #557

**Hold activation.** The original remains the only game renderer. The prototype improves several full-frame screens relative to Main. It fails exact visual comparison, complete gameplay, residency and 52-actor latency. The lower-cost Q control still wins on software. Do not substitute W timing for the more complete G or J shots.

## Reproduction boundary

The balanced series uses 634336a staged on Main aa9cdfeb. Main 05d5ff2c (#564) has identical game tree fdaa593e77479eb20d2b2a3730d995e3f8bc3268 and identical production geometry settings. Follow-up G, lifecycle and single-pass scaling tests use the same game and added diagnostics. The branch base predates both revisions. The staged archive is extracted from the pinned commit. Never use the branch's older game directory as control.

Godot 4.6.3 Compatibility, 1360 × 880, seed 13017, fixed 60 Hz simulation and uncapped post-draw intervals. 48 warm, 150 measured, forward then reverse for the balanced series. L has 1,440 service pre-roll steps. The pressure test expands all parcels, places 30 seats, seats 30 ordering guests with 22 staff, adds 12 messes and 64 cars and closes admission. The camera moves continuously. M is the same lab fixture with Main drawing. Q is the previous projection algorithm on the refreshed game. W adds world terrain, page packing and seated reuse. The p suffix uses premultiplied actor sprites. The k suffix also replaces whole-stroke stretching with fixed caps. Lacking suffix means the older actor blend, which visibly darkens edges. Never promote this control.

Each row pools two 150-frame runs. FPS is count divided by elapsed wall time. Late counts intervals over 14.17 ms. Draw is mean pre-draw to post-draw. Other graphics costs can occur during update. Zero input + rig on M means the adapter was absent. RSS is sampled process peak and mean of last positive samples across the pair. Chrome sums the process tree including shared pages and test bundles. These are short runs, not retained heap or physical display delivery. Windows uses RTX 3090 OpenGL. Chrome uses ANGLE D3D11 on that GPU with an enabled adapter and no focus events. Software is WSL X11 Mesa llvmpipe with two raster workers and GL counters, not a low-end device.

The fixed-view #504 and #553 records predate this source and camera. Their historical pressure medians were 26.22 ms Windows, 27.00 ms Chrome and 66.94 ms software for packed, and 72.98 ms software for underlay. They are rollback references only. No timing runs here exercise the held simulation changes from #562. Independent's earlier traced 18.036 ms Q mean included 5.481 ms staff and 1.923 ms other Main. Those nested values cannot be deducted from this run.

## Complete frames

| Host | Arm | Median ms | P95 | P99 | FPS | Late / 300 | Calls | Draw ms | Input + rig ms | Peak RSS MiB | Last RSS MiB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| win | WLM | 22.45 | 26.24 | 27.94 | 44.54 | 300 | 616.06 | 4.24 | 0.00 | 438.05 | 322.98 |
| win | QLE | 4.62 | 6.91 | 8.59 | 204.80 | 0 | 209.18 | 1.79 | 0.91 | 431.11 | 305.76 |
| win | WLE | 4.89 | 7.51 | 10.02 | 190.39 | 1 | 112.68 | 1.90 | 0.97 | 426.85 | 329.20 |
| win | WLEp | 4.21 | 6.84 | 7.62 | 217.25 | 0 | 112.68 | 1.68 | 0.88 | 427.17 | 325.62 |
| win | WLEk | 4.49 | 7.21 | 8.40 | 204.65 | 1 | 112.64 | 1.67 | 0.98 | 427.61 | 421.64 |
| win | WM | 70.85 | 82.06 | 89.20 | 14.03 | 300 | 3021.13 | 9.78 | 0.00 | 548.31 | 518.98 |
| win | QE | 16.72 | 20.46 | 23.07 | 59.42 | 276 | 666.79 | 3.04 | 4.19 | 430.46 | 290.69 |
| win | WE | 15.98 | 19.85 | 23.06 | 61.91 | 255 | 512.08 | 2.93 | 3.77 | 443.62 | 269.46 |
| win | WEp | 16.67 | 21.95 | 24.36 | 58.47 | 283 | 512.08 | 2.98 | 4.08 | 440.14 | 328.84 |
| win | WEk | 16.59 | 21.64 | 25.29 | 58.13 | 286 | 512.07 | 3.02 | 4.23 | 435.77 | 337.33 |
| web | WLM | 26.00 | 30.20 | 32.00 | 38.21 | 300 | 616.06 | 7.74 | 0.00 | 1559.54 | 1252.62 |
| web | QLE | 4.40 | 7.00 | 8.50 | 211.58 | 1 | 209.18 | 1.31 | 0.95 | 1564.88 | 1261.95 |
| web | WLE | 4.20 | 6.50 | 7.70 | 224.99 | 0 | 112.68 | 0.96 | 0.98 | 1608.98 | 1334.96 |
| web | WLEp | 3.90 | 6.40 | 7.20 | 240.56 | 0 | 112.68 | 0.86 | 0.96 | 1560.24 | 1320.53 |
| web | WLEk | 4.30 | 6.80 | 8.30 | 217.47 | 0 | 112.64 | 1.00 | 1.08 | 1558.21 | 1299.65 |
| web | WM | 82.40 | 98.70 | 102.60 | 11.99 | 300 | 3021.13 | 25.12 | 0.00 | 1612.45 | 1384.04 |
| web | QE | 16.70 | 20.30 | 23.20 | 58.70 | 298 | 666.79 | 3.15 | 4.18 | 1624.95 | 1512.11 |
| web | WE | 15.80 | 18.90 | 22.10 | 61.89 | 280 | 512.08 | 2.55 | 3.91 | 1658.25 | 1542.72 |
| web | WEp | 16.40 | 20.00 | 22.90 | 59.80 | 291 | 512.08 | 2.63 | 4.01 | 1630.17 | 1429.93 |
| web | WEk | 16.90 | 21.00 | 25.20 | 58.49 | 289 | 512.07 | 2.90 | 4.19 | 1632.04 | 1433.82 |
| sw | WLM | 46.59 | 53.93 | 60.73 | 21.13 | 300 | 616.06 | 29.80 | 0.00 | 708.39 | 670.92 |
| sw | QLE | 21.79 | 26.86 | 30.75 | 45.11 | 300 | 209.18 | 17.69 | 1.14 | 692.53 | 665.29 |
| sw | WLE | 27.56 | 31.63 | 34.96 | 35.89 | 300 | 112.68 | 23.16 | 1.19 | 751.31 | 668.38 |
| sw | WLEp | 27.13 | 31.73 | 34.68 | 36.21 | 300 | 112.68 | 23.01 | 1.18 | 751.38 | 681.73 |
| sw | WLEk | 27.69 | 33.01 | 38.32 | 35.89 | 300 | 112.64 | 23.22 | 1.26 | 751.34 | 737.74 |
| sw | WM | 105.82 | 126.60 | 139.36 | 9.27 | 300 | 3021.13 | 50.80 | 0.00 | 893.92 | 852.82 |
| sw | QE | 33.72 | 41.59 | 48.81 | 28.96 | 300 | 666.79 | 19.26 | 4.69 | 688.57 | 647.49 |
| sw | WE | 38.69 | 44.27 | 47.88 | 25.57 | 300 | 512.08 | 24.59 | 4.22 | 756.67 | 725.35 |
| sw | WEp | 39.06 | 46.84 | 53.25 | 25.12 | 300 | 512.08 | 24.96 | 4.34 | 756.64 | 669.59 |
| sw | WEk | 41.39 | 48.36 | 51.98 | 23.79 | 300 | 512.07 | 26.76 | 4.67 | 758.09 | 659.89 |

## Software submission

| Arm | GL draws | Triangles | Array vertices | Indices | Texture switches | Shader switches | Blend changes | Bytes supplied | Mapped bytes | Alloc calls | Requested bytes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| QE | 667.79 | 3193.81 | 110.00 | 9443.44 | 775.67 | 24.00 | 416.31 | 3158.24 | 122676.05 | 31057.49 | 22394057.64 |
| QLE | 210.18 | 1889.60 | 110.00 | 5530.80 | 443.23 | 24.00 | 67.45 | 3205.68 | 39206.40 | 5192.17 | 11453175.75 |
| WEk | 513.07 | 3242.85 | 110.00 | 9590.56 | 310.52 | 371.09 | 419.29 | 3110.80 | 125814.61 | 29335.79 | 34612251.74 |
| WLEk | 113.64 | 1911.48 | 110.00 | 5596.44 | 152.73 | 76.35 | 70.41 | 3205.68 | 40606.72 | 5220.15 | 8380364.19 |
| WLM | 617.06 | 204990.55 | 38510.40 | 556038.92 | 199.71 | 185.81 | 10.00 | 450903.01 | 867893.76 | 51734.34 | 87346854.81 |
| WM | 3022.13 | 454435.35 | 118200.80 | 1136658.68 | 798.75 | 1030.39 | 12.00 | 870535.55 | 2104917.15 | 144447.48 | 258991886.53 |

Mean milliseconds. Read the diagnostic rows separately from controls.

| Arm | Complete | Draw interval | Buffer | Explicit wait | Draw calls | Swap |
| --- | --- | --- | --- | --- | --- | --- |
| QE-barrier | 34.62 | 19.64 | 0.03 | 13.50 | 2.17 | 2.47 |
| QE | 34.54 | 19.26 | 12.83 | 0.00 | 2.34 | 2.55 |
| WEk-barrier | 41.30 | 26.55 | 0.02 | 19.78 | 2.98 | 2.38 |
| WEk | 42.04 | 26.76 | 19.47 | 0.00 | 3.28 | 2.53 |
| WEk-clear | 37.13 | 22.20 | 15.14 | 0.00 | 3.10 | 2.51 |
| WEk-discard | 18.81 | 5.08 | 0.22 | 0.00 | 2.52 | 1.15 |
| WEk-land | 38.15 | 23.62 | 16.86 | 0.00 | 2.93 | 2.45 |
| WEk-static | 32.86 | 17.88 | 11.14 | 0.00 | 2.81 | 2.52 |
| WEk-suppress | 17.24 | 3.12 | 1.02 | 0.00 | 0.00 | 0.98 |
| WLEk-barrier | 27.49 | 23.13 | 0.02 | 19.06 | 0.92 | 2.23 |
| WLEk | 27.87 | 23.22 | 18.67 | 0.00 | 1.07 | 2.42 |
| WLEk-discard | 5.79 | 2.19 | 0.17 | 0.00 | 0.61 | 0.70 |

### Interpretation

GL wall times overlap queued device work. At 52, introducing a finish before each buffer operation moves 19.47 ms of apparent upload time into 19.78 ms of explicit waiting, leaving 0.024 ms in buffer calls. The average frame remains 41.30 ms. The previous Q path moves 13.50 ms into the same barrier. Discarding rasterization keeps the draw stream but drops W pressure to 18.81 ms and W service to 5.79 ms. Suppressing actual GL draws drops pressure to 17.24 ms. Suppressing rasterization alone still misses the frame target. The software result does not predict physical-device speed.

Single interventions on WEk remove the colored backdrop (clear), terrain sprites (land) or scene cuts (static) in separate disposable copies. Their effects overlap. No shortened workload qualifies. A separate samples-passed query counted 5.45 million samples per pressure frame, about 4.56 viewport equivalents including offscreen passes. This is not an alpha-only overdraw count. No per-shader GPU time or precise transparent-fragment count was available. Blend and program changes are API counts. Requested allocation bytes include allocator traffic on the instrumented thread, not retained memory. Subsequent work should isolate the composite backdrop and static alpha area without trading away the Web or hardware image.

## Ranked costs

SW pressure from the same two repeats. Exclusive wall intervals in milliseconds, ordered by the WEk median. Before/after gives median and P95 for QE and WEk. A count of one for a bracket is one measured phase per frame, not a count of every nested call. The GL samples use the existing frame index +2 convention. Net draw remainder after the three intercepted GL scopes stayed nonnegative, while either adjacent shift produced negative samples. Complete raw intervals reconcile including the omitted frame gap and root projection. Neither waiting nor the complete draw interval is counted twice.

| Rank | Operation | Median ms | P95 ms | Calls/frame | Scaling | Before/after | Root cause | Next action |
|---|---|---|---|---|---|---|---|---|
| 1 | Buffer calls | 19.354 | 21.78 | 4.01 | uploads and queued work | 12.656 / 14.892 → 19.354 / 21.78 | Driver waits during buffer reuse | Test submission scheduling and covered area |
| 2 | Other update | 9.17 | 12.298 | 1 | simulation and UI | 9.125 / 12.134 → 9.17 / 12.298 | Includes service, callbacks and hidden renderer | Retest qualified Independent build |
| 3 | GL draw calls | 3.19 | 4.105 | 513.07 | batches | 2.193 / 2.967 → 3.19 / 4.105 | Atlas, blend and patch boundaries | Group compatible adjacent materials only |
| 4 | Actor inputs | 2.533 | 3.202 | 1 | admitted actors | 2.855 / 3.803 → 2.533 / 3.202 | Motion samples and repeated contact preparation | Pass resolved state once per actor |
| 5 | Swap | 2.406 | 3.268 | 1 | one present | 2.383 / 3.64 → 2.406 / 3.268 | Back buffer synchronization | Bound separately from buffer wall time |
| 6 | Rig application | 1.956 | 2.581 | 1 | visible articulated parts | 1.619 / 2.116 → 1.956 / 2.581 | Segment placement and cap margins | Measure stable joint updates |
| 7 | Other render interval | 1.423 | 1.866 | 1 | visible items and covered area | 1.464 / 2.086 → 1.423 / 1.866 | Remaining engine, maps and driver | Trace engine boundaries separately |
| 8 | Camera | 0.625 | 0.757 | 1 | one projection update | 0.623 / 0.755 → 0.625 / 0.757 | Real projection and clamping | Share projection across layers |
| 9 | Ordering | 0.213 | 0.375 | 1 | entries and crossings | 0.201 / 0.354 → 0.213 / 0.375 | Native sibling movement | Validate further crossing patterns |
| 10 | Vehicles | 0.127 | 0.181 | 1 | 64 cars | 0.124 / 0.184 → 0.127 / 0.181 | Live traffic position and UV changes | Index directional keys |

The two smaller medians were 0.081 ms for the uncovered frame interval and 0.019 ms for root work. Pressure processed 12,113 rows across 198 ticks including warmup and exterior actors. WEk recorded 6,284 pose solves, 5,400 seated input reuses, 38,106 depth comparisons, 1,219 sibling moves and four retirements. The per-frame phases still build pose dictionaries. On Windows input median fell from 2.583 to 2.244 ms, while rig application rose from 1.521 to 1.845 ms. Combined mean was 4.229 ms against 1 ms. Do not assume a settled cache hit saves the whole frame.

## Seam and behavior checks

Minimum 0.3283×, home 1× and maximum 17.2721× correspond to ticks 48, 122 and 197. Each host compares the original JZ to its own rendered frame. JV is the old blend on W terrain. JVa unpremultiplies before sampling. JVp uses the original premultiplied RGB directly. JVk also preserves both ends of the stroke. JVh switches to the original artist at 18 texels/unit for magnified parts. JVi adds modular dining. GVi adds authored floor colors, four batches of screen-width strip sprites and local dry litter. Values are percent of RGBA pixels changed. Every nonzero result fails.

| Platform | Variant | Min | Normal | Max | Max pixels darker by >16 in all RGB | Max mean largest channel error |
|---|---|---|---|---|---|---|
| win | JV | 5.859 | 7.403 | 45.286 | 81857 | 5.467 |
| win | JVa | 5.841 | 7.177 | 45.118 | 63448 | 4.824 |
| win | JVp | 5.846 | 7.258 | 45.121 | 63451 | 4.824 |
| win | JVk | 5.846 | 7.259 | 45.148 | 63402 | 4.813 |
| win | JVh | 5.846 | 7.259 | 42.976 | 57351 | 4.176 |
| win | JVi | 5.726 | 7.632 | 30.595 | 35306 | 2.210 |
| win | GVi | 5.742 | 7.534 | 14.504 | 974 | 0.485 |
| web | JV | 5.826 | 6.551 | 45.313 | 83105 | 5.502 |
| web | JVa | 5.809 | 6.318 | 45.174 | 64767 | 4.864 |
| web | JVp | 5.814 | 6.400 | 45.172 | 64756 | 4.863 |
| web | JVk | 5.814 | 6.400 | 45.198 | 64706 | 4.852 |
| web | JVh | 5.814 | 6.400 | 42.832 | 58592 | 4.212 |
| web | JVi | 5.678 | 6.831 | 29.672 | 36290 | 2.231 |
| web | GVi | 5.692 | 6.810 | 12.986 | 971 | 0.471 |

Bright and dark counts include object differences and occlusion. They cannot label individual halos. Direct premultiplied blending removes the spurious dark line around the sampled guest. Transparent white page reuse created a speckled arm rectangle in the first dense version. Transparent black removed that defect. Foundation checked 76 crops across four pages, 30 observed apparel overlaps and all 90 Basic slot bindings. Its joint checks found only 0.5138 art units of shared opaque witness radius at the near hip. Do not shorten the joint. At maximum zoom inspect the tail behind the chair rail, shoulder, head and floor paper. The remaining paper outline and stroke coverage differ. Home zoom still has wall and small-prop seams. Fidelity during continuous switching, turns, all actions, different species and mirrored tools is unresolved. Keep exact RGBA. If reviewing sampling tolerances later, require unchanged silhouettes, overlap, contacts, order and no flicker or unintended outlines first. No exception is applied.

- Chrome original and experimental traces agree on all 198 frame digests at the three camera checkpoints and intervening ticks. Comparing Chrome to the desktop recording flags 671 of 9,804 inputs. Keep this cross-platform failure. Native same-engine J matched 9,804 inputs. W service matched 2,096 and pressure matched 12,113. F originally mismatched 31 ticks starting at 119 because the last actor matrix defeated visibility testing. Resetting to the presentation offset before collecting yielded 4,342 matches and no missing terrain. At the blank actor checkpoint only terrain was sampled. The finite foreground still limits broad pan.
- The pressure incremental and full sort agree on three internal W captures, 173 center queries and 7,789 order checks. Neither path proves real selection. HD verifies 1,584 split rows and 5,940 spoon samples with maximum tip error 0.000126 px. Eighteen service or transport actions remain absent from the audited subset. Source overlaps, thresholds and masks cannot certify displayed edges or player input.
- Screen-space road contours failed on two tiny bends. Local artist reuse restored the original contour generation offline. A delayed callback then invalidated packed page indices. Disconnecting the writer before packing and checking references fixed the repro. Two one-code differences across 162,041 shared terrain texels were eliminated by copying authoritative cores into adjacent margins. Foundation independently matched all 342 overlapping pairs on both W bakes. The extent covers the tested camera envelope, not arbitrary view sizes.
- Native service pause and resume held the clock at 25.0667 s for ticks 65 through 115 and ended at 26.4333 s on both arms. Seven bookshelf events matched ownership and cash. Post-session resale returned 55. Twelve canceled repurchases kept 231 stage children and all 13 discarded sprite references expired. This is a synthetic no-save model test. Input interruption, purchase UI, invalid rotations, reload, historical saves, gameplay QA and teardown remain open.
- WEk preallocated 2,448 rig nodes, 1,238 visible CanvasItems at the sample boundary and zero net node growth. Its decoded sheets and layers use 61.32 MiB. JVi adds 56.00 MiB actor data and 7.91 MiB for 3 reusable Basic dining sources in 90 slots. The rejected screen-position dining trial used 100.13 MiB for 90 unique crops. JEi is a separate, single zoom sweep with P95 22.92 ms Windows and 22.80 ms Chrome. No W result establishes the performance of G. Production startup, first-use stalls, VRAM, loading strategy and long-term retention are open. No physical ARM, mobile Safari or low-end hardware result.

The first 3,600-frame native WLLong trace had 25 missing combinations including covered plates, broom, notepad, clothing and blink variants. It is rejected even though total node change was zero. One minute of simulated service is not long-session acceptance. Replaying after offline demand expansion recorded 0 missing keys and 0 reported errors. The 31 samples had 4169–4169 nodes, tracked bytes 169297654 → 171996326, and 81 lookup entries. This only tests known combinations and does not validate the artwork of a mapped prop.

## Scaling screens

Single samples, 150 frames. A has no gameplay. W13 has 6 staff and 7 guests, W26 has 11 and 15, W104 has 74 and 30. These are live synthetic rosters, without replay duplication. These numbers do not establish repeatability.

| Host | Arm | Median ms | P95 | P99 | FPS |
|---|---|---|---|---|---|
| win | A | 0.79 | 1.42 | 2.55 | 1117.73 |
| win | W13M | 50.80 | 66.51 | 74.27 | 18.87 |
| win | W13Ek | 7.71 | 11.08 | 13.91 | 125.08 |
| win | W26M | 55.63 | 67.84 | 70.76 | 17.70 |
| win | W26Ek | 10.40 | 13.75 | 16.82 | 92.88 |
| win | W104M | 117.34 | 145.13 | 202.59 | 8.29 |
| win | W104Ek | 42.38 | 73.42 | 147.69 | 20.54 |
| web | A | 0.30 | 0.50 | 0.80 | 3092.78 |
| web | W13M | 57.70 | 69.70 | 79.60 | 16.85 |
| web | W13Ek | 7.90 | 12.20 | 17.50 | 116.40 |
| web | W26M | 68.80 | 81.70 | 86.00 | 14.42 |
| web | W26Ek | 11.70 | 14.60 | 19.70 | 83.79 |
| web | W104M | 148.10 | 208.00 | 291.90 | 6.47 |
| web | W104Ek | 35.80 | 47.60 | 105.50 | 25.52 |
| sw | A | 2.86 | 4.18 | 6.78 | 328.43 |
| sw | W13M | 77.11 | 92.53 | 95.86 | 12.71 |
| sw | W13Ek | 30.21 | 36.71 | 40.61 | 32.54 |
| sw | W26M | 86.91 | 99.26 | 112.78 | 11.44 |
| sw | W26Ek | 33.67 | 39.63 | 42.62 | 29.31 |
| sw | W104M | 159.75 | 206.13 | 238.11 | 6.07 |
| sw | W104Ek | 63.08 | 82.65 | 131.19 | 15.23 |

## Migration ledger

No family has release acceptance. All timings are whole-arm screens except explicitly timed CPU phases. “Shared” means no isolated timing can be assigned. Q is the former moving-camera prototype. W uses the same trajectory and new world-space terrain. J tests centered inspection zoom. Input geometry for navigation, contact, joint transforms and footprint selection belongs to the simulation. Offline cuts and source masks do not transfer interaction ownership.

| Asset family | Offline assets | Runtime geometry remaining | Renderer integration | Visual parity | Interaction parity | Performance | Blocker |
|---|---|---|---|---|---|---|---|
| Characters | Original head, torso, shoe and joint textures | Original pose and contact solver, retained hidden engine work | W pooled roots, J density switch | Sampled, fails exact | Centers only | 52 CPU below | Validate all species, facings, continuous silhouette and feet |
| Clothing and accessories | Observed wear, hat and blink combinations | Pose and appearance dictionaries | Layered torso and head, partial keys | Opaque source overlaps only | No wardrobe lifecycle | Shared rig | Complete variant keys, changes, rear and foreground attachments |
| Tables, seats and benches | J original Basic bodies, chairs and rails, bench crops | Contact and real seat orientation | J uses 3 sources in 90 slots, bench edit adapter partial | Only Basic turn 0 inspected | No seated drag release | 7.91 MiB additional J dining RGBA | Other turns, square styles, dynamic plate, vase and seat relationships |
| Cabinets, bookshelves, dividers | Existing atlas crops | Model footprints and placement | Bookshelf transaction probe, other kinds partial | No complete catalog | Model resale and cancellation only | 2 creates, 6 changes, 1 drop | Real drag and release, save and redo |
| Stove | Conditional base, pan, control crops | Cooking contacts | Frozen slice, heat and payload slots only in manifest | Open | Open | Shared | Replace slice with ordered independent pan, heat, steam and output |
| Sink | Body and station reference | Wash basis, grip and dish motion | Frozen slice | Open | Open | Shared | Load independent water, dish and handoff layers |
| Beverage | Base, accessories, machine | Pickup offsets | Static slice, command order inspected | Open | Open | Shared | Resolve preparation, cup and foreground on live clock |
| Counters and register | Counter crop, register special path | Payment hand anchor | Static slice | Open | Open | Shared | Payload, checkout state and independent register cover |
| Food, dishes and cookware | Sample bite and spoon stages | Hand, tip, plate targets | Synthetic HD overlay, no full live meal transfer | Contact only | No custody proof | Shared | Integrate all recipes and actual removal timing |
| Tools and equipment | Brush, pan, shafts and sampled props | Shaft orientation and carrying pose | Partial attachment sprites | Unresolved far-hand and back layers | Open | Shared rig | Occlusion, far paw and all grip points |
| Walls, windows and doors | Sample depth slices | Real wall hit geometry still needed | Finite foreground only | Seams remain | No ownership transfer | Shared | Modularize runs and opening edges, invalidate incident neighbors |
| Buildings and roofs | Sample slices | Visibility tests | Partial shelter split | Exposed edges | Open | Shared | Independent facade, roof and indoor/exterior transitions |
| Floor and rugs | W slice, G palette and strip data, rug crop | Model ownership and preview | Fixed layout | G improves magnified lines, no exact pass | Open | Shared | Live changes, adjoining finishes, arbitrary owned areas |
| Grass, roads and parking | World-aligned 256 cores with 2-pixel apron | Camera projection | Persistent transformed sprites | Source joins exact, displayed parity open | No land input | 245 chunks | Newly bought land, ownership switch, resize and road projection |
| Trees, plants, statues | Ordered tree cuts, partial decor | Admission bounds | Finite scenery | Incomplete | Open | Shared | Local directional sources beyond first plate |
| Cars and buses | Direction and color keys for cars | Live traffic transforms | 64-car fixture, some parked vehicles frozen | Incomplete | Open | Traffic phase below | Bus and parking motion, vehicle scale and contacts |
| Outdoor scenery and people | Street and shelter cuts, shared actor parts | Original admissions, live motion | Street, shelter and indoor layers | Partial | Centers only | Up to 11 exterior bodies | Full street props, crossings, interrupted transitions |
| Steam, particles and effects | Incomplete | Effect state still needed | Missing or frozen | Fails | Open | Unmeasured | Author independent animated strips driven by existing actions |
| Litter and spills | W sampled debris, retained coverage tape | Original outlines on cache miss, still uses hit geometry | Cleanup nomination only | Frozen in W, G updates 12 dry pieces with 8 visibility changes | No complete input | 12 initial builds on pressure trace | Per-piece masks, spill fade, hover, release, cancel and undo |

The compiler reads Foundation's four-turn placement and part commands directly. On 05d5ff2c and equivalent candidate 05a86407, 36 of 96 part positions across turns had explicit sequences, 60 were unobserved, 52 distinct referenced crops and 12 dynamic positions. Stove controls on turns 1 and 2 are intentionally represented as empty only after actual PNG alpha inspection. Absence of a command stays unresolved. The stove_pan crop alone cannot represent vessel motion. Never use this inspection manifest as release admission or substitute it for presented ownership.
