# B28 — independent large ferry only; four closed-cabin ships HOLD

**Recommendation:** Only the separate large ferry review candidate is eligible for Clarify's independent full-game acceptance. Do not merge even that before actual visual, boarding, door, stair, ramp and rail validation. The four closed-cabin ships have confirmed collision conflicts; the all-five candidate is a diagnostic-only package, not a merge candidate. No rescue or rice model is changed, no new collider guessed, no shared water/boat positions changed, no PR/push performed.

## Source and manager scope

Author's B28 v3 checklist names the newly redesigned tug, fireboat, ice fishing boat, cargo ship and the common large ferry. Original author version b40cc1b3; source pinned for the independent candidates `3d5ce93d39dfa99ad561b55047b546088fefa2a6`. Refreshed at end to latest #740 `7e7809e439546c14f508465ee0f5bde815413458`; entire boat subtree and map-answer source unchanged. [Author source and model rules](https://github.com/yiyousiow000814/little-leaf/blob/3d5ce93d39dfa99ad561b55047b546088fefa2a6/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E8%88%B9/%E8%AF%B4%E6%98%8E.md). [Four-cabin source geometry](https://github.com/yiyousiow000814/little-leaf/blob/3d5ce93d39dfa99ad561b55047b546088fefa2a6/docs/design/world/codex/%E5%85%B1%E7%94%A8/%E8%88%B9/%E5%9B%BE%E7%BA%B8/%E7%A8%8B%E5%BA%8F/cabins4.py). Four cabins are closed, only visual cockpit/seats through windows, no new open-door behavior. Cargo external stairs/upper walkways and lifesaving-boat approach explicitly authored but actual current colliders do not represent them. Large ferry latest front window trim/far hull opening corrections and old January 1 outward-facing model; its same exact interior correction remains paired.

Initial runtime base `5c88dc0318bca07d7f251a8e5ac41f22e8becab5`; refreshed at end to `cd1f9675aa249eba476b24492b1ee372ee62e750`. Entire production boat and generator paths byte-identical. Current production original GLB pin remains `b64759358e76a448eb40542ea690805cde18fb3a` for every unselected ship. No source re-pin for held models is part of the ferry-only candidate.

Exact source GLB Git blobs (old / latest):

| Model ID | Old source GLB | Exact latest source GLB |
|---|---|---|
| 6 Ice fishing boat | e8549974805bbbe24e36e66b2197578c41197a8b | 295499f1fb8b67e78073c3751ee500b4c1e342db |
| 17 Tug | 28efcfb5a4e21a5be7107e20c80faac54e3a9c40 | b60f8195e018ea89dcdda83b2c4d8e0b82221a44 |
| 19 Fireboat | 7b549d4e1d38c6ba395595d9b1cd497a70547110 | b3842f4d8b74e562b0260b4f00001b0005f2d38f |
| 20 Large ferry | 619e7a2263aed601e8ca2db8e696a42fdf9f2f13 | a1fd5e287f8ffb6369ec98d9e62a2017b26b820c |
| 20 Large ferry interior | 2add90e4888a2c99bd6cb17779d70701d32656cb | 918c2bee049918888e8ad72ddf611693fd5f537a |
| 21 Cargo ship | 8702e1d8ffe56f9aee058bff201a7799970f457e | 0d9ac4fdc7091fae7d76031c4dc6cf70950fe9d3 |

Author latest catalog blob `e814965ceb15b512de77c3f8c3ab4d0bd5a262b8`. Catalog dimensions, draught and node/axis records match; ice model's authored static hull centre descriptor changes 0.13 to 0.14 m in X, not runtime placement or pivot. 17 assigned placements (15 wet, 2 dry) of all unchanged 329 moorings. Do not add water to the dry ice #146 or dry fireboat #324.

## Independently reproducible ferry-only candidate

Candidate path `ferry-only/`: precisely 12 files. Eight text source changes and four baked SCNs. Manifest `ferry-only_candidate_manifest.json` contains every old/new full Git blob, raw SHA-256 and length. Unchanged production scene hash list `ferry-only_unchanged_scene_hashes.json` contains the other 68 of 72 scenes, including all held hulls and both other cabin interiors.
- `tools/country/boat_models.py`: only ID 20 and its room on new source pin; old 22 hulls remain original source. Only row 20 updates in `game/terrain/boats/catalog.json`. The existing three cabin selection IDs unchanged.
- `game/terrain/boats/bake.gd`: only ID 20 selects new private `b28_cabins_hull_back.gdshader` and `b28_cabins_glass_back.gdshader`. Each variant exactly old shader except cull mode. Cloth remains original double-sided shader. Other 22 boats and old shared hull/glass shaders unchanged; existing shore and water shaders untouched. No runtime loader/cabin/wind code change: exterior source UV2.x all zero; existing cabin.approach continues cloth-only wind as before (new room's 612 nonzero paint UV2 vertices remain on same no-wind update path as original, no new motion).
- `game/terrain/boats/decks.gd`, `ferry_rail_faces.gd` and `tools/country/boat_ferry_rail_faces.py`: only large ferry gets the previously authorized three rail closures. 196+74+74 =344 exact near-LOD author triangles. Original old DeckPhysics faces are bit-identical prefix. The earlier small-ferry rail work is intentionally not included here.
- `m20_0.scn`, `m20_1.scn`, `m20_2.scn`, `m20_room.scn`: exact latest author source, unchanged origin, original moving nodes and pivots. Existing historical 56 overlapping door-pane triangles removed by original approved bake rule, retained.

Godot **4.6.3.stable.official.7d41c59c4**, isolated actual bakes twice **4/4** canonical hashes match. All four also match the corresponding full-diagnostic build apart from random PackedScene node IDs. Direct baked raw SHA hashes differ between rebuilds only from these ID fields; canonical verifier decompresses, preserves every other serialized byte and zeros only the random node ID array.

| LOD | Old actual | New actual |
|---|---:|---:|
| Near | 35,393 | 36,951 |
| Mid | 9,779 | 10,678 |
| Far | 1,061 | 823 |
| Room (historical 56 faces removed) | 182,550 | 184,388 |
| Total stored triangles | 228,783 | 232,840 |

+4,057 stored triangles (+1.77%), 3,944,141 -> 4,228,044 bytes (+283,903; +7.20%). No GPU FPS inference; one visible hull LOD, separate near room and optional reflected LOD. Native reload checked per node, exact materials/triangle counts, original node pivots and UV/color/normal arrays. 45 surfaces: 31 hull back-face, 8 glass back-face, 6 original cloth double-sided. Normal runtime `main.populate` six visibility/reflection combinations correct; original far/reflection shadow suppressions intact. No errors.
- All 23 original collision banks compared. Only ID20 changes 2,148 -> 2,492 faces (+344). All **22** other collision banks exactly unchanged (including ice, tug, fire, cargo, rice and rescue).
- All 344 targeted rail triangles identical to the author geometry already reviewed by Clarify; actual reloaded paint triangle comparison 344/344 unique matches within 1 mm, max 0.551 mm (native packed-position quantization), no guessed geometry.
- Existing actual `cabin.fit` usable on new hull: 3 moving groups / 7 collision boxes. Original side-door pivots and centres, two main door panels, two glass boxes and ramp collider exactly retained. Both handle material boxes have ~20.92/21.12 mm size growth inward; outer protruding extent is retained, left handle X change ~2.82 mm. Existing on-mesh bound rule is untouched. This minor actual difference requires manager door clearance walk; don't call the boxes bit-identical. Native open side doors +/-90 degrees, ramp original 1.478153 rad raised/lowered by same existing mechanism, closed all zero. Near room proxy hidden at approach and restored on unload; actual turntable collision radius 2.58 m. No real player route claimed from this isolated scene.

### Independent review and rebuild

Use disposable full game checkout based on the latest verified production source. Verify the original Git blob hashes in manifest; apply only eight text files from `ferry-only` for a rebuild or copy all 12 if exact raw hashes desired. Then:

```sh
python tools/country/boat_models.py --godot /path/to/Godot-4.6.3 --only 20
python verify_b28_rebuild.py game/terrain/boats ferry_normalized_scene_manifest.json
```

Requires Python zstandard for verifier. Expected 4/4 canonical PackedScene hashes. Verify 68 untouched SCN hashes against `ferry-only_unchanged_scene_hashes.json`; verify catalog row 20 only, all other 22 rows and moorings unchanged. Never install full-diagnostic texts/SCNs into this checkout.

Clarify normal full game on original runtime: large ferry #225, Old City, world mooring **(11130.6, 0, 10331.0), yaw 0**. Nominal local-to-world review anchors in `qa/mooring_review_probes.csv`. Confirm original quay -> ramp toe (-20.12, 2.835, 0) -> hinge (-16.74, 2.59, 0) -> vehicle deck -> rotating platform -> actual stair bottom/top -> both lounge doors (closed blocks, open allows route) -> middle and upper exterior railing closure. Test both directions, lower/upper relevant stair path and head/side clearance, actual closed door and movement. Verify ordinary near/mid/far switch and window/proxy appearance with real GPU, no orange/black unintended glass. Native 1080p frame performance still not measured here. Existing author-approved routes from previous Clarify rail acceptance should be replayed, not presumed. If any route fails, hold this item. World coordinates are nominal original mooring, actual wet sway applies in full game.

## Four other ships: precise HOLD, not a collider redesign

The package `full-diagnostic/` is ONLY a frozen diagnostic of all five author models for the manager. 24 files, 16 scenes, 56 unaffected scenes; two actual bakes 16/16 normalized repeat. Total 328,251 -> 355,509 stored triangles; total 11,589,168 -> 12,305,346 bytes; 146 surfaces =112 private hull back +16 private glass back +18 original cloth. No other boats/route/position changes. Native per-scene source/LOD/material checks pass; 30 view/reflection combinations; original collision untouched except the same large ferry rails. Four HOLD despite passing source load.

| Model | Old actual n/m/f | New actual n/m/f | Old collision triangles (unchanged) |
|---|---|---|---:|
| Ice fishing | 12,024 / 4,333 / 1,205 | 14,014 / 5,688 / 1,856 | 56 |
| Tug | 27,642 / 5,030 / 766 | 33,928 / 7,672 / 925 | 100 |
| Fireboat | 14,778 / 4,416 / 1,102 | 17,007 / 5,901 / 1,123 | 92 |
| Cargo | 23,629 / 3,632 / 911 | 26,551 / 6,072 / 1,932 | 160 |

Actual native loaded render-solid triangles and same original collision shapes compared at exact source-author positions; sampled axis intersections not a capsule sweep. Seven critical independent native PhysicsDirectSpaceState raycasts also confirm actual collider hits/misses in both old and diagnostic. No new shapes proposed.

**Ice fishing HOLD #259**. Prior Clarify observed actual player through raised winch, not resolved by new cabin revision. Exact source winch local envelope X=2.1505..2.5495, Y=0.9..1.6995, Z=+/-0.42. All 400 unique winch triangles exactly unchanged from previous failed candidate; raw duplicates 544 -> 656 from additional backface corrections, not a new collider. Actual top at X=2.35, Z=0.32: old 1.29843 -> latest 1.69838 m. Actual original/new collision ray hits Y≈0.60007 m; native foot-height window Y=0.88..1.795 has no old/new collider. New cabin side at X=-3.35,Y=1.90: old visual Z=1.040949 -> new Z=1.123007, existing collider Z=.99 (old gap .050949, new gap .133007 m). New cabin remains closed; await exact collision treatment. Other ice sites #260 wet and #146 dry unchanged.

**Tug HOLD**. Source cabin new rear door/fittings at local Y=2.4,Z=-.6: old visible X=-2.600217 -> new X=-2.705247; actual collision X=-2.45 (native old/new confirmed), gap .150217 -> .255247 m. 33 sampled corresponding wall rays already had >5 cm visual outward over collider, one grows >5 cm. Lower exterior deck control points had support in old/new; do not infer entire route or ignore enlarged obstruction. Current closed cabin slab unchanged. All six tug placements remain original until manager decides. 

**Fireboat HOLD**. Author newly modeled aft hose outlet/manifold. Local Y=1.88,Z=-.8: old visible X=-3.599924 -> new X=-4.125188, actual collision X=-3.45 old/new. Visible protrusion .149924 -> **.675188 m**. 46 corresponding wall rays old and new >5 cm, six increased >5 cm; clear new external fitting unsupported by current shape. Do not inflate entire cabin or add action/gear collision by guessing. Two wet sites and one dry #324 retained.

**Cargo HOLD**. The source explicitly builds exterior walkways and stairs and entry alongside survival boats. Existing solid cabin boxes also block some visible new open passage. At local X=-43,Y=9, positive Z, visual wall old Z=6.699776 -> new Z=6.199821, actual native collision Z=7.55 (invisible block .850224 -> **1.350179 m**). 40 author-positioned vertical support samples on three upper walkways and four stair flights: 23 new visible surfaces lack actual foot-height collision where the old source lacked that visible surface; old visible/no-collider count for these samples 0. At X=-45.8,Z=+/-7.3,Y≈13.73 (fourth-level walkway) exact new visual top 13.759987 m, old/new collision absent in actual foot-height ray (13.11..14.025). 24 walkway ray cases and 16 stair cases retained in precise CSV. Do not count these routes as walkable or invent collision; seek author-designated supports/closed access policy and independent gameplay review, all four current cargo placements unchanged.

Exact side-ray/floor-ray reports, component audit, native raycast, 47 nominal local-to-world probes for all 17 actual moorings in `qa/`. The prior rice and rescue HOLDs remain untouched and excluded entirely. Old map water, routes and actions preserved. No cloud pictures; no true player FPS, full-game/capsule route success, or production merge claimed.
