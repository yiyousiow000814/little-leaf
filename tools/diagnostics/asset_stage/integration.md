# Draft #557 · same-renderer qualification

**Hold. No complete-game score is admitted.** Compare costs below as diagnostic measurements. Missing station animation, ownership and edge mismatches disqualify the affected artwork, even if its replay is deterministic. Original gameplay remains selected. #504 and #553 stay separate. No price, save, simulation or deployment change.

## Incident review · 12 December 2026, Singapore

The owner provided a 22:43 HUD-only screen (920 coins, open, tutorial 2/6, 288 FPS) and a 22:45 crowded screen (9.5M coins, closing, 1/6, 22 FPS). They correlate with Independent's integrated-service floor runs, frozen adapter 1a508c2d75b8d7b41d98097718b142fddf30e5c1 staged against 05d5ff2c60943f843fc8dd4495529f74fa0198bc. Each row refers to results/<run>/{probe.json,memory.json,native.log,result.json}. Times span process probe through result write rounded to seconds. C uses the Main controller. D and B include the separate #563 simulation candidate 5090bf2cf169a5f857864bca3020e5efcb3810e8. A light instrumentation adapter was applied on top.

| Run | Start–end | Mode | HUD at measurement boundaries |
|---|---|---|---|
| service-D-8 | 22:43:20–30 | WLEk | 320 → 167 |
| service-C-9 | 22:43:30–40 | WLEk | 286 → 173 |
| service-C-10 | 22:43:40–50 | WLEk | 290 → 157 |
| service-D-11 | 22:43:50–22:44:00 | WLEk | 280 → 184 |
| stress-D-4 | 22:44:59–22:45:13 | W104Ek | 1 → 30 |
| stress-C-5 | 22:45:14–29 | W104Ek | 1 → 29 |
| stress-B-6 | 22:45:29–59 | W104M | 1 → 10 |

**Blank.** Before service the harness hides the artist and keeps the HUD running for 1,410 post-draw waits. It restores art for 30, warms 48 and then measures 150 frames. The old service clock spans 24.7667–27.2667 simulation seconds and the first measured frame counter is 1491. The screenshot matches that setup and its blank phase. A stale HUD rate can cross the boundary. Nothing in the old records samples the exact 288 readout. Exclude it entirely. Neither an exact second nor an individual repeat can be recovered from the minute clock. A hidden timed frame in those runs is neither established nor ruled out by the counters.

**Walls.** W104Ek reproduces the dotted rings and vertical ridges. W104M retains the original continuous surface and solid white ring color. Matching the owner's 1208 × 783 client region to the 150 W104Ek witness thumbnails gives the same nearest tick 176 for the world, indoor, street and lower actor regions. That is in the measured interval 48–197. This favors D4 or C5. The image lacks frame identity and second-resolution time. Different simulations may render the same accepted cue, so this remains an inference. The old 22 FPS label is not a qualified frame statistic. Neither incident is evidence of GVi performance.

**Scope of the audit.** Historical timing rows for Q, W, the integrated runs and earlier lab screens retain diagnostic value. Their timing counters, motion logs and separate screenshots lack continuous presented-frame proof. Suppression, bake, visual, empty, fixed actor and shortened arms are never complete gameplay. No historical row is retroactively promoted or discarded because of the screenshots.

## Why a wall seam appears

Main sorts four original slices per wall and draws the projected faces directly. The sprite stage rasterizes each slot independently onto transparency. On a filtered boundary even two matching opaque neighbors can supply fractional coverages a and 1−a. Source-over leaves a background fraction a(1−a). The effect repeats inside a single material. No change of wall geometry, ordering or art is needed to reproduce this.

The apron experiment reads only the rear slice's empty next sample when the adjacent sample is fully opaque and an actual later wall at the same location has the identical opaque color. It extends that matching sample under the later wall, preserving the original transparent extent elsewhere and the existing two-pixel packing margin. It draws no line, merges no painter slots and changes no camera or filter policy. The 104 case had 84 slices and 7,764 matching samples. This loader is a diagnostic to move offline. Layout or style changes require a fresh binding. An intervening moving object, cut-out or cap can still change the result.

At frame 122 the two flat reference colors had 22,718 and 31,957 interior witnesses after a three-pixel diagonal exclusion. Changes fell from 1,686 to 78 and 2,074 to 234. Peak channel differences fell from 28 and 17 to one each. Over the whole frame 7,084 pixels improved and 1,283 worsened in maximum-channel error. Three center-pick arrays stayed equal. Hold this variant for corner, opening, cap, interaction and continuous motion checks. Nearest filtering and seam-covering ink were not used.

## Measurement boundary

The diagnostic campaign used 3768730437eccbc94e723d6514ffdbd744960e69, source stamp 05d5ff2c60943f843fc8dd4495529f74fa0198bc/4db92fd7de22681779ff5959cbecfb6ae44abbf1bc0da0d1ba939bbc58915b72. The staged game tree fdaa593e77479eb20d2b2a3730d995e3f8bc3268 matches Main 11112232 and c891c6da including square dining. The older aa9cdfeb label on the Web export identifies the same game content. Assets came from Gbake-m for pressure and a new GLbake-a for service. W104 uses the integrated-service arch and the common terrain. No #563 simulation changes here.

Godot Compatibility, 1360 × 880, seed 13017, fixed 60 Hz simulation steps, uncapped presentation. Native Windows and hardware Chrome used the RTX 3090. Software used X11 llvmpipe with two workers and GL call instrumentation. The clocks span consecutive post-draw events, including submission stalls. They do not measure display scanout. Chrome timers and native timers have different precision. Compare only within device, workload and camera.

Each timing arm has two runs of 150 after 48 warmup frames, with additional service pre-roll for L. The original (M), Q, W and G pan through the same workload. Unprefixed GEi and GLEi alone use the continuous zoom sweep and must be compared to GVi and GLVi respectively. Timing uses E and visual validation uses V, both with the same detail, dining, caps and premultiplication flags. Visual runs hide HUD for comparison with Z. Replay runs keep HUD. The diagnostic pair checks stage identity, switch set, five asset digests, camera path, device and simulation endpoints excluding FPS and HUD visibility. Cross-device pose disagreement remains open.

The current [admission gate](INTEGRITY.md) supersedes this campaign. There is a labelled curtain during hidden setup, a window title and time-stamped phase log. Measured runs require 198 ticks, 150 drawn frame increments, a complete camera path, no hidden layer event, no errors, no suppression and an independent positive replay pair with reviewed artwork. Count differences before warmup follow Godot incrementing the draw counter after callbacks. The separate replays retain 150 full-resolution RGB digests with the FPS rectangle masked, a contact sheet and three lossless checkpoints. An unexpected single sampled pixel fails even if the montage misses it. Pairing requires negative controls on the same source and device. An equivalent replay cannot exclude a transient timed-only loss or a defect shared by both witnesses.

The initial Windows pan pressure and service witness pairs matched at all 150 thumbnails outside the counter. The earlier c windows with substantial host interference remain in the archive. They are excluded from the replacement Windows pan pairs. Independent also detected seven separate changes and ten malformed receipts on its own #563 composition. The full-resolution version is separate. No retroactive qualification of earlier timing blocks.

## Matched cost study

Times in milliseconds. The nearest-rank P95 and P99 pool 300 complete intervals. Keep both P95s to show host variance. Windows pan uses e/d, others c/d. Actor mean is inputs plus rig and excludes ordering. Embedded means no separate adapter timer. Misses exceed 14.17 ms. Peak and last sampled resident MiB include the process tree on Windows and Chrome, which can double count shared pages. Last excludes empty process samples. Software uses the engine process. Textures are the reported RGBA estimate, excluding other allocations and driver copies. These short runs do not prove stable long-session residency.

| Device and arm | Median | P95 | P99 | First P95 | Second P95 | Actor mean | Missed budget | Peak MiB | Last MiB | Textures MiB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sw GEi | 57.47 | 152.54 | 242.49 | 200.59 | 49.41 | 9.62 | 300.0 | 840.19 | 620.19 | 131.23 |
| sw GLEi | 30.89 | 38.93 | 53.34 | 45.68 | 37.13 | 1.17 | 300.0 | 793.7 | 766.36 | 105.16 |
| sw pan_GEi | 43.95 | 59.17 | 66.94 | 50.7 | 65.76 | 5.02 | 300.0 | 833.19 | 653.9 | 131.23 |
| sw pan_GLEi | 29.16 | 34.31 | 40.13 | 35.88 | 31.89 | 1.36 | 300.0 | 793.7 | 660.89 | 105.16 |
| sw QE | 36.3 | 53.9 | 64.01 | 52.23 | 56.71 | 5.12 | 300.0 | 689.03 | 662.02 | 23.19 |
| sw QLE | 30.07 | 54.49 | 69.63 | 64.21 | 31.68 | 2.06 | 300.0 | 704.86 | 657.3 | 24.18 |
| sw WEk | 43.72 | 53.38 | 65.86 | 49.39 | 56.39 | 5.01 | 300.0 | 760.74 | 733.52 | 61.32 |
| sw WLEk | 45.15 | 85.58 | 114.59 | 45.97 | 96.81 | 3.09 | 300.0 | 755.84 | 728.7 | 60.06 |
| sw WLM | 62.11 | 154.56 | 198.0 | 53.1 | 190.82 | embedded | 300.0 | 711.19 | 663.23 | 0.0 |
| sw WM | 118.54 | 286.1 | 318.04 | 310.47 | 127.47 | embedded | 300.0 | 893.62 | 844.41 | 0.0 |
| web GEi | 16.6 | 21.7 | 25.0 | 21.9 | 21.2 | 3.43 | 183.0 | 1602.37 | 1448.64 | 131.23 |
| web GLEi | 4.6 | 7.2 | 9.1 | 7.4 | 7.0 | 0.98 | 0.0 | 1447.29 | 1308.73 | 105.16 |
| web pan_GEi | 17.5 | 21.4 | 24.6 | 21.6 | 21.4 | 4.45 | 300.0 | 1629.73 | 1629.73 | 131.23 |
| web pan_GLEi | 4.8 | 7.5 | 9.2 | 7.7 | 7.5 | 1.11 | 0.0 | 1445.33 | 1303.98 | 105.16 |
| web QE | 16.9 | 20.8 | 22.6 | 20.8 | 21.1 | 4.18 | 300.0 | 1491.17 | 1339.08 | 23.19 |
| web QLE | 5.0 | 9.0 | 11.7 | 10.0 | 7.9 | 1.05 | 1.0 | 1463.67 | 1211.73 | 24.18 |
| web WEk | 17.6 | 21.9 | 23.4 | 21.0 | 22.5 | 4.42 | 300.0 | 1524.38 | 1377.0 | 61.32 |
| web WLEk | 4.3 | 6.6 | 8.5 | 6.4 | 7.5 | 1.06 | 0.0 | 1442.62 | 1239.98 | 60.06 |
| web WLM | 27.6 | 44.4 | 53.9 | 47.7 | 33.2 | embedded | 300.0 | 1449.79 | 1210.37 | 0.0 |
| web WM | 79.3 | 96.7 | 105.1 | 96.7 | 97.5 | embedded | 300.0 | 1596.55 | 1353.36 | 0.0 |
| win GEi | 43.06 | 71.86 | 87.4 | 61.31 | 77.14 | 11.63 | 293.0 | 436.9 | 226.65 | 131.23 |
| win GLEi | 4.39 | 10.02 | 12.72 | 7.21 | 11.55 | 1.18 | 1.0 | 439.61 | 225.26 | 105.16 |
| win pan_GEi | 19.4 | 40.47 | 44.85 | 43.55 | 18.6 | 6.37 | 252.0 | 444.25 | 420.72 | 131.23 |
| win pan_GLEi | 8.7 | 24.23 | 29.8 | 27.18 | 6.43 | 2.5 | 81.0 | 438.15 | 431.15 | 105.16 |
| win QE | 24.28 | 54.79 | 64.93 | 58.56 | 19.24 | 8.9 | 280.0 | 439.53 | 242.69 | 23.19 |
| win QLE | 7.01 | 26.55 | 39.14 | 33.01 | 6.01 | 2.77 | 139.0 | 424.21 | 230.61 | 24.18 |
| win WEk | 15.88 | 20.77 | 23.9 | 21.97 | 19.19 | 4.52 | 254.0 | 442.12 | 346.62 | 61.32 |
| win WLEk | 6.36 | 25.17 | 39.83 | 29.75 | 5.83 | 2.49 | 97.0 | 440.55 | 246.73 | 60.06 |
| win WLM | 74.41 | 98.0 | 112.17 | 102.4 | 91.53 | embedded | 300.0 | 434.69 | 210.09 | 0.0 |
| win WM | 90.3 | 316.18 | 351.83 | 336.39 | 83.03 | embedded | 300.0 | 548.82 | 245.86 | 0.0 |

Host contention makes the largest Windows and software tails unsuitable for a precise speedup claim. Chrome pan pressure misses the budget even in the better repeat. Do not infer a stable device class or a production rate from the quicker two-table screen.

## Decisions from the paired trials

- The original Q → W software regression reproduces. P95 rose from 28.14 to 32.15 ms in service and from 38.06 to 45.40 under pressure. W pressure submits fewer GL draws, yet pre-to-post grows from 18.93 to 26.16 ms and time in buffer calls from 12.81 to 19.33 ms. Fewer commands alone do not explain frame cost.
- The combined exterior and clear experiment takes high-detail pressure P95 from 48.14 to 40.51 ms. Mean rendering falls from 27.58 to 19.10 ms with only one fewer GL draw. The separate sample query falls from 5,484,820 to 3,213,156 (41.4%). A clear alone removes approximately one viewport of fragments. Service P95 falls from 31.97 to 28.07 ms combined. Service split alone is unstable at 63.55 and 29.76 ms and includes an input-plus-rig spike to 2.49 ms. Keep both results. Neither combined case meets the target.
- Clear alone matches every pixel at the three Windows service and pressure checkpoints and the three Chrome pressure checkpoints. The split variant still changes 828 Windows service, 970 Windows pressure and 969 Chrome pressure pixels summed across three checkpoints, each by at most one code. Keep the variants separate. Investigate interpolation across the clipped rectangles. Do not expand a tolerance. A global clear color also needs a scoped owner and restoration before real integration.
- Reuse reduces mean input plus rig from 4.57 to 4.30 ms and allocations from 29,684 to 28,283 per frame on software. One pressure P95 gets worse. Three Windows checkpoints match. Do not promote. Disabling fixed caps reduces GL program switches from 374 to 30 and median by 2.57 ms but changes anatomy at articulation. A shared fixed-cap representation must preserve sampling before replacing NinePatch. Disabling lighting or floor strips offers little relief.
- With the ring material corrected, 4,711 pixels improved and 154 worsened in the Windows service checkpoints. Under pressure 7,408 improved and 831 worsened. These are changes in maximum absolute channel error against the original at affected pixels. Correct premultiplication alone does not establish silhouette or placement parity.
- On hardware Chrome the 104 actor wall experiment takes the same two flat interiors at tick 122 from 1,641 and 2,152 changed pixels to zero. Outside that test the complete frame has 7,112 improved and 929 worsened pixels. Both browser sprite runs disagree with the native reference on 2,530 of 22,409 pose rows. They failed native pose validation and are retained only for same-host wall diagnosis. No production admission. Shared material planes with exact projected edges and depth breaks at openings are preferable to fusing an entire wall across actor slots.
- Software does not reproduce hardware clear parity. Clear alone changes 5,999 service and 13,615 pressure pixels across three checkpoints by one code. Split alone changes 143 and 102 respectively. Together the maximum rises to two. Keep both disabled. The single zoom run without high detail changes median from 42.20 to 41.39 ms, insufficient grounds to remove detail.

## Top ten exclusive intervals

Software 52 pan, WEk → pan_GEi, c/d, median and P95 milliseconds. Counts of one are timed passes per frame. GL counts are driver calls. Residual intervals include uninstrumented work. Exclusive wall times reconcile within each frame, but their percentiles do not add. There is no separate GPU duration attributed to each CPU call.

| Rank | Operation | Median ms | P95 ms | Calls/frame | Scaling | Before/after | Root cause or boundary | Next action |
|---|---|---|---|---|---|---|---|---|
| 1 | Buffer calls | 20.596 | 27.196 | 5.02 | uploads and queued work | 19.707 / 23.657 → 20.596 / 27.196 | Driver waits during buffer reuse | Test submission scheduling and covered area |
| 2 | Other update | 9.721 | 14.513 | 1 | simulation and UI | 9.775 / 13.941 → 9.721 / 14.513 | Includes service, callbacks and hidden renderer | Retest qualified Independent build |
| 3 | GL draw calls | 3.593 | 5.012 | 545.74 | batches | 3.472 / 4.204 → 3.593 / 5.012 | Atlas, blend and patch boundaries | Group compatible adjacent materials only |
| 4 | Actor inputs | 2.646 | 3.969 | 1 | admitted actors | 2.697 / 3.703 → 2.646 / 3.969 | Motion samples and repeated contact preparation | Pass resolved state once per actor |
| 5 | Swap | 2.54 | 4.2 | 1 | one present | 2.578 / 4.187 → 2.54 / 4.2 | Back buffer synchronization | Bound separately from buffer wall time |
| 6 | Rig application | 2.035 | 3.234 | 1 | visible articulated parts | 2.078 / 2.846 → 2.035 / 3.234 | Segment placement and cap margins | Measure stable joint updates |
| 7 | Other render interval | 1.515 | 2.513 | 1 | visible items and covered area | 1.608 / 2.435 → 1.515 / 2.513 | Remaining engine, maps and driver | Trace engine boundaries separately |
| 8 | Camera | 0.639 | 0.828 | 1 | one projection update | 0.647 / 0.812 → 0.639 / 0.828 | Real projection and clamping | Share projection across layers |
| 9 | Ordering | 0.223 | 0.468 | 1 | entries and crossings | 0.227 / 0.462 → 0.223 / 0.468 | Native sibling movement | Validate further crossing patterns |
| 10 | Vehicles | 0.132 | 0.206 | 1 | 64 cars | 0.137 / 0.196 → 0.132 / 0.206 | Live traffic position and UV changes | Index directional keys |

The [prior barrier experiment](qualification.md) moved 19.47 ms into an explicit wait with 0.024 ms remaining in the buffer calls. Treat the dominant cost as earlier queued work plus synchronization. Faster buffer calls alone do not establish a faster frame.

## Software recovery

Reverse-order g/h runs (service paused between complete blocks for the scheduled independent checks) use fresh profiles, identical game clocks and cameras. Split converts the single large mostly transparent exterior rectangle to linearly filtered padded pieces under one original transform and slot. In pressure 928,333 of 941,364 bounding texels were transparent. Thirteen regions cover 32,120 texels. Clear replaces a second opaque backdrop pass with the same viewport clear color. Reuse skips unchanged ordering-customer rows after checking the input signature. It skipped 5,362 rows over 198 pressure ticks. Allocation counts are interposed allocation requests across the process. They include driver work.

| Software case | Median | P95 | P95 g → h | Actor mean | Pre to post mean | Draws | Texture changes | Buffer ms | Allocations |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| QE | 33.58 | 38.06 | 39.73 → 37.53 | 4.59 | 18.93 | 667.79 | 775.67 | 12.81 | 31059.3 |
| WEk | 40.7 | 45.4 | 45.67 → 45.4 | 4.5 | 26.16 | 513.07 | 310.53 | 19.33 | 29338.31 |
| pan_GEi | 42.25 | 48.14 | 48.01 → 48.17 | 4.57 | 27.58 | 545.74 | 408.54 | 20.3 | 29683.53 |
| split_pan_GEi | 37.56 | 42.37 | 41.82 → 42.78 | 4.48 | 23.0 | 545.74 | 408.53 | 16.03 | 29694.12 |
| clear_pan_GEi | 38.33 | 44.47 | 44.45 → 44.64 | 4.63 | 23.17 | 544.74 | 406.53 | 15.87 | 29680.76 |
| split_clear_pan_GEi | 33.73 | 40.51 | 40.07 → 40.73 | 4.58 | 19.1 | 544.74 | 406.54 | 11.79 | 29692.57 |
| reuse_pan_GEi | 41.73 | 47.45 | 48.35 → 45.97 | 4.3 | 27.2 | 545.74 | 408.53 | 19.99 | 28282.88 |
| QLE | 22.72 | 28.14 | 29.08 → 26.33 | 1.24 | 18.37 | 210.18 | 443.22 | 9.18 | 5195.77 |
| WLEk | 27.74 | 32.15 | 32.36 → 31.39 | 1.29 | 23.28 | 113.64 | 152.73 | 13.43 | 5223.66 |
| pan_GLEi | 28.13 | 31.97 | 32.54 → 31.46 | 1.25 | 23.75 | 127.17 | 193.3 | 9.55 | 5509.49 |
| split_pan_GLEi | 31.61 | 59.23 | 63.55 → 29.76 | 1.87 | 29.4 | 127.17 | 193.3 | 10.85 | 5515.58 |
| clear_pan_GLEi | 24.53 | 28.61 | 28.45 → 28.63 | 1.35 | 19.94 | 126.17 | 191.3 | 7.37 | 5506.76 |
| split_clear_pan_GLEi | 21.51 | 28.07 | 24.97 → 30.59 | 1.39 | 17.18 | 126.17 | 191.31 | 5.89 | 5513.3 |

The following single runs isolate cost. The terrain suppression run triggered Hidden presentation on all 150 frames and exited with a failure. It is retained outside these tables. Off-query zeroes in the passed samples column mean unmeasured. The f cases selectively change material, ring blending, limb caps, instanced floor strips, dining, terrain or character detail. Compare nohi only against GEi-f on the zoom path. The samples cases use a separate query that can serialize work. Its count includes overdraw and transparent fragments passing the tests. Never pool these interventions or use absent artwork to claim a gain.

| Single diagnostic | Median | P95 | Render mean | Draws | Program switches | Texture switches | Buffer ms | Passed samples |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clear_pan_GEi-samples | 37.95 | 43.1 | 23.25 | 544.74 | 373.09 | 406.54 | 15.89 | 4288018.88 |
| GEi-f | 42.2 | 48.29 | 27.94 | 375.29 | 243.42 | 367.29 | 20.96 | 0.0 |
| nocaps_pan_GEi-f | 38.85 | 43.54 | 25.0 | 545.75 | 30.0 | 408.54 | 19.9 | 0.0 |
| nodining_pan_GEi-f | 40.25 | 45.02 | 26.19 | 519.07 | 374.09 | 328.53 | 19.45 | 0.0 |
| nohi_GEi-f | 41.39 | 45.78 | 26.81 | 372.23 | 243.65 | 345.8 | 20.52 | 0.0 |
| nostrips_pan_GEi-f | 41.16 | 45.86 | 26.69 | 541.74 | 373.09 | 396.54 | 19.71 | 0.0 |
| pan_GEi-f | 41.42 | 47.84 | 27.21 | 545.74 | 374.09 | 408.53 | 20.09 | 0.0 |
| pan_GEi-samples | 42.76 | 48.29 | 27.87 | 545.74 | 374.09 | 408.54 | 20.38 | 5484820.4 |
| ring_pan_GEi-f | 40.94 | 47.53 | 26.97 | 545.74 | 372.09 | 408.54 | 20.11 | 0.0 |
| split_clear_pan_GEi-samples | 34.85 | 41.33 | 19.78 | 544.74 | 373.09 | 406.54 | 11.93 | 3213155.97 |
| split_pan_GEi-samples | 38.78 | 44.19 | 23.83 | 545.74 | 374.09 | 408.54 | 16.27 | 4409955.97 |
| unlit_pan_GEi-f | 41.47 | 47.83 | 26.93 | 545.74 | 374.09 | 408.54 | 19.79 | 0.0 |

## Presentation checks

The original and replacement share 198 pose digests per accepted same-host visual comparison. Percentages describe pixels differing at all, with overlaps excluded from this table. The rightmost count checks the saved native pose rows during zoom. Pan uses live same-host hashes only. Chrome discrepancies against the native bake remain visible even if its same-host trace passes.

| Scene | 48 % | 122 % | 197 % | Native bake mismatch count |
| --- | --- | --- | --- | --- |
| sw-pan_G | 11.0111 | 10.794 | 9.532 | 0 |
| sw-pan_GL | 7.3544 | 6.8436 | 5.9977 | 0 |
| web-G | 5.6922 | 6.8097 | 12.9863 | 671 |
| web-GL | 4.6828 | 4.3599 | 12.2829 | 41 |
| web-pan_G | 10.1207 | 9.7531 | 8.8343 | 0 |
| web-pan_GL | 7.3042 | 6.8385 | 5.8646 | 0 |
| win-G | 5.7417 | 7.5343 | 14.5036 | 0 |
| win-GL | 4.6732 | 4.3023 | 13.8798 | 0 |
| win-pan_G | 10.8577 | 10.6572 | 9.3724 | 0 |
| win-pan_GL | 7.2522 | 6.6762 | 5.8756 | 0 |

Interventions below compare against the unmodified sprite stage with identical camera and trace where recorded. Three center picks only test those probes.

| Candidate | Change | 48 px | 122 px | 197 px | Center pick arrays equal |
| --- | --- | --- | --- | --- | --- |
| win-GVi-z | apron | 575 | 0 | 0 | True |
| win-GLVi-z | apron | 534 | 0 | 0 | True |
| win-pan_GVi-z | apron | 6249 | 8678 | 5306 | True |
| win-pan_GVi-z | split_clear | 227 | 405 | 338 | True |
| win-pan_GVi-z | split | 227 | 405 | 338 | True |
| win-pan_GVi-z | clear | 0 | 0 | 0 | True |
| win-pan_GVi-z | ring | 2759 | 3219 | 2330 | True |
| win-pan_GVi-z | reuse | 0 | 0 | 0 | True |
| win-pan_GLVi-z | apron | 10896 | 13460 | 8220 | True |
| win-pan_GLVi-z | split_clear | 300 | 248 | 280 | True |
| win-pan_GLVi-z | split | 300 | 248 | 280 | True |
| win-pan_GLVi-z | clear | 0 | 0 | 0 | True |
| win-pan_GLVi-z | ring | 1643 | 1995 | 1252 | True |
| win-W104Vk-w | apron | 6291 | 8713 | 5192 | True |
| web-GVi-z | apron | 581 | 0 | 0 | True |
| web-GLVi-z | apron | 519 | 0 | 0 | True |
| web-pan_GVi-z | split_clear | 198 | 426 | 345 | True |
| web-pan_GVi-z | split | 198 | 426 | 345 | True |
| web-pan_GVi-z | clear | 0 | 0 | 0 | True |
| web-W104Vk-w | apron | 6094 | 8418 | 4910 | True |
| sw-pan_GVi-z | split_clear | 4599 | 5225 | 3882 | True |
| sw-pan_GVi-z | split | 28 | 44 | 30 | True |
| sw-pan_GVi-z | clear | 4572 | 5187 | 3856 | True |
| sw-pan_GLVi-z | split_clear | 2229 | 2282 | 1612 | True |
| sw-pan_GLVi-z | split | 65 | 71 | 7 | True |
| sw-pan_GLVi-z | clear | 2174 | 2220 | 1605 | True |

### Local edge checks

All three Windows GVi checkpoints and all three hardware Chrome GVi checkpoints reproduce the prior Gbake-m captures byte for byte on their respective hosts. The archive contains review.html, original-size PNGs, the per-landmark joints.csv, regions.csv, changes.csv, screens.csv, the raw timing series, camera and allocation receipts. Select a region or click a full image to inspect the same location at native sampling. The windows include occluders and can overlap. Dark or bright means every RGB channel moved by more than 16 codes. Matching final alpha on an opaque background cannot establish correct edge coverage.

| Scene | Window | Pixels | Dark | Bright |
|---|---|---:|---:|---:|
| Windows pressure 197 | Shoulder | 17,689 | 0 | 0 |
| Windows pressure 197 | Hip | 17,689 | 0 | 12 |
| Windows pressure 197 | Clothing | 17,689 | 0 | 2 |
| Windows pressure 197 | Collar | 90,601 | 451 | 351 |
| Chrome pressure 197 | Collar | 90,601 | 449 | 351 |
| Windows service 122 | Wall | 78,213 | 2 | 6 |
| Windows service 122 | Terrain | 7,545 | 0 | 2 |
| Windows service 122 | Stove | 22,201 | 643 | 2,088 |
| Windows service 122 | Furniture | 16,641 | 52 | 269 |
| Windows service 122 | Staff rings | 23,716 | 1,394 | 236 |

The staff ring sprite was missing the premultiplied material. The ring variant binds the existing material. It does not repair missing grips or steam. Foundation's continuous 150-frame native comparison at 1a508c2 still finds a missing tablet and strap, ring edge darkening, a soft register and floor discrepancies at tick 134. There were 26,122 pixels over 32 codes at that tick. Three matching stage checkpoints cannot overrule that observation.

### Independent controls

Independent staged 0387ab2 on Windows, with native pressure timing, two full replays and a separate fault launch. The independent reference digest is 3d5d86fc0d0b9029a5247611fb706db12f6320b67391bf133469f3a47f9c1472. Running the strengthened test on those captures rejected vehicles (450 changed thumbnail pixels), world (7,644), characters (1,226), furniture (1,490), walls (1,112), terrain (2,030), frozen transforms (131) and rings (33). All ten receipt mutations and an independent full-digest-only mutation failed as required. The digest-only check restores a clean montage after the vehicle transplant. The final launcher labels single-run timings diagnostic and excludes setup, controls and visual captures from its timing output. Its script hash changes the stamp. No art acceptance or approval to pool is implied.

### Inactive integration

The original painter is still the sole default. Three optional components are installed only by explicit selection in the isolated stage. Terrain selection checks the original cache, local resource digest and projection. In the original two-table game loop the alternative presented 198 times, rejected zero and bound three pages. Restoring the original cleared page references and the canvas RID. This checks ownership and release, not OS memory return. Steam installs the two original artist ribbon meshes together, leaving effect timing, draw order, placement and tints under the production artist. The three original-service checkpoints were identical with the mesh source switched. This does not restore the separate frozen station slice in G. The sparse exterior requires its matching atlas plan. Disabled or stale inputs retain the original path.

The [family ledger](qualification.md) remains open. The Foundation handoff covers 192 identities, 19 furniture families, 72 directional requests and 63 source crops. Keep catalog and placement authority in the existing contract. The 13 empty generic props in 71 requests depend on role, custody, payload or station-specific drawing. Never fabricate generic replacements. Service evidence has 18 action labels and 3,656 captured source layers. This does not establish live consumption, synchronized foreground ownership or displayed release masks. The earlier 28.95-unit near-hand example preceded presentation docking. Do not change proportions from that sample.

Required before any activation:

- Verify clothing, tools and contacts continuously across three species and four views. Resolve tablet, strap, payment hand, beverage and covered plate pickup, wiping contact, loaded dustpan, sink grip, wash and drop, vessel, foam and steam against the real action clock.
- Qualify doors, windows, wall caps, shared corners, roofs and overlapping actors. Retain the original depth ties. Validate neighboring cabinet and equipment turns, chairs and tables, rugs, litter, roads, parking, terrain joins, buildings, placement, rotation, removal and expansion across the supported pan and zoom range.
- Exercise displayed alpha ownership through press, drag, cancel and release. Check shared borders during edits. A fixed atlas plan is invalid after a material or layout change. Keep source A8 separate from the visible composited hit result.
- Recheck long-session memory, eviction and repeated switching, low-end physical devices, Web and original behavior. Repeat the balanced supervised pairs after complete visual acceptance. No activation, merge or shipment follows from this record.

Foundation export4 (manifest a43e435214f4f8a09fa42a58e8b80fe4c67743518322d70bada3643b69cb256c) passed a separate consumer-side check against the landed inventory. All 213 source sprites across 49 asset IDs matched their SHA-256, finite pivots, default 18-texel scale (the bus specifies 12 and nearest sampling), premultiplied channels, transparent black gutters and 139,344,134 packed A8 samples. Expanding them all to RGBA8 would cost 531.6 MiB before driver copies. Do not load them wholesale. This is offline handoff evidence only. These new files did not enter any reported timing or screenshot.

A fresh ec221c4 Windows trial on stamp 6321bd9a5ca291e22735ef28e2821648d669885b49e15e220e992a6389e549d7 reproduced all eight counts, ten rejections and the full digest check with 150 matched frames and three checkpoints. Package ad1f42e8e09696f66458625ccb0f5ddd6ad755d122b08f34fbbcbdc256bda85b is a test reference only. Independent separately reran the strengthened vehicle gate offline on its own inputs.

Foundation wall source dd87ef12 was inspected separately. All 19 layouts resolved texture digests, projected point indices, per-corner color and UV arrays where textured. The starter has 537 points, 93 ordered layers and 339 quads. Preserve the threshold and mat outside the wall sort. The planes have not replaced the experimental slices in the runs above.

A separate 50 supplemental source crops across 20 identities passed the same source hash, pivot, padding and alpha checks for 23,807,506 mask samples. Static effect snapshots cannot establish dynamic motion or interaction.
