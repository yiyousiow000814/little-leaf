# Maiqiu batch 2: remove old roots on stone, restore ordinary yard grass

**Isolated review only.** Author #740 b9f2267eb9850030233cd64776f4c4145995bd86, 00:40 scope; gameplay preimage 71050466ead54ef9bbecead186a838ece4e93438. No PR765, design, house GLB, global lighting, shader, lamp or author-withdrawn color-B change. No change to the other 38 runtime locks or 42 bake locks. This is native worker evidence, not a full-game screenshot or GPU performance acceptance.

## Behavior

All 58 A16 sidewalk chunks (actual scene transforms, near stones, joints, curb/drain, far stones and walk-support surfaces) and A12 authored named stone faces exclude roots inside or up to **0.10 m in XZ** outside the actual footprint. The test is evaluated before old painted grass and new grass, not just on previously unplanted soil. It uses segment distance in metres and point-in-polygon including holes, not property rectangles or half-metre grid dilation. Four of the five named A12 materials exist: steps 6,196, paths 462, parking 2,103 and sidewalk infill 720 nonzero projected triangles; doorstep-slab has **0** in the v9 material table. No guessed material alias. Direct tests at four historical 11096 fingerprints hit actual stone-path material, one also hit the stone-step material. Grass below those visible stones loses to stone.

The unobstructed authored yard face uses ordinary class-1 yard paint in place of missing or wrong old paint. It preserves already-valid class-1 paint, existing RNG, grass models, clump probability, color, quality/distance sequence, water/slope tests and other door/tree reservations. The existing gate-63 exclusion stays. No additional density multiplier or ambient light. Old outside-yard grass remains unchanged except exact stone exclusions. A cached source triangle can supply root Y only when the prior height raster is absent. Authored geometry is baked offline; the runtime reads immutable bytes, no GLB or mesh queries on grass worker threads.

## Tests

Godot 4.6.3 stable 7d41c59c4, headless native, all six actual properties and matched controls, 93 8m cells, 3 tiers = 279 comparisons; same old paint, terrain, water, town region/nature, lifts, and all 29 local Maiqiu verge masks. These are nested tier records, not unique plants shown simultaneously.

- Prior candidate 105,106, new 113,704; identical full 20-float records 100,776; additions 10,052, removals 1,454, changed existing records 2,876. Within the hard mask 1,218 old records → **0**. Outside the hard mask and target yard, changed/added/removed records = **0**. Among remaining changes, 236 removals are density reclassification to ordinary yard (not extra stone removals).
- Independently classified every before/after root position using source-space GEOS geometry; zero disagreements with the runtime. Godot compared separately on 40,525 points (40,000 random, plus 175 edge triplets at 9.9, 10.0 and 10.1 cm); **0 mismatches**.
- Historical 11096 nine-cell box: 4,175 baseline records (the older 4,170 + 5 previously added), now 4,568. 231 old prohibited records → 0; tighter photographed box 85 → 0. All **73** previously identified directly on the old stone projection are gone. Within the full 11096 property, near-tier yard roots 2,797 → 3,228.
- Near-tier yard records (old → new): 11058 1,986 → 2,391; 11060 3,048 → 3,682; 11061 2,758 → 3,299; 11062 3,007 → 3,578; 13607 17,155 → 20,281. No uniform density was asserted from raw counts across differently sized or shaped yards.
- This replay did not load every remote region or every non-Maiqiu blocker. The combined game should still be viewed at all six properties, with actual streamed grass, and tested for main/GPU frame-time and grass-worker streaming cost. The cost of the extra immutable raw table is 6,349,012 bytes (+1,448,232 packed bytes); no full-world FPS conclusion is implied.

## Exact runtime blobs

| Path | New Git blob | Prior blob |
|---|---|---|
| game/terrain/cover/tufts.gd | e383fc621704f6a4908e6dcb85275c48ddaa704d | a1336e7dab71691df521b3955ced5dcea2d26300 |
| game/terrain/places/mai_batch2_grass.gd | 77e862999ca9298de01d8646731a93324db1cb3b | 4d5c8045a9e10558de22270bbf22f98616970861 |
| game/terrain/places/mai_v9_roots.gd | ef7406afca1f45c9264542de455a9c1ac33f3350 | new |
| game/terrain/places/mai_v9_roots.bin | d46f2646790c4cabd105b5fb2e5d4bf6db3abd2d | new |

Existing MQG2 (1cfa246fd39c033b6146d16bd376153613981919) and MQG3 (89cf7be438746e7e0055afaaa23e7a501ef64855) bytes unchanged. The v9 root blob SHA-256 is 99ff4b47cbc26e4b1aa0927858b5ec8c5e84ef2f0a7760acccaa2517753888c2.

## Reproduce (from the QA bundle)

1. With the author checkout's v9 A12 GLB, A16 pavement scene and its 58 sibling GLBs, and the stock cover.py (Git blob 832e0cb8a34c4ae7b39993b075a8a212d0ccef5f), run: `python bake.py --a12 <source.glb> --scene <pavement.tscn> --cover <cover.py> --out <qa-dir>/out`. Requires Python with NumPy 2.3.5, GEOS/Shapely 2.1.2, SciPy 1.17.0. The manifest records all 58 source hashes; no source asset content was edited.
2. In an isolated complete candidate game copy, place the prior 71050466 tufts.gd at `terrain/cover/tufts_v8.gd` for this test only. Do **not** add that duplicate to production. Copy `cells.json` and `plots.json` into the writable QA directory and set `MAI_GRASS_QA` to its absolute path. Use the original full atlas and two cover pages from the same candidate.
3. `godot --headless --path <isolated-game> --script <native-replay.gd>`. Writes old/new local root positions, flags, and per-cell counts. Run `python verify.py` for independent geometry checks and the boundary probes. Then `godot --headless --path <isolated-game> --script <native-border.gd>`. Root geometry is isolated; use Clarify for combined visual and performance acceptance.
