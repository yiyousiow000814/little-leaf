# B28 third-batch boat replacement — isolated native review candidate

**Not production approval.** Author source: PR740 `cd550a02e1cb21732cafb89e80c88a70af2dde3a`, boat source bank and 19:30 map answer. Production parent: PR765 `865de35a8f5ba3dda9bd3f4f6ce9cd7f62e74c38`. No other third-batch items, first-batch lighting, existing vehicles/tunnels or map edits are included. The manager still needs matched full-game visual, collision, day/night, dry/wet/reflection, route and CPU/GPU checks.

## Exact replacement scope

- All 26 original GLB source hashes match. The 23 exteriors and three interiors contain all expected material attributes and nodes. All 69 author exterior LOD face counts match. Rebuild **22 model IDs / 66 exterior LOD SCNs + 2 room SCNs = 68** PackedScenes using official Godot 4.6.3. The accepted large ferry ID20's three LODs and room SCN are not changed or rebaked; its historic 56-face fixed-pane trim and 344 rail faces remain.
- 329 moorings, all positions/rotations, water/dry placement, logs, legacy boats, runtime stream distances, reflection gates, and existing door controllers remain unchanged. No driving or new door behavior.
- Near/mid/far exterior triangles total 591,652 / 141,685 / 28,958 (old 560,937 / 126,415 / 23,035); the resulting 72 packed ship/room scenes total 1,062,211 triangles, including the existing ferry pane trim. A face count is not an FPS measurement.
- Each changed scene is rebuilt twice in separate processes: all 68 canonical SHA256 values match, normalizing only Godot's randomized `node_ids` array. Raw SHA256 and Git blob SHA identify this exact baked candidate. 44 successful 4.6.3 invocations, 49,535,894 bytes, 125,680 KiB max child RSS. No editor import, GPU rendering, full-game loading, or performance claim.
- All non-cloth surfaces use the already-approved boat-only backface-culling shader variants; cloth retains the original two-sided shader. No shader source or global lighting change. Existing paint/wood/metal/glass and texture data are preserved by the original native GLTF-to-PackedScene bake.

## Precisely scoped collision adaptation

The author explicitly authorizes model-based collision correction, not visual/model/location changes. Existing deck profiles and cargo hold slabs remain. Fixed cabins follow the original authored cross-section loops (not rectangular envelope boxes). 7,867 unique actual selected near-source support/fitting triangles are stored in the guarded collision bank, with exact source primitive/face ordinal and SHA256 provenance. The source author's own planar simplification changes triangulation, so owner verification used coplanar projected unions instead of assuming identical index lists. The exact source window wall loops remain closed; do not give a decorative cabin operable doors. Small ferry adds only the 136 exact authored rail faces; the accepted 344 large-ferry face array is byte-identical. Old fallback remains if the source bank is missing or corrupt, with an explicit error.

Actual native tests, with source visible-mesh collision used solely as an independent diagnostic layer and the production 0.185m radius / 1.27m height capsule, step 0.295m, centre floor ray, layer masks 1/8/16:
- Ice winch top 1.700m (author explicit); cabin side collider 0.990→1.080 vs visible first hit 1.123m.
- Tug rear fitting x −2.450→−2.70520 vs source −2.70526m; side 1.850→2.000m. Fire stern hose x −3.450→−4.12500 vs source −4.12518m; side 1.800→1.950m.
- Rescue hatch 0.98485→1.45000m, seat 0.98031→1.38500m, stretcher 0.98086→1.60156m, front compartment 1.14589→1.61625m; actual source residuals <0.1mm. Clear aisle unchanged 0.98202m. Door remains closed.
- Cargo old invisible cabin boundary z 7.550→6.200m, source 6.19982m. Exact exterior support at 40 tread centres, 24 upper walkway anchors, and new fourth-level walkway. Added only source-derived 15mm per side stair gap support from the 0.30m boards on 0.33m centres, and the 40mm landing/deck bevel seam between measured existing surfaces so the production centre ray can stand. No visual changes. First tread overlaps the preexisting main hull deck (source 5.63815, unchanged old deck 5.60242, 35.73mm; no unrelated main deck correction). Other tread/anchor native residuals <0.5mm.

## Explicit HOLD: four real authored cargo route occlusions

Native source + candidate capsule both block at the following identical local points. All four reverse paths successfully retreat to their prior start; no invisible broad boxes, source bypass, deletion or fake clear route. These are **local route holds**, not a rejection of the exact boat replacement. The manager/author must resolve the visual geometry or approve a different authored route before claiming complete cargo accessibility.

| Route | Actual blocked foot X/Y/Z (m) | Safe retreat samples |
|---|---|---:|
| Flight 1 climb | −46.620, 7.570, +0.68118 | 86 |
| Flight 2 climb | −46.620, 10.0725, −0.65628 | 85 |
| Flight 3 climb | −46.620, 12.8225, +0.65628 | 85 |
| Flight 4 landing to walkway | −46.22195, 16.500, −2.200 | 15 |

Fourth flight climb and descent pass. Do not remove a visible overhead flight or railing to make a synthetic route pass. Retain earlier rice-boat bow-support HOLD (preexisting front support/profile mismatch; bow crossbar/hull are not automatically walkable) and the author-acknowledged large-ferry narrow right doorway, unchanged. Do not infer new collision for unexplained old features.

Native reports **177/181** checks pass, four route holds above. All 72 scenes reload and match exact exterior/interior counts and scoped shader routes; 17 of 23 collision banks unchanged, including already accepted ID20. The actual untouched room controller independently passes **100/100** checks: all three rooms and proxies mount/unmount, 13 door controllers, primary moving collider and reflected visual-only duplicates, opening and closing phase/transform identity. This is not an in-world player route/visual acceptance.

## Rebuild and independent verification

From a full authorized checkout with the PR740 source commit accessible:

```bash
python tools/country/boat_models.py --godot /path/to/godot-4.6.3
python docs/design/godot3d/review/full-map/third-batch/B28/verify_b28_rebuild.py \
  game/terrain/boats docs/design/godot3d/review/full-map/third-batch/B28/SCENE_SHA256.json
```

The generator defaults to the 22 unaccepted IDs; `--only` is available for diagnostic exact model sets. It regenerates the catalog, both exact face banks, and the changed SCNs without a full editor import. Both face banks independently regenerate byte-for-byte. Raw SHA differs on a second bake solely because Godot randomizes packed node IDs; the canonical verification normalizes that array only. Keep the already-approved ferry four raw SCNs unchanged during this batch.

Before integration, Clarify must perform complete-game same-camera day/night comparisons for all 23 types and 329 static placements, 3 room controls, approved ID20 control, water/dry separation/reflections, the exact cargo route holds/retreat and affected source collision locations. The test scripts here are isolated native diagnostics, not full-world performance proof. Do not change map positions or globally alter water/lighting.
