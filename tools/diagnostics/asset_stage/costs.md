# Live renderer and routing costs

## Indexed service and retained presentation

Runtime 6b588d4 on Main 8d2c856 against 688f6d6 on 2ed4b30 (the runtime reported
at 1ea4531). Same Windows RTX 3090, Godot 4.6.3 OpenGL and 1360 × 880. The
difference includes Main's paused machine-move fix. No editing occurred in timing.
After measurement, 5b349e4 incorporated #591 (paused station removal)
and #595 (clear buffers on an explicit rebuild). The combined source passed
333,317 routed Linux checks across 41 processes. The frame timings remain
bound to the measured revisions. Neither opt-in is enabled by default. See [method](INTEGRITY.md) and [rollback](production.md).

### Fixed pressure

Two runs per revision in ABBA order for each population, 48 warmup and 150
timed frames. Each cell lists the two runs, in order. Frame columns have no
nested timers. Staff and cafe columns come from separate two-scope runs and
include all children of each callback. Milliseconds except FPS.

| Actors | Runtime | FPS | P50 | P95 | P99 | Max | Whole staff mean | Whole cafe mean |
|---|---|---|---|---|---|---|---|---|
| 52 | prior | 49.05 / 43.65 | 20.10 / 22.47 | 23.10 / 28.42 | 29.09 / 33.42 | 35.66 / 38.05 | 3.41 / 3.64 | 5.52 / 5.89 |
| 52 | indexed | 54.84 / 49.69 | 17.92 / 19.84 | 21.42 / 23.78 | 25.37 / 25.36 | 27.10 / 28.27 | 3.15 / 3.13 | 5.28 / 5.32 |
| 104 | prior | 26.45 / 30.14 | 37.55 / 32.54 | 45.47 / 37.77 | 48.79 / 39.07 | 49.97 / 49.63 | 8.29 / 8.24 | 10.52 / 10.27 |
| 104 | indexed | 30.09 / 27.44 | 32.36 / 35.74 | 38.62 / 43.65 | 41.98 / 53.04 | 42.00 / 72.72 | 8.86 / 7.41 | 11.56 / 9.54 |

At 52 the mean submission stayed at 7,617 primitives and 538 draws. At 104
it stayed at 9,126 and 702. Both 104 FPS ranges overlap. None of these runs
had a 100 ms frame. The 104 candidate had the worst single interval (72.72 ms).
No speed acceptance. In particular, the cafe callback does not include later
draws or the separate motion update. The whole staff callback includes
planning, assignments, work, movement and idle selection. Upstream service
synchronization and guest simulation are additional costs.

### Exclusive Top 10 at 52

One deep diagnostic per revision. Exclusive time within the selected scope
tree in ms/frame. Untimed children remain in their parent. Residuals are
accounting intervals. Do not add these to inclusive costs.

| Scope | Prior | Indexed |
|---|---:|---:|
| `asset_cafe._present_live` | 3.851 | 3.302 |
| `pre to post draw residual` | 3.317 | 3.061 |
| `asset_cafe._paint_native_character` | 2.003 | 1.885 |
| `main._animate_staff` | 1.892 | 1.464 |
| `main._service_destination` | 1.429 | 1.325 |
| `illustrated_cafe.update_motion` | 1.279 | 1.207 |
| `outside targeted scripts` | 1.170 | 1.046 |
| `asset_cafe.character` | 0.903 | 0.837 |
| `main._tick_live_service` | 0.755 | 0.526 |
| `cafe_native_draw_node.submit_shape` | 0.522 | 0.471 |

### Five-minute open service

Independent real clocks, same event probes. Prior is a historical sample.
Populations vary with arrivals and departures. All service phases observed.

| Opening | Runtime | FPS | P50 | P95 | P99 | Max | >100 ms | Payments | Arrivals | Run ID |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 52 | prior | 52.74 | 18.44 | 23.78 | 27.61 | 63.39 | 0 | 11 | 19 | 2ca8bed934f1f6fa5886c21dcbf8cb8b |
| 52 | indexed | 55.02 | 17.73 | 22.66 | 26.01 | 44.33 | 0 | 11 | 19 | 7d18b50aa948e937929b0dbe79b472b2 |
| 104 | prior | 29.13 | 33.64 | 41.76 | 47.32 | 97.22 | 0 | 9 | 16 | dcba400e29de526f85e605fe244f1ac4 |
| 104 | indexed | 31.71 | 30.91 | 38.36 | 42.68 | 92.27 | 0 | 9 | 16 | 6369369ff1cce1acd1532bc77550504b |

### Population probes

Two repeats per size, 16 warmup and 48 timed frames. Median of per-run
statistics. S holds 30 guests, G holds 22 staff, X is synthetic total with
10 guests and overlapping staff starts. The fixed seed is an 18 × 18 closing
layout with 66 items. Diagnostic counts bypass admission. Per-loop probes
disproportionately inflate earlier nested scans. Use visits to compare work.
These timings cannot qualify gameplay. Delta is change in indexed mean
frame ms per added actor versus the preceding size on that axis.

| Case | P95 prior | P95 indexed | Staff ms | Cafe ms | Delta | Prior home visits | Work peers prior | Work peers indexed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S10 | 20.13 | 19.15 | 2.07 | 4.79 | - | 0.0 | 20.2 | 13.0 |
| S20 | 27.67 | 25.81 | 3.71 | 5.90 | 0.593 | 40.6 | 52.0 | 23.1 |
| S40 | 39.47 | 34.20 | 6.55 | 7.28 | 0.362 | 385.8 | 292.6 | 44.0 |
| S60 | 46.87 | 43.02 | 9.08 | 9.65 | 0.414 | 870.4 | 465.7 | 53.0 |
| S80 | 63.31 | 44.87 | 10.23 | 10.12 | 0.166 | 1561.1 | 610.3 | 59.0 |
| G5 | 26.29 | 26.72 | 3.62 | 4.24 | - | 88.7 | 72.6 | 24.4 |
| G10 | 27.57 | 22.81 | 3.54 | 4.13 | -0.293 | 66.7 | 75.6 | 27.4 |
| G15 | 28.64 | 25.47 | 3.86 | 5.00 | 0.483 | 66.7 | 75.6 | 27.4 |
| G20 | 27.65 | 25.68 | 3.93 | 5.34 | 0.076 | 66.7 | 75.6 | 27.4 |
| G25 | 27.47 | 25.34 | 3.92 | 5.66 | 0.095 | 66.7 | 75.6 | 27.4 |
| G30 | 29.60 | 26.26 | 3.87 | 5.58 | -0.172 | 66.7 | 75.6 | 27.4 |
| X25 | 22.53 | 19.83 | 2.68 | 3.93 | - | 15.0 | 39.8 | 18.1 |
| X50 | 34.07 | 29.48 | 5.81 | 5.67 | 0.353 | 377.4 | 311.1 | 39.0 |
| X100 | 50.89 | 45.68 | 9.69 | 9.78 | 0.320 | 2119.2 | 660.1 | 39.0 |
| X200 | 106.61 | 84.53 | 18.38 | 17.16 | 0.306 | 19977.0 | 1358.0 | 39.0 |
| X400 | 234.08 | 130.58 | 34.41 | 30.14 | 0.215 | 119203.8 | 2848.1 | 133.2 |
| X800 | 599.83 | 228.00 | 63.45 | 60.45 | 0.231 | 557418.2 | 5775.5 | 284.7 |

At S80, active-station peers fell from 204.25 to 4.90 per frame.
The index took 80 roster writes, 357 identity lookups and 54 claim queries
per frame. G30 still made 34.90 destination calls per frame on both builds.
X800 still made 6,144 standing comparisons per frame. S80 and G30 had no
new station searches or offer writes in these closing intervals. Use the
separate assignment and custody tests for transitions, without inferring
a station-selection speedup from these fixtures.

Indexed runs recorded zero idle-home or idle-guest scans, identity fallbacks
and old nested worker visits in reference retirement. One index row per
staff member per sweep. All routed runs held one graph with 839,808 bytes
of packed pairs. Across the indexed matrix, median cold preparation took
42.42 ms (39.85–49.54). Peak sampled Godot static memory
ranged from 338.7 to 388.7 MiB. This excludes driver memory. Some runs
on both revisions logged ObjectDB warnings at exit. No leak-free claim.

* Identity, home counts, station membership and claim counts use average
  constant-time dictionary queries after linear indexing. Packed distances
  and hops are direct reads. Materializing a path costs its length.
* Retirement groups staff by visit once per call when there are live
  references. Multiple releases can still request separate passes. Ordered
  offers retain their slots, but eligibility still reconciles the guest
  list each assignment pass. Chef priority sorting and contested sink
  checks remain. The entire simulation has no proven linear bound.
* Retirement of historical references, queue reconciliation, peer lists and
  eligibility still have costs outside the controlled comparisons. Presentation
  ordering counters include 36 sorts at G30 across setup and sampling on both
  builds. Neither repeated destination calls nor overall sorting disappeared.
* Retained presentation reuses sampled poses, stance solutions and dining
  state. Motion, contact checks, row order and native layer submission
  remain significant. No new actor collision policy or animation throttling.
* Separate state replays matched all 150 frames at 52 and 104. Normal and
  zoom capture hashes matched all 150 frames each within the same renderer.
  These are scoped witnesses. Independent visual, CPU-only and ARM
  qualification remain open. The 64-ring limit is unchanged.

## Previous retained and routing report

Draft #557 runtime 688f6d600e484e486a7c5ba8517f7f0e054f13dd on Main
2ed4b3050c649f76729a8dbd683d0189b4638ff6. Inactive. See [selection and rollback](production.md),
[measurement rules](INTEGRITY.md) and [previous report](https://github.com/yiyousiow000814/little-leaf/blob/58349accf89c59d15cbc55dc0a4ea1fe73e00ec4/tools/diagnostics/asset_stage/costs.md).
Windows RTX 3090, OpenGL 595.97, Godot 4.6.3, 1360 × 880 uncapped, VSync off.
Each run has an isolated profile. No capture in timing. Single samples per configuration
are diagnostic, without independent visual qualification.

## Open service

300 real seconds per arm with native Main, precomputed routing and nested event timers
in both renderers. Counts mean actors at opening. Simulation and guest populations
evolve independently. Labels O and T denote original and texture. Percentiles and max
are milliseconds. Lows are FPS, streak is seconds continuously below 60 FPS.
Late counts use thresholds of 14.17, 16.67, 33.33, 50 and 100 ms in that order.

| Start | FPS | P50 | P95 | P99 | P99.9 | 1% low | 0.1% low | Max | Streak | Calls | Primitives | Late counts |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 6 O | 35.10 | 27.86 | 37.08 | 42.99 | 51.08 | 21.57 | 18.09 | 69.69 | 300.03 | 700.75 | 215082.69 | 10531 / 10531 / 1575 / 13 / 0 |
| 6 T | 140.36 | 6.72 | 9.76 | 12.17 | 20.70 | 59.57 | 23.15 | 132.29 | 0.14 | 232.96 | 3474.82 | 151 / 73 / 20 / 12 / 4 |
| 52 O | 14.19 | 66.86 | 95.87 | 111.35 | 136.32 | 8.24 | 6.90 | 157.39 | 300.05 | 2432.11 | 423809.07 | 4258 / 4258 / 4258 / 4258 / 148 |
| 52 T | 52.74 | 18.44 | 23.78 | 27.61 | 38.39 | 31.21 | 21.35 | 63.39 | 48.73 | 593.92 | 10038.08 | 15821 / 13376 / 37 / 4 / 0 |
| 104 O | 9.43 | 101.73 | 145.14 | 166.92 | 188.57 | 5.68 | 5.29 | 189.05 | 300.06 | 4149.64 | 599368.51 | 2830 / 2830 / 2830 / 2830 / 1518 |
| 104 T | 29.13 | 33.64 | 41.76 | 47.32 | 57.23 | 19.00 | 14.37 | 97.22 | 300.01 | 799.05 | 11221.49 | 8738 / 8738 / 4675 / 47 / 0 |

All arms observed ordering, cooking, serving, eating, payment, cleaning and turnover.
Payments O/T were 3/3, 11/11 and 10/9. New arrivals were 3/3, 19/19 and 16/16.
104 O advanced 296.32 simulation seconds, 104 T advanced 300.00. No focus loss.
All T runs recorded zero legacy and fallback counts, no further layout builds or fixed
bindings and one live update per frame. Dirty updates include changed dining poses.
The 52 T inventory kept 230 fixed nodes over 15,822 frames.

* 6 T fell from 160.3 FPS in the first 30 seconds to 131.5 at 150–180 s and ended
  at 135.6. Mean primitives rose from 2,650 to 3,891. Draw interval means stayed
  between 2.31 and 2.46 ms across these windows. The earlier 113.21 and 98.26
  fixed repeats had identical construction counts and endpoints. Variation is
  unresolved. Ticks 5868, 6017 and 13862 spent 109, 101 and 128 ms in draw.
  Tick 18044 spent 66 ms in Main and 34 ms outside named scopes.
* 52 T peaked at tick 11977 with 50.94 ms in draw. In the previous retained
  diagnostic, simultaneous departures at approximately 120 s cost up to 39.11 ms
  in guest_access_for and 33.06 ms in _departure_distances. Maxima are now
  4.29 and 0 ms. Litter spawn at about 124 s fell from 103.24 to 12.28 ms
  (ticks 5543 and 6535 respectively). Floor clearance samples now read installed
  occupancy. Earlier diagnostic runs overlapped separate checks near the end.
* 104 T peaked at tick 6009 with 64.46 ms in Main. No 100 ms frame in this run.
  This leaves non-navigation work unresolved. Draw intervals include waiting.

## Fixed pressure and the 33-frame sequence

The historical subclass bypassed the stock scoped tree guard. At speed 1.8
cells/s and 60 simulation ticks/s a moving idle chef crossed a cell roughly
every 33 ticks. The 16-origin pool was saturated. Main._process → _animate_staff
→ _staff_idle_cell → _idle_scoped_static_path → _path_for_geometry →
_build_static_service_path → CafeModel.path_between. On frame 72 chef 34
went from (10,2) toward (12,3). The scan added 132 paths (2934 to 3066),
98.72 ms inclusive, 97.49 ms in path_between. Native Main already avoided
that subclass penalty. Its earlier two maxima were 76.43 and 73.47 ms.

| Historical controller | Frame 5 | 6 | 39 | 72 | 105 |
|---|---:|---:|---:|---:|---:|
| Earlier texture, ms |147.78|135.54|124.21|119.65|108.71|
| Retained with routes, ms |39.20|39.95|33.28|32.46|31.02|

Native Main, same retained stage, 48 warmup + 150 measured frames, fixed 60
simulation. The separate replay matched worker position, waypoints, cursor,
job and station state plus guest phase, position, time and payment for every
frame of both sizes. The 52 sample submitted 7,617 primitives and 538 calls
on average, about 98.32% below the historical 454,435 primitives. The 3,192
prototype remains a reference with incomplete coverage.

| Actors | Routes | FPS | P50 ms | P95 ms | P99 ms | Max ms |
|---|---|---:|---:|---:|---:|---:|
|52|old|49.81|19.46|24.55|26.79|28.43|
|52|table|50.14|19.57|24.98|26.44|27.41|
|104|old|23.99|40.78|50.07|59.86|62.37|
|104|table|29.79|33.42|38.57|41.64|41.74|

Cold preparation took 41.37 and 43.00 ms respectively. Two 324² packed
tables use 839,808 bytes excluding neighbours, workfaces and metadata.
Guest and service share a profile here. A different solid mask costs one
extra 419,904-byte table. Zero reported fallback searches or additional
builds. Legacy paths/origins stayed at 48/1 and 100/1 after warmup.

Separate deep trace, mean exclusive ms. The staff row excludes named child
scopes. Cafe preparation was 5.235 ms on the earlier native trace (original
owner reference 5.775). Changing the timer boundaries prevents treating
this as an isolated speedup from one function.

| Scope | 52 old | 52 table | 104 old | 104 table |
|---|---:|---:|---:|---:|
| Staff self |2.024|1.892|4.297|4.105|
| Idle |0.431|0.307|2.900|1.111|
| Job assignment |0.362|0.076|5.026|0.414|
| Destination |1.836|1.429|3.568|2.667|
| Staff route |0.120|0.000|0.431|0.001|
| Retained presentation self |3.772|3.851|5.904|6.141|

At 52, draw residual was 3.317 ms, native character painting 2.003,
motion 1.279, outside targeted scripts 1.170 and character dispatch 0.903.
Dispatch plus paint in the timing run was 3.642 ms. Character, traversal,
staff and complete pressure frame targets remain open. Do not activate.
The 52 texture repeat matched 150 frame hashes. The three pre-retention
comparisons retained 4,205 pose calls, 43,838 layers and 3,300 rings
across each sequence. No channel difference over 30 at the sampled frames
outside the FPS readout. The seam detector rejected both injected gaps.
Independent picking, occlusion, zoom, authoring and platform review remain open.

## Sustained run identities

~~~
6 O  4cdad7d2e69f9b73fc7ea94fbadc7631
6 T  84a7cc3d7c6b3a5665f52578432c7fa2
52 O  9fcfc511e5dc0525584cbd58a9d7f4a3
52 T  2ca8bed934f1f6fa5886c21dcbf8cb8b
104 O  f47f7855f6d1361bdf77ccca7e26eeaa
104 T  dcba400e29de526f85e605fe244f1ac4
2ed4b3050c649f76729a8dbd683d0189b4638ff6/77514c4956ecd526a1458f32ea62872fb6e54b62a66e7fb45aa6e680ad334409/native-5e378fb5b54120a44de2f8a4fd5c5258ebe691e3cab86791028907b3d5c964ba
cafe_planes.bin 7808948f6d94e98008e84e2b223dc2a54de2f754ade9670b3ac038bcd4b51164
steam.bin 59f0c9bbd982fcffd3a2a899cc1a4b29837dc40ad24983156044bf0c1361e5d5
terrain.bin 01a816cc924f8820fdc6dff8b7eaf229dead6648dc55e67e4164381d6d653388
traffic.bin b6bc0e851ffe1018ac215c32b93992a43f46f67be354d717591cf38242167e28
~~~
