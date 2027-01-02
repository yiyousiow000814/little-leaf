# A11 + B12 v4 + B50: single author bundle, independent native review

**Status:** Exact author patch staged and static/native headless import checks pass; full game GPU, picture and gameplay acceptance are pending Clarify. The three conditions below are for review only. Do not merge petals-off, and do not split or silently change the authored algorithm.

## Source, base and file scope

- Design source `d8f57fe1` (checklist identifies that version), rechecked on latest #740 `3d5ce93d39dfa99ad561b55047b546088fefa2a6`. [Author instructions](https://github.com/yiyousiow000814/little-leaf/blob/d8f57fe1/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E5%B1%8B%E9%A1%B6%E5%92%8C%E6%A8%B1%E8%8A%B1%E8%BD%A6%E7%AB%99_%E8%A1%A5%E4%B8%81/%E8%AF%B4%E6%98%8E.md). Exact full patch blob `dc8d5a68919baad667df77f7144f26a5fbdfb7d5` unchanged at latest. The author provides one full patch if A11 was not installed, or a different incremental patch if it was. This production base has no A11, so only the full patch is used.
- Initial runtime base `0b8f103e800418d4fda44a13c3c9d3f67a607987`: all 25 original Git blob IDs match the author patch, four expected new paths absent; normal `git apply --check` and `git apply` succeeded. All 29 first-build postimage Git hashes matched the author's expected prefixes.
- Latest reviewed runtime base `5c88dc0318bca07d7f251a8e5ac41f22e8becab5` incorporates B14. Of all 29 targets, only `game/terrain/places/main.gd` advanced. Its original `30890d4f...` became `9b1ec017d855f1dcf3a30f72d0331ea6bc95fef4` under B14. Reapply only the original author's four-line tree-size hunk to the B14 base; combined Git blob `6dda4e23569028f3b01b34cbd3edffcaca00460a`. Reverse of precisely those four lines restores the whole B14 file byte-for-byte. Other 28 postimages are exactly the author's. `b14_star_tables.bin` untouched.
- No old asset/terrain/rail geometry, collision, route, authored position or lamp geometry is altered. The patch intentionally changes tree size near Sakura Station and color/shading/roof pattern. Do not treat this as roof design revision everywhere or change the trees with protruding trunks.
- `candidate_manifest.json`: complete 29 full target paths, old and new full Git blobs, SHA-256, lengths, author's old/new prefixes and sole B14 combination. `full/` contains exactly those 29 files. `full-rebased.patch` is the exact author patch with just the shared-file index header updated; it was applied to the exact B14 preimages and reproduced all 29 candidate files byte-for-byte. Original author patch is preserved separately.

## Actual no-render checks

Godot **4.6.3.stable.official.7d41c59c4**, exact production source and static dependencies, no fallback/test-place scene. 1,283 existing GDScript/shader/include/text scene/resource declarations staged from production, verified missing static resources restored from exact Git blobs; native class registry generated via headless Godot from source definitions. All 9 changed scripts: exit 0, 0 Parse Errors, 0 SCRIPT ERROR, 0 ERROR log strings. Four new files included.
- Resource import: all 19 directly changed/new shader/include resources and 25 downstream consumers (40 Shader + 4 ShaderInclude = 44/44), 74 full include-dependency closure, no missing includes or resource-load errors. Headless renderer reports no video adapter. Loading and querying uniform metadata is **not** real GPU shader draw/driver correctness, native render quality, or FPS.
- Native harness and the isolated petals-off diagnostic script both `--check-only` pass without errors.
- Exact current region index blob `fb696b64089f67775376bf05f023b2dc454cf8ce`. Gate QA ran the original RHS expressions via Godot with only diagnostic capture before passing to the dummy renderer, 68/68 combinations matched the independent formula to 1e-5. The instrumented source is **not** installed in any candidate. The uninstrumented headless dummy server returned null globals, so no claim of actual rendered output.
- Petal constructor unit: actual author RefCounted, SurfaceTool and MultiMesh with seven supplied diagnostic points, 12 triangles per petal and exact 52/70 m reaches, +4 m range margin and +6 m extra cull margin; no shadow or quality metadata. No failures. This is not a count of actual station flowers.

## Scope and exact gate observations

The A11 day parameter is deliberately camera-region-driven, including `fogport, dukou, huwei, qiaotou, dongcha, crane, cherry`. Within each selected core at 14:00 clear, `dd_look.x=1`; 125 m fade outside. Time fades 07:00–08:30 and 16:30–18:00; rain fades 0–0.35. Exact Sakura station (21448, 13106) clear 14:00 x=1, rain 0.175 x=0.5, rain 0.35 or greater x=0. Leaf/Wheat excluded through existing masks; Maple's day parameter 0. At Sakura, grass RGB factors 1.40/1.26/1.20 at full gate, 1.20/1.13/1.10 at half and 1/1/1 off. Ordinary region 20:00 night floor =1, Leaf/Wheat=0. No explicit snow gate; night floor uses dawn/dusk time and Leaf/Wheat own mask, not a rain gate. `DD_NIGHT` only runs where the actual shader calls it. Current A11 macros use explicit alternate light path and approximate original Burley when disabled; no blanket proof of equality outside the named regions.

Separate changes intentionally extend outside the A11 day gate: roof age in shared roof shaders and 8 city palette extensions, global blossom/trunk palette, and round-tree scale 0.82 within 170 m of Sakura station tapering to 1 by 330 m, roots retained. Land/tuft `dd_meadow` uses an unconditional maximum channel 0.95 even when its RGB multiplier returns to unity; this can cap highlights outside Sakura. `sprigs` only applies that tint inside its day gate. Treat exact outside/new/old visual equality as a test question, not as established. Existing shell PANE, TUNNEL_ROAD and B20_RECEIVER exclusions in the new day path preserved; Wheat/local variants remain in their source branches.

### Sakura station: author reference, not our measured GPU results

Author's 10 separate design-color metrics (full game at their own base) after/budget: sky 15/20, ballast/rail 3/20, platform sun 16/20, platform shade 3/20, wall stone 5/20, timber 10/20, canopy 22/25, grass 9/20, green tree 7/20, blossom 17/20. Earlier failures: wall 22, grass 35, blossom 104. Author reports 10/10 passed; no local picture, actual native GPU, or geometry acceptance is inferred. Author also says separate mock scene made rail look black: use the normal game loader, never substitute a cropped background. Cloud/mountain backdrop absent by author decision, leave untouched. Two trunks protrude from canopies, acknowledged and unchanged. Flower placement stays only this station; train gust parameter remains unconnected, no other street/region expansion.

### Most important performance risk: petals

| | Stock | Exact full |
|---|---:|---:|
| Platform settle instances | 2,480 (= 2 × 5 × 248) | 13,600 (= 2 × 6,800) |
| Additional gravel settle | 0 | ≤5,200 (actual vertex/rail exclusions reduce this) |
| Additional grass settle | 0 | ≤2,600 (actual south-side exclusion reduces this) |
| Airborne | 0 | 1,470 (=330+2×420+2×150) |
| All instances **ceiling** | 2,480 | 22,870 |
| Triangles/instance | 6 | 12 |
| If every instance drawn, theoretical triangles | 14,880 | ≤274,440 |
| Plants quality slider range | 20 m nominal High; 10/15/20/28 m | Fixed 52 m settle / 70 m drift, +4 m margin |
| Spatial grouping | 10 bins | 25 m cells; separate settle/drift batches |

Worst stored instance ceiling is **9.22×**, theoretical triangle ceiling **18.44×**, not a measured rendered primitive or FPS multiplier. Full creates colored/custom-data MultiMesh instances, new shader uses vertex TIME drift; no GDScript per-frame drift loop. Actual station source selects positive-normal gravel points outside ±0.16 m from rail heads, grass excludes part of south side, scatter is deterministic RNG seed. Live census in the full-game harness reports actual counts and batches. Stock Quality.distance registers the old petals for live range changes, not amount thinning. Full batches bypass both `quality_range` and `quality_scatter`; the plants slider still changes other grass but **not new petals** at any quality. Petal model persists while the station group is streamed (load criterion max(1000 m, flight radius + 500 m)); visibility uses fixed distance. No additional day/night/rain/season gate for petals; no guessing whether that is acceptable. Any real FPS regression or slider decision must go back to the manager/author, not silently lower the numbers.

## Three native controls, same full game

A = stock at reviewed #765 `5c88dc03...` (includes B14, no A11).
B = exact full 29-file candidate (only B14-combined main differs from author).
C = B plus `diagnostic-petals-off.patch`. **One line only:** omit the call to `scatter()` in station `_stream`; the full implementation, all non-petal changes, wall/trees/weather and gravel metadata remain exactly B. This isolates all authored petal construction/resource update/draw costs; not a visual fix and never a production candidate.

Use three disposable exact checkouts, independent user profiles, same engine and official assets, with only B and C patches applied where intended. Before each run verify every target blob:

```sh
python qa/preflight_controls.py /path/to/stock stock --manifest candidate_manifest.json --diagnostic diagnostic_manifest.json
python qa/preflight_controls.py /path/to/full full --manifest candidate_manifest.json --diagnostic diagnostic_manifest.json
python qa/preflight_controls.py /path/to/off petals-off --manifest candidate_manifest.json --diagnostic diagnostic_manifest.json
```

All three must print 29/29. Keep all other game source and assets identical; do not reuse unrelated candidate changes. The original production worktree is untouched.

Use **real ordinary integrated GPU, native 1920×1080**, GL Compatibility first, High preset, internal scale 1.0, same MSAA/TAA as preset, VSync disabled and uncapped. Record GPU adapter/driver, CPU, RAM/channel, OS, Godot exact version, temperatures/power; no software llvmpipe, no RTX3090 as pass standard, no lowered internal render scale. Import resources before measured runs; record cold process boot and synchronous focus load separately. Alternate balanced repeated order A/B/C then C/B/A; use fresh processes for cold load comparisons, independent matching preimported profile; warm sample in same view. No screenshot/readback during timed frames.

Example Windows PowerShell, real local reviewer only:
```powershell
$env:LL_BUNDLE_OUT = "D:/bundle-review/stock-1"
& $Godot --path $StockGame --resolution 1920x1080 --rendering-method gl_compatibility --disable-vsync --script "$Kit/qa/bundle_benchmark.gd" -- --condition=stock --cases="$Kit/qa/cases.json" --quality=high --hour=14 --weather=clear --rain=0 --rate=0 --frames=600
```

Same for B and C with exact worktree, condition `full` or `petals-off`, separate output path. Bash equivalent sets LL_BUNDLE_OUT before invoking Godot. The helper refuses headless, non-1080p, wrong full/stock shader-global configuration, non-high/scale and incomplete connected production world; checks actual station petal counts. It uses original `terrain/world.tscn`, normal streaming/mount, real source assets, collision and camera, no fallback. Three fixed eye-level station views use 1.70 m above original 46.50 m platform top. Actual player path starts on a verified station physics top; uses the production 1.51 m eye and original walk/movement. If a clear physics start is not verified, route stalls, or loader unsettled, mark fail/incomplete, not silently skip. FPS observations include p50/p95/p99/max, count >16.67/33.33/50/100ms, draw calls/primitives/objects, CPU process and physics monitors, QA driver cost, allocator/GPU-memory counters, exact worst camera; no native GPU timestamp assumed for Compatibility. Cold boot, synchronous focus+scatter work, settling and warm samples separately recorded. Steady 60 FPS acceptance requires no over-budget frames in scoped repeated runs, not average FPS alone.

Run secondary matched scenarios:
- 20:00 clear (`--hour=20`) for night/reflections/weak blue base and station petals.
- 14:00 rain values 0.175 and 0.6, actual reported world rain; fixed `--weather=clear` prevents unrelated weather-calendar storms while controlled basic rain applies. Test real storm as separate comparison with matching `--weather=storm --month=...`, actual storm state, and snow separately; do not call a rain scalar a snow test. Forward+ separately at the same native resolution/quality only after GL.
- With a single fixed station case `--cases-only=platform-along --trace-slider=1`, the harness observes actual live High → Few → Most → High on the plants slider **after** timing, without using those transitions in the benchmark. Record petals actual reach/count plus surrounding plants. Test actual low quality separately and record changed scale, but don't use it to pass native 1080p High.
- A11 ordinary region / exclusion checks with `--cases-only=fogport-1,dukou-1,huwei-1,qiaotou-1,dongcha-1,crane-1,cherry-1,maple-1,leaf-1,wheat-1`; these are previous authored road probes, not certified current view/route. Verify actual camera and terrain framing; log actual global parameters, render and exposure. B20 receiver, rail and station materials must remain correct.
- All B12 image acceptance separately, actual normal world including sky/grass/rails/stone/trunks/lights; same locked camera and exposure settings for A/B, source comparison for all ten color domains. The prepared camera cases are station probes, not a claim to reproduce unseen author camera pixels. Take images after all timed samples.

## B50 scope: do not claim roof completion for the whole map

The source says the author looked at dock village/ferry finish, lake village/board, Lamp River/city courses, Old City, Seaside and Maple. Little Leaf still has some flat-colored red roofs. Villages sharing snowgate 3/4 change through the shared shader but weren't each inspected. Star River, Cloud City, Snow, Sakura, Viaduct/Long Bridge and Breeze have palette tiles but author says no good close-up validation; consider untested. White Crane curved tiles explicitly remain old pending a proper curved-surface design. Forest cedar, thatch, Antler/Deer Plain, Thousand Layers, Onsen, Qiaotou/Bridgehead, lime and simplified far houses not changed as roof-age designs (some shared day colors may change). Other aged-looking walls, road patches, dampness or posts are explicitly list-only, not in this task.

For each supported roof region, actual reviewer should capture 1.7 m street view, ~15 m oblique overhead, distant group of roofs, and 20:00 night, same view comparison. Tiles legible up close, neighboring roofs not identically aged, no grid-like repetitions or stripes far away. This is pending Clarify acceptance, not our local verified region count. No cloud render, no GPU FPS, no production merge or PR modification performed.
