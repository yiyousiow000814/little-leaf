# Live texture renderer costs

Main 58580b8 contains inactive terrain (#584) and shared frames (#587).
Draft #557 keeps the original renderer selected. See [rollback](production.md)
and [admission](INTEGRITY.md). No owner-approved replacement reference yet.

## Matched Windows diagnostics

Runtime b31b7c3, Main plus candidate hooks in both arms. Stage
`58580b8f3ac24543523fbdddf075fc44f6ffba1f/2c33af0c1a673fef963ca962a3605b3310f40b4ddb2b991aafc4f94fb12bfa29`.
Traffic and sprite pack SHA-256 `206a17bfe7e789226d7f7c264b6f4bfe541e14009aa01865ecf6004e315f1c3c`.
Terrain SHA-256 `01a816cc924f8820fdc6dff8b7eaf229dead6648dc55e67e4164381d6d653388`.
Godot 4.6.3 OpenGL, RTX 3090, 1360 × 880, VSync off, fixed simulation 60.
Isolated launches in texture, original, original, texture order, 48 warmup
and 150 timed frames each. Complete-frame nearest ranks, mean calls and
primitives. The 104-actor row is a single scaling diagnostic.

| Actors and renderer | FPS | P50 ms | P95 ms | P99 ms | >14.17 ms | Calls | Primitives |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6 original | 46.74 | 20.980 | 26.292 | 29.445 | 300/300 | 616.06 | 204988.69 |
| 6 texture | 105.20 | 9.013 | 12.488 | 15.714 | 7/300 | 209.59 | 2769.42 |
| 52 original | 14.32 | 68.791 | 83.901 | 90.037 | 300/300 | 3021.13 | 454435.20 |
| 52 texture | 34.64 | 28.339 | 33.513 | 35.865 | 300/300 | 567.43 | 7614.13 |
| 104 texture | 18.35 | 51.705 | 64.144 | 133.625 | 150/150 | 834.27 | 9123.08 |

[Starting measurements and historical replays](https://github.com/yiyousiow000814/little-leaf/blob/40190903d95c9f64758222c5e05fd9948f1f993b/tools/diagnostics/asset_stage/costs.md).
QE reduced 454,434 primitives to 3,192 (99.30%) with partial coverage.
Live pressure retains 98.32%, peaking at 9,751 primitives and 669 calls.
Since 4019090 pressure rose from 31.99 FPS, P95 fell from 36.619 ms
and calls fell from 579.33. Service rose from 101.94 FPS but P95 increased
from 12.219 ms and P99 from 14.044 ms. Controls varied across sessions.
These comparisons do not isolate individual changes.

## Work removed and coverage per pressure launch

- 3953850 reuses seated empty-hand poses across irrelevant reach changes.
  Contacts still update. Callbacks fell from 8,597 to 4,205 and layer
  requests from 87,758 to 43,838. Separate same-pack replays matched for
  both workloads across that optimization. Dispatch and deferred pose
  painting fell from 6.37 to 4.30 ms (6 actors 1.13 ms, 104 actors 9.12 ms).
  Motion, ordering and child submission remain additional costs.
- 3953850 uses retained workstation parts. Tracked stove, sink and beverage
  painter calls fell from 450/150/150 to zero, with the same sprite pass
  counts. Service replaced 150 each. Active item passes rose from 13,650
  to 14,400. Traffic 9,600 and rings 3,300. Warmup-inclusive resident
  builds/bindings/order updates 191/192/106. New measured world shapes 52.
- b31b7c3 clips sink hits to the opening and exports all 24 head variants.
  Four previously absent chef combinations caused 125 painter hits at 104
  actors. Tracked legacy and fallback inventories are now empty for these
  fixtures. The intermediate 483-call result excluded those variants.
  No authored full-body clips were present. Existing layered pose solving,
  unsupported outfits, interactions and layout fallbacks remain in scope
  for review. Counters cannot certify every painter or animation.

## Exclusive pressure time

Separate 150-frame nested wall trace in milliseconds per frame. Instrumentation
adds overhead. Both residuals include work outside the named scopes. The draw
interval can contain native submission, synchronization and waiting. Neither
residual is a measurement of GPU or CPU execution alone.

| Rank | Scope | 4019090 | b31b7c3 |
| ---: | --- | ---: | ---: |
| 1 | Cafe draw and traversal outside children | 5.576 | 5.775 |
| 2 | Staff animation | 4.816 | 4.951 |
| 3 | Outside targeted scripts and draw interval | 3.723 | 3.719 |
| 4 | Pre to post draw residual | 3.531 | 3.446 |
| 5 | Native character painting | 3.798 | 2.072 |
| 6 | Retained node draw | 1.785 | 1.491 |
| 7 | Character dispatch | 1.131 | 1.386 |
| 8 | Motion sampling | 1.321 | 1.351 |
| 9 | Shape submission | 1.749 | 1.118 |
| 10 | Furniture frame selection | 0.940 | 1.116 |

Worst traced frame (index 102) took 47.827 ms, including cafe traversal
8.716, draw residual 7.255 and outside scopes 6.314. Other means include
wall slices 1.014, node configuration 0.897, service tick 0.802,
layer presentation 0.593, order 0.386 and road traffic 0.186.
Prioritize traversal and changed-only actor inputs. Staff motion and service
need joint profiling with their owners before attributing time to navigation.
Walking speed, overlap and service policy are unchanged.

## Evidence boundaries

Each renderer repeated 150/150 frame hashes for both workloads. Cross-renderer
hashes differ throughout. Local consistency does not approve an image.
Wall interiors and injected gaps, staff rings, head and shirt combinations,
station motion and removal have focused tests. Independent picking, contact,
occlusion, placement, artist review and Web/ARM qualification remain open.

The owner evidence package covers earlier 4019090 matched repeats. Fixed-step
recorded/control FPS for service original 41.92/41.94, texture 107.37/98.18,
pressure original 14.45/11.57 and texture 31.14/31.70. Single pairs show
variation, insufficient to assign a stable capture overhead. Real-delta
scripted pressure recordings ran at 15.55 and 33.78 FPS. No recording or
instrumented trace contributes to the table.

Single WSL X11 llvmpipe scaling pair, two raster threads, concurrent QA,
driver unable to change VSync. Original 4.70 FPS, P50/95/99
205.301/289.631/388.496 ms, 3021 calls and 454433 primitives. Texture
10.32 FPS, 94.043/134.436/146.245 ms, 567 calls, 7613 primitives and
8.32 ms dispatch plus pose paint. Both late 150/150. Diagnostic only.
