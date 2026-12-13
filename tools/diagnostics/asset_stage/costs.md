# Bundled geometry cost ledger

**Hold Draft #557.** Original selected. Windows 13 December 2026. A = `39dbd2ee08153521e0ca7716ac1f55df6ef17962`, B = `c52fb1668802d7cef54acbfc76f8029d78017ac0`. C = `b0dffd1b7df7a71be1280efb3ebff89b232fbf5d`, llvmpipe correction. All use bundled mode. Windows timings are A and B. [Earlier controls and raw samples](https://github.com/yiyousiow000814/little-leaf/pull/557#issuecomment-7666843305) · [Reproduction](production.md) · [Admission](INTEGRITY.md).

## Complete frames

Godot 4.6.3 GL compatibility on RTX 3090, 1360×880. Fixed 1/60 simulation, VSync off, live controller, 1,440-step service lead-in. Fresh A B B A launches per workload. 48 warm then 150 timed, 300 per row. Midpoint median, nearest-rank tails in ms. Pre, draw interval, post-to-start gap and counts are means. Last column counts frames over 14.17 ms. No image readback, nested tracing or suppressed layers during timing.

| Scene | P50 | P95 | P99 | Mean | Pre | Draw | Gap | Calls | Primitives | Late |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Service A |14.939|20.213|22.160|15.605|12.022|3.526|0.057|580|74790|205|
| Service B |16.215|19.899|22.331|16.472|12.718|3.688|0.066|580|74790|279|
| 52 A |40.850|52.807|57.758|42.221|35.962|6.186|0.073|1853|281500|300|
| 52 B |39.562|51.551|58.892|41.143|34.907|6.165|0.071|1853|281500|300|
| 104 A |74.121|90.209|151.121|76.708|67.206|9.419|0.083|3069|401648|300|
| 104 B |74.360|91.177|154.452|76.777|67.144|9.550|0.083|3069|401648|300|

* Service P95 in execution order was 21.586 / 19.816 / 20.109 / 16.474. The last control averaged 11.07 pre and 3.26 draw versus 12.97 and 3.79 in the first. No joined shoes in service. Keep the median, mean, P99 and late-frame regressions. The first standalone A launch at 19.130 P95 is excluded.
* Pressure P95 was 55.082 / 56.761 / 48.215 / 50.481. One direction regressed. B's second pass at offset 27 spent 20.7 ms between pre and post draw. Pressure mean fell 1.079 ms, P99 rose 1.134 ms. At 104 the corresponding P95s were 90.209 / 90.466 / 91.276 / 92.738. The 104 control has no independent witness contract.
* [Moon handoff](https://github.com/yiyousiow000814/little-leaf/pull/557#issuecomment-7666547256) remains applicable. At 104, offsets 4 and 5 took 150–183 ms in all four launches, mostly before draw. At offsets 4, 5, 38, 71 a separate trace spent 86.62 / 98.07 / 70.60 / 69.94 ms A and 83.31 / 80.67 / 70.15 / 75.14 ms B in `_staff_idle_cell` self. Leave idle selection, navigation, clearance and service ownership there.

## Software control

Linux X11 Xvfb, Mesa 25.2.8 llvmpipe LLVM 20.1.2, two workers. Same stages, separately imported. The driver warned that it cannot change VSync. These are within-device diagnostics only. All 1,200 intervals missed budget. Service averaged 580 calls and 74,790 primitives and pressure 1,853 and 281,500 in both builds.

| Scene | P50 | P95 | P99 | Mean | Pre | Draw |
|---|---:|---:|---:|---:|---:|---:|
| Service A |39.607|45.988|48.960|40.240|12.648|27.476|
| Service B |38.834|44.856|50.843|39.544|12.413|27.022|
| 52 A |77.522|88.080|94.619|78.050|35.453|42.487|
| 52 B |77.597|87.138|92.528|78.037|35.192|42.734|

The software draw interval alone exceeds the entire frame target. Service P99 regressed. Treat the 0.013 ms pressure mean difference as unresolved.

### Software parity correction

On llvmpipe, bundled A and B matched each other on all 300 motion frames but differed from original on 79/150 service and 62/150 pressure frames. All three pressure checkpoints matched, showing why the full sequence matters. At service tick 197 the three differing pixels were on tree-shadow edges, maximum channel delta one.

In a visual-only B copy, restoring the scalable shadow path cleared service and reduced pressure to offset 130 alone. At tick 178 pixel (860,358) changed from RGB (153,142,110) to (152,142,110). The packets control had the same sequence. Restoring original limb caps alongside shadows left offset 130 unchanged. Restoring original footwear instead cleared it. C selects those two source paths once at setup on llvmpipe. No device-wide acceptance is inferred.

Fresh B C C B launches, same software settings. Do not pool with the first experiment. The cost of the correction includes the original shader mesh builds and separate shoe commands. Both B and C missed the frame target in all 300 frames of each scene.

| Scene | P50 | P95 | P99 | Mean | Pre | Draw | Calls | Primitives |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Service B |38.388|43.838|48.229|39.171|12.256|26.808|580|74790|
| Service C |41.126|46.981|51.268|41.515|13.998|27.399|580|74805|
| 52 B |77.474|90.828|95.539|78.846|35.496|43.236|1853|281500|
| 52 C |79.252|90.731|95.508|79.523|36.116|43.298|2164|281426|

Separate software traces, ms/frame. Service B → C rig 1.971 → 2.036, preparation 0.466 → 0.489, world 3.396 → 4.710, residual 3.748 → 3.903. Pressure rig 4.924 → 5.024, preparation 2.779 → 2.791, world 8.984 → 9.857, residual 7.863 → 7.781. Child builds unchanged at 11 service and 263 pressure. No joined or compiled shoe submissions or projected shadow reuse/builds on C here.

| Pressure self, ranked by software C | B | C |
|---|---:|---:|
| Footwear |1.216|1.436|
| Floor mess surface |1.419|1.411|
| Pointer |1.282|1.257|
| Service destination (Moon) |1.184|1.159|
| Rig presentation |1.143|1.118|
| Furniture binding |1.034|1.030|
| Original AA loop |0.705|0.956|
| Native world shape submission |0.917|0.909|
| Wall slices |0.906|0.895|
| Native configuration |0.893|0.870|

## Windows exclusive costs at 52

Separate instrumented launches. Mean calls and exclusive elapsed ms/frame, ranked by B. Self excludes timed descendants and can include stalls. Absolute times are perturbed. Rounded ties share rank.

| Scope | Calls B | A | B |
|---|---:|---:|---:|
| Footwear |54.37|1.222|1.245|
| Service destination (Moon) |43.83|1.231|1.206|
| Rig presentation |27.19|1.237|1.161|
| Furniture binding |96|1.159|1.065|
| Shape draw via callv |224.52|1.133|1.048|
| Triangle submission |127.01|1.123|1.019|
| Wall slices |84|1.015|0.921|
| Original AA loop |25.67|0.876|0.841|
| Artist callback |119.84|0.885|0.830|
| Furniture paint |6|0.873|0.830|

Rig and character preparation are separate inclusive scopes. World is illustrated draw less character preparation, ground rings, messes, bubbles and walls. Timers sum all exclusive scopes. Residual = pre − timers − camera, including unwrapped script, native work, waits and recording overhead. Builds count only new children at the painter cursor over 150 frames, peak in parentheses.

| Scene | Rig | Prep | World | Pre | Timers | Camera | Residual | Builds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Service A |2.065|0.446|3.203|17.589|13.141|0.266|4.183|16 (9)|
| Service B |1.912|0.413|2.918|16.289|12.166|0.251|3.873|11 (9)|
| 52 A |5.309|2.597|9.908|49.380|39.806|0.698|8.877|611 (49)|
| 52 B |5.009|2.450|8.830|45.957|37.177|0.663|8.117|263 (34)|
| 104 A |13.659|5.234|13.988|95.158|78.872|0.747|15.539|1618 (94)|
| 104 B |12.797|4.865|12.174|86.510|72.095|0.691|13.724|403 (34)|

### Separate Windows CPU samples

Two additional launches per arm per scene in A B B A order. Times in ms/frame from first-thread counter deltas. Private MiB is the largest process sample inside measurement. An earlier collector attempt exited before recording thread deltas and is excluded.

| Scene | Sampled wall | User CPU | Kernel CPU | Wall less thread | Peak MiB |
|---|---:|---:|---:|---:|---:|
| Service A |17.772|15.833|0.417|1.522|593.5|
| Service B |15.691|13.906|0.156|1.629|590.2|
| 52 A |47.080|46.146|0.260|0.674|652.1|
| 52 B |45.295|43.333|0.417|1.545|643.7|

Nearest phase endpoints missed by up to 68.6 ms per 150-frame launch. Pressure is primarily CPU-bound in this sample. Unwrapped on-thread work and timer overhead warrant investigation before assigning 8.117 ms to waits. The off-thread interval cannot distinguish preemption, driver synchronization and other blocking. The service wall-time direction reversed versus the primary comparison. Keep the two experiments separate.

## Replacement work

* The original artist emits fill, outline and one or two accents. A joined shoe displaced later slots by two or three, replacing shapes with nested body/head nodes and vice versa. Reserve four ordered positions, clearing spare commands. Reuse the exact joined mesh only on consecutive matching slot, paint revision, basis, facing, axis and eligibility. A separate span and viewport-only intervention matched all 150 pressure hashes and built 263 children versus 611 (packets reference 350). Its single P95 was 49.450 versus 48.745. Keep for lifetime stability. Footwear inclusive rose 1.349 → 1.367 ms even as child creation self fell 0.049 → 0.021. More retained spare nodes are a lifetime risk. The 1 ms target remains open even before adding preparation.
* Test existing chair/table snapshots before allocating bindings. Keep depth relocation, camera transforms, changing seat direction, vase point, atlas and edit fallback live. Pressure binding inclusive 2.084 → 1.502 ms. Native configurations fell 352.55 → 262.55 and resident bindings 270.99 → 180.99 per frame. These overlap the inclusive figure. Sorting and 96 admission tests remain.
* Reuse the opaque edge indices of both AA feather strips. A contour of n points now writes n + 4(n+1) vertices instead of n + 6(n+1), preserving every triangle. Projected AA self 0.847 → 0.784, topology 0.178 → 0.158, copy 0.044 → 0.040. Contour inclusive 2.234 → 2.093 including 111 AA loops/frame. Zero dry projection hits for 1,640 builds in pressure. Exact position and feather evaluation remain.
* Frozen B tick 122, restored counts checked. Characters account for 123,676 primitives and 1,016 calls, including 19,356 torso and 9,514 apparel primitives. Other marginal groups include traffic 31,434, bubbles 20,670, grass 17,520 and furniture 14,820. Groups overlap. 13,665 grass triangles and 8,514 contour triangles lie outside the viewport. Holding the retained grass window fixed, shrinking 72-index groups to 12 would cut 52,560 → 40,932 submitted indices but raise region tests 1,626 → 9,756. Even per-triangle tests retain 39,366 indices. Keep the live grouping unchanged. Evaluate the size of the retained window and rebuild cost together.

## Correctness and limits

All eight Windows service and 52 timing receipts passed local triplet checks. Two B moving replays and one zoom sweep per scene matched original at all 900 FPS-masked frame positions. B known probes were 186 / 204 service and 1,098 / 852 pressure for motion / zoom, zero missing, extra or unknown. Two 150-frame baseline replays per scene also matched the previous sequence digests. The 52 tick 122 pair was inspected at native size. C matched original on 300/300 llvmpipe motion frames and 600/600 Windows motion and zoom frames. Windows C sequences also matched B with zero unknown, missing or unexpected probes. Timed-only defects remain possible. No new Windows timing claim for C.

Native cleanup passed 287 checks per arm. All 24 image/pick samples matched at 1,218 points each. Expanded indexed AA triangles match the original positions and colors in the new two-width test. Three canonical atlases regenerated exactly on X11 llvmpipe, nine PNG decodes matched. Separate CPU page checks matched 63/63 crops across four pages and 75/75 across fifteen, including catalog order, pivots, scale, integer bounds and exact padded RGBA against loose sprites. This isolates packing only. The optional 75-sprite path remains excluded. The [prior failure](https://github.com/yiyousiow000814/little-leaf/pull/557#issuecomment-7666843305) still requires layer-local source, pivot, order and sampling work. No tolerance change.

Independent admission and negative controls, extended memory, edited layouts, all contacts and releases, browser and hardware ARM remain open. No gameplay, save or default switch change.

### Main compatibility

Main `79660b1f3304e0dff2941016c2199bcd5f2e265d` combined cleanly with A. B's evidence update and #560 now conflict in the manifest and Storage rollback history. In an isolated C plus Main preview, take Main's versions of both evidence files before replay. Input tree `66f9d860e088ec7d88015de8e5bc009d95f52f4c`, canonical receipt SHA256 `ce0acb13c7d4701c58cb83d1184c5ee06bf8cae0f0d483ae0b1b74d600d70944`. Only illustrated_cafe.gd changed among 86 producers. All three references matched. Appending that proof over Main passed atlas verification, 193 geometry tests and 23 review tests with one skip in the preview. Neither branch was reconciled. Regenerate and review for any changed inputs.
