# Live renderer and routing costs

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
