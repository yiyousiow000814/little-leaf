# Bundled geometry decision record

Draft #557 • 13 December 2026 • **Hold**. Original remains selected. [Reproduction and switches](production.md). No gameplay, save, pathfinding or art changes.

## Complete frames

Windows 4.6.3 GL compatibility, RTX 3090, 1360×880. Fixed simulation step 1/60, VSync off. Service includes the original 1,440-step lead-in. Two reverse-order blocks per scene, 48 warm then 150 samples per arm. The order was original → packets → bundled, then reversed along with scene order. Each row pools both blocks. Times in ms, median and nearest-rank tails. Pre, render interval and remaining gap are means. Private memory is the maximum process sample within measurement, in MiB.

| Scene / build | P50 | P95 | P99 | Mean | Pre | Draw | Gap | Calls | Primitives | Peak |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Service original |22.661|29.193|34.208|23.104|18.625|4.412|0.067|616|204989|606.3|
| Service packets |17.543|23.475|27.396|18.042|14.187|3.787|0.067|580|74805|596.0|
| Service bundled |17.438|28.652|34.670|19.042|14.647|4.304|0.091|580|74790|589.0|
| 52 original |69.609|90.940|96.406|71.211|61.085|10.044|0.082|3021|454435|751.0|
| 52 packets |48.328|54.736|58.858|48.286|40.795|7.405|0.086|2125|281439|663.5|
| 52 bundled |44.602|52.654|56.342|44.774|38.149|6.538|0.087|1853|281500|653.8|

* Pressure P95 improved in both orders (55.967 → 52.499 and 54.556 → 53.675). Relative to packets, mean fell 3.512 ms and calls fell 272 while primitives **rose 61**. Still 38.484 ms over budget at P95.
* Service P95 changed 24.950 → 31.666 and 23.285 → 19.493. Keep the regression. At bundled offsets 50–62 mean pre/draw went from 25.038/6.373 in block one to 11.316/3.350 in block two at the same 569 calls and 72,777 primitives. Counts cannot explain this split. No eligible joined shoes in ordinary camera service.
* Separate service ABBA repeat, all four timings checked against the same replay pair. P95 22.480 → 17.984 and 22.898 → 21.635. Pooled repeat P50/P95/P99 17.684/22.525/26.662 → 15.580/20.519/23.019. Excluded from the primary comparison above.
* Frozen family probe, marginal primitives/calls with restoration checked. Characters 123602/1281 → 123676/1016 explain the entire 265-call dip in that snapshot (2058 → 1793). Furniture 14820/255, workstations 7172/146, bubbles 20670/180, litter 5483/6, trees 5378/6 and traffic 31434/12 unchanged. Families overlap. Suppression provides no gameplay timing.

## Operation ledger

Each cell is **mean calls per frame / exclusive elapsed ms per frame** in a separate 150-frame instrumented pressure run. Order and historical column follow [the original probe](https://github.com/yiyousiow000814/little-leaf/pull/557#issuecomment-7666078878). P and B use the same updated probes on packets and bundled respectively. Zero means the named path was bypassed. See replacement costs below. Nested timers perturb execution, include any waits and exclude instrumented descendants. Treat small changes as unresolved. Only the combined P → B impact above was measured in complete frames. No per-row frame savings are inferred.

| ID | Scope | Historical | P | B | Invariant and live work | Disposition and follow-up |
|---|---|---:|---:|---:|---|---|
| 01 | Projected joins | 139.26 / 2.002 | 139.26 / 2.018 | 25.67 / 0.878 | Exact radius and projection required. Reuse template and cached positions. Count project.aa with aa.loop below. | Partial, renderer to move rigid projected offsets into verified transforms |
| 02 | Rig footwear | 54.37 / 1.378 | 54.37 / 1.428 | 54.37 / 1.216 | Local contour and accents now share an artist-built shoe for eligible feet. Pose and pivot remain live. | Moving-axis template rejected, six pressure replay differences |
| 03 | Service destination | 43.83 / 1.237 | 43.83 / 1.245 | 43.83 / 1.233 | Query static geometry once per valid state. Check live reservations each decision. | Moon owns clearance and route materialization |
| 04 | Rig presentation | 27.19 / 1.167 | 27.19 / 1.210 | 27.19 / 1.226 | Reuse actor and garment identities. Evaluate moving bones and contacts. | Renderer to separate unresolved pose and attachment writes |
| 05 | Furniture binding | 96 / 1.129 | 96 / 1.146 | 96 / 1.134 | Item and cell indexes survive equal layout, changed row identity rebuilds. | Renderer still needs a change signal before upstream Callable creation |
| 06 | Individual drawing | 225.03 / 1.076 | 225.03 / 1.126 | 225.83 / 1.112 | Eligible shoe parts share a single ordered mesh. | Renderer to replace remaining polylines without changing coverage |
| 07 | AA strips | 139.26 / 1.049 | 139.26 / 1.058 | 25.67 / 0.477 | Reuse strip layouts and tints for projected dry pieces and shadows. | Topology reused, position and feather updates remain |
| 08 | Triangle joins | 241.14 / 1.003 | 241.14 / 1.033 | 102.89 / 0.750 | Rebase each supported index pattern once. Append already offset spans. | Topology reused, variable arrays and original fallback remain |
| 09 | Litter surfaces | 60.53 / 1.001 | 60.53 / 1.022 | 31.09 / 0.750 | Retain source contours per saved piece, project to actual camera. | Unsupported folds and spills stay native, renderer owns further fold compilation |
| 10 | Wall slices | 84 / 0.980 | 84 / 1.017 | 84 / 0.961 | Bind per layout and check camera once per draw. | Projected positions still update on camera change, exact aperture and depth required |
| 11 | Triangle submission | 121.01 / 0.977 | 121.01 / 1.070 | 127.01 / 1.097 | Moving radii use ordered arrays without a new mesh. | Renderer owns extra triangle API cost and retained buffer evaluation |
| 12 | Node configuration | 352.55 / 0.960 | 352.55 / 1.002 | 352.55 / 0.971 | Retain placement separately from paint. Keep deep snapshots. | Shallow-copy experiment rejected due to changed geometry |
| 13 | Bubble shell | 30 / 0.890 | 30 / 0.909 | 0 / 0.000 | Reuse verified command placements by content and anchor. | Dynamic raster mark centers remain, change of scale or style may rebuild |
| 14 | World submission | 238.45 / 0.865 | 238.45 / 0.906 | 238.45 / 0.847 | Reuse actual slot and shape IDs, preserve generation and opacity. | Renderer to eliminate recurring submissions where unchanged |
| 15 | Furniture painting | 6 / 0.844 | 6 / 0.895 | 6 / 0.873 | Keep the shell separate from station payloads and live steam. | Renderer owns remaining dynamic layers and original-to-loose mismatch |
| 16 | Staff animation | 1 / 0.826 | 1 / 0.848 | 1 / 0.851 | Keep motion, arbitration and custody live. | Moon owns repeated idle and destination work |
| 17 | Drawing callbacks | 119.88 / 0.815 | 119.88 / 0.841 | 120.19 / 0.893 | Bypass invariant joins via compiled packets on redraw. | Renderer owns remaining callback setup and native dispatch |
| 18 | Service tick | 1 / 0.813 | 1 / 0.843 | 1 / 0.808 | Continue full service and payroll progression. | Moon owns model and route lifetime changes |
| 19 | Sorted dispatch | 1 / 0.675 | 1 / 0.683 | 1 / 0.661 | Keep the live comparator and tie order, reuse metadata. | Renderer still needs incremental inventory dispatch |
| 20 | Resident binding | 270.99 / 0.636 | 270.99 / 0.659 | 270.99 / 0.492 | Already-current resident skips map replacement and relocation. | Renderer owns remaining identity lookup, live crossings still required |

### Replacement paths and accumulated small costs

| Scope | P | B |
|---|---:|---:|
| `project.aa` | 0 / 0.000 | 111 / 0.852 |
| `project.tri` | 0 / 0.000 | 125.13 / 0.133 |
| `project.topology` | 0 / 0.000 | 111 / 0.172 |
| `project.copy` | 0 / 0.000 | 111 / 0.042 |
| `asset_cafe.append_contour` | 0 / 0.000 | 125.13 / 0.236 |
| `asset_cafe._shadow` | 0 / 0.000 | 6 / 0.094 |
| `asset_cafe._append_dry` | 0 / 0.000 | 7.01 / 0.179 |
| `asset_cafe._dot_bubble` | 0 / 0.000 | 30 / 0.421 |
| `ellipse.miss` | 4.47 / 0.087 | 0 / 0.000 |
| `ellipse.offsets` | 4.47 / 0.128 | 0 / 0.000 |
| `ellipse.upload` | 4.47 / 0.149 | 0 / 0.000 |
| `panel.miss` | 0.01 / 0.000 | 0.01 / 0.000 |
| `node.deep` | 120.65 / 0.318 | 121.32 / 0.312 |
| `shape.deep` | 385.17 / 0.318 | 386.32 / 0.306 |
| `child.build` | 2.33 / 0.029 | 4.07 / 0.046 |

### Instrumented accounting

| Build and scene | Rig incl | Character prep incl | World remainder | Pre | Timers | Camera | Unassigned | Child builds / 150 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| pacWLM | 2.049 | 0.478 | 4.901 | 19.824 | 15.129 | 0.274 | 4.421 | 16 |
| bunWLM | 2.009 | 0.462 | 3.269 | 18.094 | 13.515 | 0.271 | 4.308 | 16 |
| pacWM | 5.107 | 2.672 | 11.32 | 52.544 | 42.516 | 0.701 | 9.327 | 350 |
| bunWM | 5.021 | 2.535 | 9.633 | 48.749 | 39.222 | 0.686 | 8.841 | 611 |

World remainder uses the historical definition, inclusive illustrated draw minus character preparation, ground rings, messes, bubbles and walls. Deferred rig painting is separate. The last three time columns split pre-draw into all nested exclusive timers, camera and residual. Residual includes recording overhead, unwrapped scripts and native work. These timings cannot be substituted into the uninstrumented table.

* Account for shifted costs. Old AA loop plus new projected positions cost 2.018 → 1.730 ms in pressure. Topology, copy, triangle selection and contour dispatch are separate costs. The accelerated dry path retained 12 source recipes with 1,020 uses on replay, including setup. **Zero** projected dry hits across 1,640 builds under camera motion. Per-vertex reprojection and some triangulation remain. Preserve the existing spill and folded-edge painter until equivalent.
* In service, old ellipse misses and mesh uploads each fell from 5.77/frame to zero. Offset/upload/evict self was 0.188/0.126/0.119 ms. The replacement still ran 6.97 projected AA passes/frame for 0.244 ms plus 0.100 ms shadow dispatch. Only 76 exact hits across 1,424 position builds including setup. The next experiment should compare a retained analytic offset against exact nonuniform AA on software before any expansion.
* Pressure child builds regressed 350 → 611. Separate call-site trace attributed the entire +261 to characters. Shape ↔ nested child replacements 88 → 205, body part additions 86 → 189, retained head additions 23 → 46, other actor additions 69 → 87. Both wall paths built 84. Renderer to retain stable per-part spans through footwear eligibility changes. No claim this alone explains the service tail, which had equal builds.
* On a separate bundled Godot GPU trace, periodic CanvasItems reports averaged 0.725 ms service (3 reports) and 1.967 ms pressure (7). Nearest Windows thread samples gave 16.146/43.021 ms main-thread CPU per frame with wall minus main CPU of 2.448/1.637 ms. Endpoints missed by up to 65 ms over 150 frames. This bounds interpretation only. Scheduling, waits and native work remain unresolved. GPU work overlaps CPU. Renderer owner needs matching native symbols and thread wait stacks before assigning the residual.
* Keep 1.8 cells/s, overlap, service and model logic intact. [Moon handoff](https://github.com/yiyousiow000814/little-leaf/pull/557#issuecomment-7666547256) covers 03/16/18 including 104-actor idle selection. Validate carried and released items with the shared picking owner before activation.

## Visual and lifecycle gates

* All 30 primary run identities passed local receipt review. Two fixed-camera-sequence replays and a zoom sweep per scene matched all 150 FPS-masked full-frame fingerprints against original for each candidate. Bundled normal service/pressure had 186/1098 known probes and zoom 204/852, zero unknown or missing. Replays cannot exclude transient defects unique to timing. No independent approval inferred.
* Live native cleanup passed 287 checks per arm, 24 original vs bundled ground image and picking samples with 1,218 points apiece. Page lifecycle and malformed contract tests passed. Long-session memory, arbitrary edited layouts, unsupported contact transitions, Web, software and physical ARM remain open. Peak memory above is limited to the sampled windows.
* Atlas excluded. Historical four-page actual consumption on a34f2e9, motion frames 48/122/197 after FPS mask. Original → loose changed 3306/3683/2579 pixels (max channel 150/136/135). Loose → packed changed 23/7/9 (maximum one each). Both failed across the full 150 frames. Renderer owner must isolate layer-local source coverage and pivots first, then compare normalized page sampling at exact texel centers. No tolerance increase.
* Hold for independent rerun and ordinary stability. Next renderer priorities are real projection reuse, changed-only furniture binding and fewer dynamic rig submissions. The 1 ms rig, 14.17 ms P95 and exploratory 500-call and 5–10k primitive objectives all remain open.
