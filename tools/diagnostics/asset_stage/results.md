# Historical Q screening · #528 / #557

See the [current qualification ledger](qualification.md). This record preserves the earlier game revision and its original conclusions.

Measured controller a03bbfe, Main game fa37d18c (a052f86). Godot 4.6.3 Compatibility, 1360 × 880, seed 13017. Synthetic saves suppressed. The M control draws the original game through the same driver. E uses the live model with the isolated artwork stage. Each paired scene runs M–E then E–M, 48 warmup and 150 measured post-draw intervals per process. Values average per-process statistics, with nearest-rank percentiles. FPS uses elapsed time. The clock advances in fixed 1/60 s steps. These are short engine screens with incomplete artwork coverage.

## Completed frames

| Surface | Scene | Arm | Median ms | P95 | P99 | FPS | Mean >14.17 ms count / 150 | Peak RSS MiB | Last nonzero RSS MiB |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Windows RTX 3090 | two tables | QLM | 24.24 | 31.68 | 34.83 | 40.14 | 150.00 | 381.92 | 279.39 |
| Windows RTX 3090 | two tables | QLE | 5.53 | 9.57 | 11.50 | 174.76 | 1.50 | 374.87 | 276.31 |
| Windows RTX 3090 | 52 | QM | 73.21 | 92.17 | 97.22 | 13.42 | 150.00 | 488.27 | 212.60 |
| Windows RTX 3090 | 52 | QE | 16.92 | 21.66 | 24.59 | 57.18 | 148.50 | 377.99 | 328.20 |
| Chrome ANGLE D3D11 | two tables | QLM | 26.55 | 31.35 | 33.25 | 37.55 | 150.00 | 1391.45 | 1167.98 |
| Chrome ANGLE D3D11 | two tables | QLE | 4.40 | 6.65 | 8.45 | 212.36 | 0.00 | 1387.77 | 1199.44 |
| Chrome ANGLE D3D11 | 52 | QM | 83.65 | 100.90 | 118.20 | 11.73 | 150.00 | 1391.75 | 1293.63 |
| Chrome ANGLE D3D11 | 52 | QE | 17.15 | 21.40 | 26.35 | 57.25 | 149.00 | 1424.43 | 1312.77 |
| X11 llvmpipe ×2 | two tables | QLM | 60.77 | 82.81 | 102.10 | 16.83 | 150.00 | 653.05 | 605.68 |
| X11 llvmpipe ×2 | two tables | QLE | 21.66 | 25.99 | 28.87 | 45.03 | 150.00 | 653.27 | 616.01 |
| X11 llvmpipe ×2 | 52 | QM | 104.21 | 120.33 | 128.11 | 9.49 | 150.00 | 835.88 | 808.93 |
| X11 llvmpipe ×2 | 52 | QE | 32.63 | 38.56 | 42.73 | 30.13 | 150.00 | 650.76 | 614.43 |

The original two-table software runs varied substantially. Keep both medians (47.31 and 74.23 ms) beside the candidate (21.52 and 21.81 ms). No estimate of a stable speedup is inferred from that spread. Last RSS can include teardown. Software texture switches increased even with fewer triangles. Chrome pressure peak RSS rose about 33 MiB. Memory acceptance remains open.

## Ten measured costs and counts

Means for moving 52 on Windows unless labeled. Time rows 1–9 partition the candidate interval. M groups original scene work inside update. No historical CPU estimates are substituted for current exclusive counters. GPU and allocation counts are nested observations, never added to time.

| Bottleneck | Before | After | Call count or unit | Complexity | Status | Remark |
| --- | --- | --- | --- | --- | --- | --- |
| Other update | 63.610 ms | 8.900 ms | 1 interval | mixed | measured | Includes gameplay, callbacks, renderer work outside the adapter and UI |
| Draw interval | 10.097 ms | 3.131 ms | 1 interval | submission and raster | measured | Includes waiting, no GPU clock |
| Inputs | inside update | 2.726 ms | 1 collection | actors + street sort | measured | Original pose settings and item contacts |
| Rig work | inside update | 1.573 ms | 1 pass | actors × parts | measured | Solve, attachment writes, retirement |
| Order | inside update | 0.208 ms | per admitted layer | neighbors plus engine moves | measured | Static layers retained |
| Traffic | inside update | 0.124 ms | 64 cars | linear | measured | Unchanged parking still baked |
| Camera driver | 0.715 ms | 0.685 ms | 1 path sample | projection | measured | Same path across arms |
| Root projection | inside update | 0.038 ms | 1 parent | one write plus engine propagation | measured | Includes hiding original artist |
| Unaccounted gap | 0.116 ms | 0.107 ms | 1 interval | mixed | measured | Outside the two signals |
| Swap-thread allocations | 144448 | 31058 | calls/frame | allocator traffic | sampled | llvmpipe intercepted libc calls, excludes workers |

## Submission and scaling

| Surface | Arm | Draw calls | Engine primitives | Visible CanvasItems at warmup | Input ms | Rig ms | Order ms | Draw interval ms | Gap ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Windows RTX 3090 | QLM | 616.06 | 204988.69 | 705.00 | 0.00 | 0.00 | 0.00 | 4.56 | 0.10 |
| Windows RTX 3090 | QLE | 209.18 | 1889.60 | 267.00 | 0.54 | 0.54 | 0.05 | 2.16 | 0.08 |
| Windows RTX 3090 | QM | 3021.13 | 454435.20 | 3257.00 | 0.00 | 0.00 | 0.00 | 10.10 | 0.12 |
| Windows RTX 3090 | QE | 666.79 | 3191.81 | 996.00 | 2.73 | 1.57 | 0.21 | 3.13 | 0.11 |
| Windows RTX 3090 | D13 | 293.00 | 700.91 | 370.00 | 0.00 | 0.19 | 0.02 | 1.05 | 0.04 |
| Windows RTX 3090 | D26 | 388.00 | 986.91 | 526.00 | 0.00 | 0.31 | 0.03 | 1.08 | 0.05 |
| Windows RTX 3090 | D | 586.98 | 1576.75 | 859.00 | 0.00 | 1.40 | 0.17 | 1.96 | 0.06 |
| Windows RTX 3090 | D104 | 953.95 | 2738.59 | 1504.00 | 0.00 | 2.42 | 0.34 | 2.98 | 0.08 |
| Chrome ANGLE D3D11 | QLM | 616.06 | 204988.69 | 705.00 | 0.00 | 0.00 | 0.00 | 7.83 | 0.51 |
| Chrome ANGLE D3D11 | QLE | 209.18 | 1889.60 | 267.00 | 0.46 | 0.47 | 0.04 | 1.31 | 0.25 |
| Chrome ANGLE D3D11 | QM | 3021.13 | 454434.80 | 3257.00 | 0.00 | 0.00 | 0.00 | 26.04 | 0.69 |
| Chrome ANGLE D3D11 | QE | 666.79 | 3191.81 | 996.00 | 2.62 | 1.55 | 0.21 | 3.28 | 0.51 |
| Chrome ANGLE D3D11 | D13 | 293.00 | 700.91 | 370.00 | 0.00 | 0.20 | 0.03 | 1.42 | 0.17 |
| Chrome ANGLE D3D11 | D26 | 388.00 | 986.91 | 526.00 | 0.00 | 0.34 | 0.05 | 1.84 | 0.23 |
| Chrome ANGLE D3D11 | D | 586.98 | 1576.75 | 859.00 | 0.00 | 1.42 | 0.20 | 2.77 | 0.36 |
| Chrome ANGLE D3D11 | D104 | 953.95 | 2738.59 | 1504.00 | 0.00 | 2.68 | 0.47 | 3.90 | 0.49 |
| X11 llvmpipe ×2 | QLM | 616.06 | 204988.55 | 705.00 | 0.00 | 0.00 | 0.00 | 38.23 | 0.12 |
| X11 llvmpipe ×2 | QLE | 209.18 | 1887.60 | 267.00 | 0.58 | 0.52 | 0.05 | 17.75 | 0.09 |
| X11 llvmpipe ×2 | QM | 3021.13 | 454433.87 | 3257.00 | 0.00 | 0.00 | 0.00 | 49.97 | 0.08 |
| X11 llvmpipe ×2 | QE | 666.79 | 3191.81 | 996.00 | 2.83 | 1.55 | 0.21 | 18.78 | 0.08 |
| X11 llvmpipe ×2 | D13 | 293.00 | 700.91 | 370.00 | 0.00 | 0.30 | 0.04 | 12.04 | 0.09 |
| X11 llvmpipe ×2 | D26 | 388.00 | 986.91 | 526.00 | 0.00 | 0.45 | 0.05 | 12.19 | 0.08 |
| X11 llvmpipe ×2 | D | 586.98 | 1576.75 | 859.00 | 0.00 | 1.37 | 0.21 | 13.18 | 0.08 |
| X11 llvmpipe ×2 | D104 | 953.95 | 2738.59 | 1504.00 | 0.00 | 2.58 | 0.46 | 14.86 | 0.08 |

D is a single fixed-view replay process per population. D13 and D26 are seated-heavy prefixes. D104 duplicates a translated cast. No service simulation runs in D. Counts include the HUD when present. Compare only matched scenes. Browser RSS sums child processes and may count shared pages multiple times.

## Replay frame distribution

| Surface | Cast | Median ms | P95 | P99 | FPS |
| --- | --- | --- | --- | --- | --- |
| sw | 52 | 14.747 | 17.505 | 19.906 | 66.189 |
| sw | 104 | 17.931 | 20.573 | 23.534 | 54.613 |
| sw | 13 | 12.479 | 14.382 | 15.984 | 79.011 |
| sw | 26 | 12.666 | 14.903 | 15.905 | 77.197 |
| web | 52 | 4.8 | 6.3 | 7.3 | 203.335 |
| web | 104 | 7.6 | 9.4 | 10.3 | 128.568 |
| web | 13 | 1.8 | 2.3 | 2.7 | 536.289 |
| web | 26 | 2.3 | 3.3 | 4.4 | 394.425 |
| win | 52 | 3.596 | 5.386 | 6.137 | 261.859 |
| win | 104 | 5.875 | 8.228 | 9.561 | 163.875 |
| win | 13 | 1.314 | 1.902 | 2.223 | 739.186 |
| win | 26 | 1.436 | 2.385 | 3.498 | 636.994 |

## Software counters

| Arm | GL draws | Triangles | Texture switches | Buffer upload ms | Buffer map ms | Alloc calls | Requested bytes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| QLM | 617.06 | 204990.55 | 199.70 | 20.38 | 0.01 | 51734.78 | 87345809.22 |
| QLE | 210.18 | 1889.60 | 443.25 | 12.87 | 0.00 | 5192.06 | 11453162.28 |
| QM | 3022.13 | 454435.87 | 798.75 | 8.67 | 0.01 | 144447.67 | 258992946.53 |
| QE | 667.79 | 3193.81 | 775.67 | 12.77 | 0.00 | 31057.86 | 22394284.23 |

The Linux process runs under Xvfb with two llvmpipe workers. GL and allocator counters come from the swap thread. Wall time in a buffer call can include queued work. Counts differ from Godot monitors, including the final copy. The software surface does not qualify an actual low-end device.

## Fixed-view comparison and visual diagnosis

The earlier fixed-view pressure medians for Windows / Chrome / software were 39.53 / 47.85 / 76.75 ms on the original, 14.45 / 14.95 / 27.45 on b44cea4 and 26.22 / 27.00 / 66.94 on the #504 control. The #553 software-only control measured 72.98 ms. Those arms cannot supply matched moving-camera comparisons.

For fixed frames 48, 122 and 197, the incremental path matched the three prototype samples. Suppression in matched views identified the following subsets of differing pixels. Columns overlap. Street suppression is one-sided because b44cea4 already freezes pedestrians into its backdrop. Residual counts errors outside all four affected areas.

| Tick | Different | Indoor removed | Car removed | Ring removed | Street removed | Residual |
| --- | --- | --- | --- | --- | --- | --- |
| 122 | 73945 | 12712 | 22837 | 1682 | 4445 | 28001 |
| 197 | 64446 | 12620 | 20960 | 1906 | 150 | 23734 |
| 48 | 73885 | 13067 | 22480 | 1630 | 3643 | 28361 |

The camera sweep changes 12.49–15.16% of pressure pixels and 8.05–10.34% in service. Projected walls show seams and transparent texture edges darken. Fine strokes, tools and ground layers still differ. Matched camera inputs, a correct edit ledger or a successful alpha query cannot waive these failures.

Keep the replacement isolated. Full world coverage, expansion, modular wall edges, active station layers, all outfits and actions, certified displayed ownership, long sessions and real devices remain open. The 14.17 ms P95 and 1 ms character targets are unmet under pressure.

## Independent checks

- A pressure validation recorded 12,113 matching inputs over 198 camera changes, up to 11 exterior actors in addition to the indoor scene, six background chunks and no sample outside the loaded extent. Active service recorded 2,096 matching inputs. The two snapshots per matched M/E pair agreed on actor counts, clock, phases, meals served and camera. These checks do not establish equivalent full game state.
- A moving pressure control made 1,636 litter builds. Conservative misses reduced this to 12 builds and 1,624 early rejections on the same path. All 2,704 reference nominations agreed. Click positions affect the count. Removing unused seated reach from the invalidation key reduced pose solves from 11,586 to 6,284, with nine unchanged RGBA samples across V, QV and QLV. HD shared 1,584 split poses with 5,940 endpoint checks and maximum error 0.000126 px.
- Seven bookshelf transactions matched IDs, coordinates, rotation and synthetic balances. Two sprite creations, six writes and one retirement covered purchase, rotation, movement, storage and return. No unrelated static texture or local transform changed. This probe covers model events, not player interaction.
- In follow-up validation two pressure samples differed by 1 and 9 pixels using unstable equal-key sorting. The third matched. Preserving the original static slice rank fixed those differences. The two order paths then matched nine RGBA captures and 353 sampled frontmost layer labels and coordinates. This is an internal comparison. The original game still differs.
- In a separate Windows moving pressure comparison, full sort and z assignment cost 0.931 / 0.938 ms versus 0.186 / 0.212 ms incremental. Full-sort medians were 17.656 / 17.151 ms versus 16.565 / 16.535 ms. P95 was 21.946 / 21.601 versus 20.844 / 20.839 ms. P99 was 26.103 / 22.916 versus 25.137 / 25.859 ms. The second P99 regressed. No tail guarantee.
- The capture-only straight-alpha conversion reduced mean absolute RGB error at moving tick 122 from 1.977 to 0.873 on a 0–255 scale. Exact differences fell from 181,494 to 162,251 pixels. Across all three moving pressure samples 11.33–13.56% still differed. No conversion was enabled for the performance runs.
