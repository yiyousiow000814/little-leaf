# Fixed trajectory isolation at 2617a2f

The primary recoverable cost is preparing live character layers. With 104 actors the recorded Sprite2D scene averaged 5.12 ms. Restoring full presentation added 20.05 ms including 18.27 ms before draw. Restoring Main simulation and UI added another 8.16 ms. On llvmpipe the draw interval alone averaged 16.32 ms for sprites. CPU savings still matter there, but the 14.17 ms target needs separate renderer work.

## Two passes per configuration

Godot 4.6.3, 1360 × 880, fixed 60 Hz simulation, uncapped, 48 warmup and 150 measured frames per pass. Same 30 guests, layout, pan and zoom. Windows RTX 3090 and Linux Xvfb llvmpipe with four raster threads used the same tapes. Columns show individual rates and P95s, then means in ms. Pre-draw includes work outside the instrumented scripts. Draw spans pre to post draw including waits. Native CPU setup is a subset in microseconds. No GPU timestamp was collected.

| Host / actors | Work | FPS | P95 ms | Frame | Pre-draw | Draw | Setup µs | Calls | Primitives |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| win 52 | static | 230.84 / 307.68 | 6.36 / 5.13 | 3.79 | 2.05 | 1.74 | 2.72 | 269.88 | 5278.95 |
| win 52 | simulation | 130.17 / 114.47 | 9.73 / 11.04 | 8.21 | 6.12 | 2.09 | 4.50 | 267.05 | 5267.47 |
| win 52 | backdrop | 300.99 / 283.25 | 4.07 / 4.75 | 3.43 | 2.31 | 1.12 | 4.95 | 269.41 | 5279.81 |
| win 52 | sprites | 218.98 / 184.52 | 6.48 / 7.61 | 4.99 | 2.80 | 2.19 | 5.91 | 314.22 | 5383.94 |
| win 52 | presentation | 65.81 / 66.47 | 19.36 / 19.86 | 15.12 | 11.88 | 3.24 | 6.41 | 537.73 | 7617.01 |
| win 52 | complete | 49.53 / 55.25 | 24.31 / 22.47 | 19.14 | 15.81 | 3.34 | 7.12 | 537.73 | 7617.01 |
| win 104 | static | 235.29 / 222.13 | 6.11 / 6.25 | 4.38 | 2.10 | 2.28 | 2.65 | 269.88 | 5278.83 |
| win 104 | simulation | 75.15 / 74.03 | 16.94 / 17.66 | 13.41 | 10.86 | 2.54 | 6.27 | 267.05 | 5266.79 |
| win 104 | backdrop | 261.16 / 269.49 | 4.70 / 4.95 | 3.77 | 2.34 | 1.43 | 3.95 | 269.41 | 5279.13 |
| win 104 | sprites | 196.34 / 194.21 | 6.36 / 6.17 | 5.12 | 3.08 | 2.04 | 6.06 | 342.06 | 5487.13 |
| win 104 | presentation | 40.37 / 39.12 | 31.25 / 31.25 | 25.17 | 21.35 | 3.82 | 7.44 | 701.90 | 9125.96 |
| win 104 | complete | 29.83 / 30.20 | 42.28 / 41.14 | 33.32 | 29.50 | 3.82 | 8.70 | 701.90 | 9125.96 |
| linux 104 | sprites | 49.34 / 48.25 | 23.79 / 25.11 | 20.50 | 4.18 | 16.32 | 15.49 | 342.06 | 5487.13 |
| linux 104 | presentation | 25.43 / 25.02 | 42.91 / 45.44 | 39.65 | 21.80 | 17.84 | 8.84 | 701.90 | 9125.96 |
| linux 104 | complete | 20.57 / 20.85 | 55.38 / 53.46 | 48.29 | 30.04 | 18.26 | 9.78 | 701.90 | 9125.96 |

Subtracting the moving backdrop gives 1.35 ms for 104 cafe sprites, about 13 µs per actor including 7 µs before draw. At 52 the estimate is 30 µs including 10 µs before draw. Draw variability exceeds the difference between the two sprite populations. These estimates cannot establish a scaling law. Full presentation above the sprites costs 195 and 193 µs per actor respectively at 52 and 104.

## Exclusive CPU evidence

Separate Windows presentation traces include timer overhead. Times cover all calls per frame. The native character painter includes pose work, transforms and texture preparation. It does not measure the solver alone.

| Scope | 52 ms | 104 ms |
|---|---:|---:|
| asset_cafe._paint_native_character | 2.099 | 4.556 |
| pre to post draw residual | 3.392 | 3.791 |
| illustrated_cafe._paint_rows | 2.307 | 3.592 |
| illustrated_cafe.update_motion | 1.529 | 3.107 |
| asset_cafe.character | 1.001 | 2.029 |
| outside targeted scripts | 1.731 | 1.815 |
| cafe_native_draw_node.submit_shape | 0.548 | 1.186 |
| asset_cafe._present_live | 1.117 | 1.135 |
| cafe_native_draw_node.configure | 0.498 | 1.109 |
| cafe_shape_2d.configure | 0.477 | 0.926 |
| cafe_native_draw_node._draw | 0.337 | 0.742 |
| illustrated_cafe._append_people | 0.356 | 0.681 |
| illustrated_cafe._draw_staff_ground_rings | 0.172 | 0.472 |
| ambient_road_traffic.draw | 0.289 | 0.311 |
| asset_cafe._present_people | 0.097 | 0.230 |
| asset_cafe.painter_order | 0.072 | 0.202 |
| cafe_shape_2d._draw | 0.224 | 0.198 |
| asset_cafe._present_station | 0.133 | 0.190 |
| asset_cafe._refresh_dining | 0.083 | 0.084 |
| illustrated_cafe._finish_native_objects | 0.033 | 0.060 |
| asset_terrain.update | 0.013 | 0.015 |

## Interpretation and checks

The 104 sprite pass submitted all 15,600 bodies, 15,496 changed transforms, 1,887 order changes and 1,349 ambient draws. Its 10,515 diagnostic poses fit 42 RGBA pages of 2048 × 2048. The 52 pass used 4,236 poses and 17 pages. Playback omits actor UI and rings and cannot substitute for the game. No split reach happened in these short routes. The four moving Windows arms matched the reference worker and guest state digests for 150/150 frames at each population. Full replay and live gameplay matched below the top 170 pixels at frames 0, 74 and 149. These checks do not establish long-shift service or interaction acceptance.

Reproduce with [the isolation protocol](INTEGRITY.md#fixed-trajectory-isolation-for-557) on the runtime at 2617a2f. The original measurement generator is at 951e32b. For the new runtime use the updated collector. Never use the large recorded atlases as production assets. Moon's authored clips should provide reusable body, clothing, equipment and reach planes with synchronized timing and anchors. The retained actor path must preserve mixed prop order and alpha picking while that coverage is incomplete.
