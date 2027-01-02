# B28 — rice boat only, independent review candidate

**Status:** native headless source import and data checks passed; existing bow-deck collision mismatch remains HOLD for Clarify's full-game review. Do not treat this as approval to merge B28, and do not substitute this for gameplay or visual acceptance. No production checkout, branch, PR, water, or position change has been made.

## Authority and exact scope

- Design source checked at `dfb62260f52cf921674454b4353b11634c547b0e`, then refreshed to `ce78262fc29fc8958b63b0cdb9efd3939b3666bd`. The entire boat-design subtree is identical: tree `5bccffa607724d84e508d0429cde68f78cdba3cb`.
- The exact author's rice model is the version in `98f1446f713b28570fc11d1896140d66313b6d2e`, GLB blob `32fba63b037e81cb487775831d55b3c782a59960`; the production rice model was sourced from `b64759358e76a448eb40542ea690805cde18fb3a`, GLB blob `e038d3a87570d8e9c38c0a291d58b58387db4f77`. The exact latest author catalog blob is `7d369df91abe6ac253392999ca0b4a2ea5d95045`.
- [Source specification](https://github.com/yiyousiow000814/little-leaf/blob/ce78262fc29fc8958b63b0cdb9efd3939b3666bd/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E8%88%B9/%E8%AF%B4%E6%98%8E.md), [source construction](https://github.com/yiyousiow000814/little-leaf/blob/ce78262fc29fc8958b63b0cdb9efd3939b3666bd/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E8%88%B9/%E5%9B%BE%E7%BA%B8/%E7%A8%8B%E5%BA%8F/fixbow3.py). The author replaces the bow board, hardwood lower guard, bow cap and crossbar, curved small foredeck and internal side boards, and stern corner posts. The author also says non-cloth should cull back faces after corrected modeling. This review is manager-assigned rice-only, not permission to install the rest of the author's full batch.
- Production base `18e80da7f7ad2e89626c950dc22226d9aa016d55`. All 72 production packed-scene blobs are unchanged from the verified original boat bank. This candidate changes precisely model ID 1 (three LODs), retaining the original 22 other exterior hulls and three interiors (69 packed scenes) byte-for-byte. It retains all 329 moorings, including all 29 rice boats #50–78, their exact coordinates, headings and wet flags. All 29 rice boats are placed on sea level Y=0. Existing landing, reflection, water, quay, deck, dwell, oar and other model code are untouched.

## Exactly seven changed files

See `candidate_manifest.json` for each original/new Git blob SHA, SHA-256, and length. Files in `candidate/` are the complete review patch.

1. `game/terrain/boats/m01_0.scn`
2. `game/terrain/boats/m01_1.scn`
3. `game/terrain/boats/m01_2.scn`
4. `game/terrain/boats/catalog.json` — only row 1 changes, and only the author's LOD counts and source-file KB.
5. `game/terrain/boats/rice_hull_back.gdshader` — new private shader, byte-equivalent to existing hull shader except `cull_disabled` -> `cull_back`.
6. `game/terrain/boats/bake.gd` — only ID 1 non-cloth uses that private shader. Existing cloth, glass and all non-rice models remain on their old paths. Existing historical 56-pane-triangle ferry cleanup is preserved.
7. `tools/country/boat_models.py` — original common design pin remains `b64759358...`. A separate source/corrected-catalog-row pin applies only to the rice model, from `98f1446...`. A future ordinary bake still reads every other source as before.

No shared hull shader or production `main.gd` change is needed: all UV2.x amounts are exactly zero on the six rice nodes, old and new, across all LOD/material arrays. Cloth uses the original shader, so existing wind handling stays intact. Rice contains no glass/sail node. No new action or moving node is introduced.

## Native headless Godot 4.6.3 result

Two independent runs of the real scoped generator each completed successfully, producing only three packed scenes. Actual scene checks reloaded the generated files via ordinary native PackedScene, resource surfaces and production `main.populate()`, preserving visible/reflected layers and reflection/far-shadow behavior (6 combinations). There are exactly two mesh nodes per LOD, the same original hull and sculling-oar identities, exact origin and sculling-oar pivot (-2.55, 0.64, -0.12) m. All color, normals, UV and UV2 arrays remain present. Catalog dimensions 7.4 × 1.91 × 1.89 m, maximum above-water height 1.44 m, draught 0.45 m and draw counts 8/6/6 are retained. No translation of the source geometry or waterline introduced.

| LOD | Old triangles | New triangles | Surface count | New back-face / double-cloth surfaces |
|---|---:|---:|---:|---:|
| Near | 31,708 | 32,226 | 8 | 6 / 2 |
| Mid | 6,314 | 6,703 | 6 | 5 / 1 |
| Far | 747 | 920 | 6 | 5 / 1 |
| Total | 38,769 | 39,849 | 20 | 16 / 4 |

Triangle increase is 1,080 (+2.79% across the three stored LODs; one visible LOD at a time). Three SCN byte total 2,648,341 -> 2,687,977 (+39,636, +1.50%). This is stored asset geometry/bytes, not measured draw cost or FPS.
Native log: `DECK 80 FAILURES []`. All 3/3 repeated normalized SCNs match exactly after removing only the generated random PackedScene node-ID values; raw hashes differ, expected. The normalization retains every other decompressed byte: mesh arrays/materials/textures/transforms and the node-ID field name, type and length. Use raw hashes for copying exact files and canonical hashes for independently rebuilt files.

## Existing collision HOLD, not a new model defect

The original model's DeckPhysics remains an exact 80-triangle pooled concave shape: 44 deck faces and 36 seat faces. No collision geometry was changed or invented. This does not imply the old shape is sufficient for a new or existing visual surface.

Using actual reloaded old/new near-LOD hull triangle arrays and the actual native collision shape, measure at an identical 5 cm X/Z grid over the source hull: 4,256 locations, 2,136 have a collision top and old/new visible surface. Inside the current collision footprint:
- Highest visible surface changes by at most 12.655 mm old vs new.
- Zero newly >10 cm from the old collision height (both nearest and highest tests). 2,080 -> 2,086 points have a nearest hard visible surface within 10 cm of the collider.
- Hard visible highest surface exceeds collision by >10 cm at 131 points both before and after; including cloth/cargo, 564 both before and after. These are diagnostics, not automatic collision-design prescriptions.
- Original unsupported small foredeck: 58 sampled bow points in the original collision footprint have visible top >10 cm over the collision. At local (X=2.325, Z=0.025), collider top Y=0.295 m; old visible top Y=0.77958 m; new top Y=0.78111 m. A ~48.6 cm mismatch therefore pre-existed. This must not be called walkable without actual gameplay.
- 155 bow sample positions with both old and new visible surfaces lie outside the original collider footprint. These include non-walkable hull/board edges and must not automatically be made walkable; no new collision assumption.
- Four of those exterior points at X=2.625, Z=-0.075/-0.025/+0.025/+0.075 have new top heights +0.121–0.131 m above the old top, due to the authored crossbar. They were already outside collision. New top at Z=-0.025 is 0.98959 vs old 0.85854 m.

Exact grid and detailed outputs in `collision-grid.csv` and `collision_audit.json`. They distinguish surface nearest/top and solid-material-only / all visuals. These are vertical static intersections, not continuous character sweep, landing, wave motion or player-collision proof. These known mismatches stay HOLD; the independent manager should test the actual boat route and obtain a map-author decision if required. Ice-fishing winch and rescue-cabin/seat/stretcher collision HOLD remain separate and entirely untouched.

## Independent review and reproducibility

In a disposable worktree based on the current production head, verify the original Git blob hashes in `candidate_manifest.json`; apply only the four text changes and do not overwrite any unrelated newer file. Run:

```sh
python tools/country/boat_models.py --godot /path/to/godot-4.6.3 --only 1
python verify_b28_rebuild.py game/terrain/boats normalized_scene_manifest.json
```

The latter script requires Python zstandard. Expected: `3/3 canonical PackedScene hashes match (excluding random node_ids only)`. Keep all other 69 PackedScene hashes unchanged. If manually copying the seven already-built files instead, verify exact SHA-256 and Git blob list.

Clarify should use the real full game on the normal engine/renderer, not a source model viewer: inspect the 29 moorings, representative near/mid/far transitions, wet/reflection and hull/cloth visibility from all sides, oar, and approach/boarding/seat/foredeck. Include actual whole-boat ground-level view and close walking checks; do not infer from the source AABB. If collision fails, retain HOLD and request source-author response rather than inventing a collider. No cloud screenshots, game runtime FPS, visual approval, push or merge claimed here.
