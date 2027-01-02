# B04 / B06 — 138-house read-only reconciliation

**Disposition: audit complete; implementation / independent full-world acceptance remains HOLD.** No game files, maps, shared generators, buildings, walls, platforms, materials, or live placements were modified. Do not bulk-move or regenerate the homes from this report.

## Exact inputs

- Design PR #740 sampled at `b40cc1b38dc1de46bdc31ce174e4eefc013e5159`. Retreat manifest Git blob `3e127f3006b999c7f33faaaa8658d6997f35ad80`, 138 unique house IDs across 33 areas. All 138 exact single-house records, author map polygons, door coordinates, and floor-height tables were reconciled.
- Game PR #765 sampled at `dc36c7c056ec0ce9dcbdf6b8d618bc5afdbd6d67`. Rechecked latest #740 `93a794301511ca44cfb05b8c38ff406515c43f35` and #765 `5c88dc0318bca07d7f251a8e5ac41f22e8becab5`. No target author asset or runtime owner bank changed. The game loader gained exactly two lines adding the B14 table patch. Its new bank `1df8038c3ad2e9e56a80a4ff35344527e856f3db` covers only one offset in each of `town/star/streets00.bin` and `town/star/fixtures00.bin`, not house packets. The latest design B04 ledger separately confirms 13 already retreated.
- `source-lock.tsv` identifies exact content blobs, including the 33 decoded raw owner archives; follow the pinned refs when reproducing.

## Location: 125 pending, 13 must not move again

138/138 source and compiled runtime owners exist, with no duplicate manifest or owner IDs. All author map door positions match the new retreat coordinates within 0.1 m.

| Classification | Homes | Action |
|---|---:|---|
| Existing old door location | 125 | Pending only; not authorization to move |
| Existing explicit move to the new location | 12 | Do not apply retreat again |
| Live replacement of a retired raw owner | 1 | Do not move the retired owner or infer live opening count from it |

Already moved: Luoyu **12239, 12247, 12251, 12257, 12264, 12278, 12287**; Qiaotou **11699, 11704**; Mai **11042, 11066**; Dukou **11202**. The live movement paths are `luoyu_survey.json`, `qiaotou_survey.json`, `village_survey.gd` and `dukou_halls.gd` / `ferry_yard.gd` respectively. The source-author B56 full replacement for #11202 is a separate work item, not authority to retreat it a second time.

**#11082**: the old shell is suppressed by `terrain/places/main.gd`, old entries by `terrain/entries/main.gd`; the active `mai_sample.gd` replacement is at (7287.26, 64.20, 8528.13), pointing to `house_11082/house_11082.tscn`. The author explicitly identifies this as a live finished home. Its old compiled metadata is retained only as historical evidence, not a live geometry/count inspection.

#11042 is a special review point: the live door is 0.0563 m from the author new door position, but its structural packet bounding-box center is 3.143 m from the old-map center and 3.186 m from the new-map center. A broad structural bbox is not an exact footprint or a basis for moving this home again. Verify actual physical shell and door together in-game; preserve the explicit move.

The 125 pending include 120 town owners and five village owners: Qiaotou 11737/11701, Dukou 11223/11226, Dongcha 11271. Existing vertical-only Westbay shell shifts and the #11226 hall entrance threshold adjustment must be preserved.

## Individual openings and floors

- Source: **169 door records, 1,075 window records**. Floors: 101 single-storey, 35 two-storey, one three-storey and one four-storey home. Source opening records are author design records, not independently counted physical leaves.
- Active gate packet headers and referenced packet indices confirm **139 registered moving-gate records** across 137 inspected owners. 109 homes have matching author/active gate-record counts; 28 contain two author door apertures but only one registered moving gate. These are interface/geometry verification candidates, not proof of absent static back doors. Live #11082 gate count is unverified. 137 matched gate centers were comparable to an explicit source coordinate or primary author map door.
- Four homes have matched gate width differences exceeding 0.05 m: **8268, 8160, 4735, 8355** (0.08 m width; 0.05 m height). Eleven homes have matched horizontal gate-layout residuals exceeding 0.15 m after the comparison-only retreat normalization. The per-gate CSV preserves exact values and coordinate mode.
- Source conflict: **12032, 12035** at Snowgate each have two floors in the latest single-house record but one floor in the author map height table. Ground floor data agree at 26.3 m and 27.5 m respectively. Ask the author which specification is canonical; do not choose.
- 18 village compiled floor records match source counts, but one is retired #11082, leaving 17 non-retired records. For 120 towns the compiler did not store declared floor counts in the house metadata: 72 have an exact matching height-map input SHA-256 and 48 differ from the latest author height map. Input parity is not a physical storey count. No live floor-count certification for any of those 120.
- Eleven recorded effective base-floor datums differ from the source by over 0.05 m after documented vertical overrides: 12760 (+0.196 m), 12761 (+0.189), 12768 (+0.196), 12563 (+0.199), 11414 (+0.192), 11490 (+0.368), 11492 (+0.250), 11498 (+0.562), 11334 (+0.227), 11335 (+0.207), 12707 (+0.534). These are metadata datum differences, not proof of floating floors; verify relative to finished terrain and actual floor geometry.

## Actual static geometry — what was and was not established

Decoded 28 exact town raw owner banks and five village raw owner banks, with known owner-specific live replacement and shift packets applied where the source code gives an explicit offset. Read 137/138 non-retired owner meshes; all 137 had window-material triangles (29,821 total). #11082 is intentionally excluded from the retired bank scan.

| Author window record status | Count |
|---|---:|
| Explicit coordinates with nearby pane triangle support | 721 |
| Explicit coordinates with no near pane support | 25 |
| Not safely probeable (implicit / nonstandard source geometry or the six windows of the live replacement) | 329 |
| Total | 1,075 |

For the 746 explicitly located windows, a probe uses the author face, local center, wall plane, bottom, width, and height, transforms real packet triangles to the author's local frame, and checks near pane material on the author's plane (±0.35 m) and the aperture's central half. Pending old locations are translated **only in memory for comparison**, never in the data. Known base datum offsets are normalized for this shape comparison only. Raw packet geometry, documented replacement geometry, and retired data are distinguished in the CSV. Near pane support is not an exact count of glazed leaves, frame thickness, offsets, opening dimensions, collision, or visual quality; adjacent pane triangles can satisfy a spatial probe. The 25 no-near results span 14 owners: 13014, 13015, 13024, 12760, 12761, 12768, 12941, 12394, 11405, 11419, 11457, 11665, 11678 and 11336. Prioritize those exact coordinates for native inspection, without automatically adding windows.

The scan records structural/roof extrema for triage, not inferred floor counts. All relevant generated geometry examined is static; Godot full-world visuals, scene load, routes, doors opening, staircase counts, stiles, collision, and final dwelling footprints were NOT exercised. No render or hardware acceptance was claimed.

## Handoff to native reviewer

1. First inspect the 13 no-move IDs in the existing full game, especially #11042, without applying a new retreat. A gate position and an owner bbox are separate evidence.
2. Proceed one area and about ten homes at a time. For each pending home, use its latest exact single-house record and new coordinates; preserve existing design detail where not specified. Walk alongside each house and count the actual front/back/side openings, storeys, threshold / stairs, and available pedestrian/collision clearance before considering work complete. Do not move any adjacent object or reuse an old packet blindly.
3. Resolve the two source floor contradictions and exact metadata/geometry differences before changing them. A missing gate record is not necessarily a missing physical aperture. Record any mismatch and ask the author rather than guessing.
4. Report actual native game evidence separately, then require user/manager approval before any production candidate is merged.

## Files

- `homes.csv`: 138 owner rows, exact source/runtime paths, locations, floor evidence, gate counts/dimensions, geometry probe totals and specific review flags.
- `area-summary.csv`: 33 region rows, source region labels plus machine-readable game slugs and counts.
- `door-record-comparison.csv`: 139 matched records, including coordinate provenance and current gate positions.
- `window-aperture-probes.csv`: 1,075 source aperture rows, observed probe status and measured evidence.
- `source-lock.tsv`: exact source/runtime content hashes; author data paths retain original names.
- `geometry-source-lock.json`: 33 raw mesh banks with content hashes and owner/packet counts.

Empty fields mean unavailable/not verified, never zero. Retired raw records are explicitly flagged. Validation asserts unique IDs and exact reconciliation: 138 = 125 + 12 + 1, 1,075 = 721 + 25 + 329.

Method: resolve exact author ID; match its map door and floor-height records; resolve runtime owner metadata and live script/overlay authority; decode active door packet references; read actual compressed packet vertices and indices without editing; compare in owner-local coordinates. Use the same source hash and known overlays before comparing again.
