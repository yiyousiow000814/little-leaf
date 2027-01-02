# A12 V8 — exact author source and gate 59 local collision receipt

Author: [PR740 196121125293ff33d34da43c32ca07806bbf3b84](https://github.com/yiyousiow000814/little-leaf/commit/196121125293ff33d34da43c32ca07806bbf3b84), 22:00 reply (A12 v8). Compare actual original v7 source [56e7b1f555e4](https://github.com/yiyousiow000814/little-leaf/commit/56e7b1f555e4981de73ff8076a4b3bcca5c5d90f). This is an isolated source-collision check, not full game acceptance.

## Exact source replacement (3 files only)

Source directory `docs/design/world/codex/麦丘村/整平的地/Godot/整平/麦丘村/`; corresponding game paths:

| Game path | V7 Git blob | V8 original Git blob |
|---|---|---|
| `game/整平/麦丘村/整平.glb` | 0ec9e91dea80054c7dcecf44d8373c7cc2b3fd6f | 5c2ac45c4c23b8cab13f6cdf5f061a1e53ecf50e |
| `game/整平/麦丘村/整平.json` | 8411328cfe555dac1a120d0402d728a146ee38ca | 89ec88a8dc2367610a649faeca47e61172bdf686 |
| `game/整平/麦丘村/重复件.bin` | 9a87be7063dcebfda45f1bdcf6aa1bc29c84c332 | ea94cf1ac93e4535d889f8e0ee66bb822e3449d7 |

All three downloaded source blobs hash exactly to the author SHA. The A12 source tree has 18 paths before/after: only these three and the separately released night script changed since v7. The gate table, grass height map, TSCN, material files and v7 A16 sources remain unchanged.

- GLB 425 nodes/meshes, 533,917 triangles, 15 materials, 6 images/textures, entire original GLB JSON chunk byte-identical. Only 5 binary buffer views change in one block: 18 near coping index faces become zero-area (face count retained), 14 visible wall triangles' positions/UVs, 14 far coping triangles, and 8 author collision triangles. All grass-material triangles (204,251) and embedded image data unchanged. Collision designation nodes remain 158 `-colonly` and 66 `-col`; previous native v7 actual A12 body count was 223. V8 entire native scene body count was **not** re-measured.
- JSON exactly six coordinate-number changes in wall record 362. Its terminal centerline moves from (7325.57, 8631.82) to (7327.40, 8632.67); wall shortened ~2 m, associated outline follows. Gate59 table unchanged: 53 doors/93 leaves, gate59 single -90° original leaf.
- Repetition data 40,382 → 40,370 records; exact multiset removes 13 old cap records and adds one repositioned cap record (net -12; same eight remaining floats, position delta 0.03613 m east and 0.01660 m south). Three original stone groups at block 114,134 change -5/-3/-4 instances; 378 original groups unchanged. No other repeat-record bytes change.

## Native local route proof — exact A12/A16 source faces

Godot 4.6.3 headless physics, 7 source collision nodes/640 exact original triangles within a conservative route bounding box: A12 block and original terrain/gate/apron colliders, A16 228_269 and 228_270 original tile colliders. Preserve source positions, hierarchy transforms and gate59 authored rotation, same source route waypoints and player capsule radius 0.185 m / height 1.27 m. Probe foot support at +0.295/-0.62 m, maximum accepted step 0.297 m, samples ≤0.05 m. Native clockwise face convention reproduces the earlier actual imported-v7 source result, including first obstruction at sample122 (7326.555664, 63.095600, 8632.625). An independent conservative two-sided source-face replay also confirms clearance.

| Source / direction | Support | Clear | Max step |
|---|---:|---:|---:|
| V7 forward | 226/226 | 191/226 | 0.167793 m |
| V7 reverse | 226/226 | 191/226 | 0.167793 m |
| **V8 forward** | **226/226** | **226/226** | **0.167793 m** |
| **V8 reverse** | **226/226** | **226/226** | **0.167793 m** |

Closed gate59 has a real blocking authored leaf in both versions. With V8 gate open, all sampled original staircase and stone-path points are supported and clear in both directions, including conservative two-sided replay. This is the source centerline route, not a claim about old imported-world fixtures, alternate offsets or entire-world integration.

## Integration limits

The exact 11065 A12 two-point record from (7316.69,8680.17) to (7317.65,8681.33), 1.5058 m, yields 31/31 support and 22/31 clearance on **only A12/A16 source collision**. The explicit author reply now describes a separate approximately 3.6 m southwest route along the inner hedge to the drive and sidewalk; the complete surveyed polyline was not supplied. Do not invent points or treat the shorter straight diagnostic as that true route. Full-game walk the author direction, with the actual A08 four indoor steps and floor query. Similarly the 11051 front-door walk must turn after exit as the author says; A18 v5 is separately integrated.

The earlier whole A12 source-editor import attempt under shared resource pressure was killed (137); no V8 full-scene body-count, visual or performance result claimed. The local source replay above does not require importing the entire scene. Current adapter `cb76da4e077ffa7d04d216924280b58f2545df99` gate/tile/light API guards have no conflicting new counts; 63 patch is separate. The grass-owner separately verified the localized 0.056274 m² safe-footprint change modifies zero existing eligibility cells, with zero old-grid mismatch; current frozen grass helper/data/tufts therefore stay unchanged. No additional game adapter or geometry edits are warranted by this V8 source update. Re-run the complete-world routes and visual/performance checks through Clarify; full six-package batch remains HOLD until approved.
