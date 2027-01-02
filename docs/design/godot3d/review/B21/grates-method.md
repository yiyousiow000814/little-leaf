# B21 — three held crossings and six relocated drain grates
**Authored source:** 740 c96d0c031687880eaea9a1fa8958bde4814ccbcb. **Runtime base:** 765 9ad644b26ba4a14c57e150364866d465db21629e.
Review-only candidate; no game visual capture, no commit or push. The independent full-game project must validate before integration.

## Source and exact scope
[Latest map answer, line 750](https://github.com/yiyousiow000814/little-leaf/blob/c96d0c031687880eaea9a1fa8958bde4814ccbcb/docs/design/world/codex/%E5%9C%B0%E5%9B%BE%E5%9B%9E%E7%AD%94.md#L750) explicitly instructs moving the six grates, without cutting white lines. The three held crossings are Little Leaf #73/114, #78/119 and Xingchuan #14, whose three zebra sets and six warning pads match the current author small-object features exactly. Signal #63 stays vehicle-only; station-front signals #64 and #66 stay held. No lamp, traffic-light model/phase/position, station frontage, parking, terrain, or existing approved crossing changed.

The existing 12-crossing bank has exactly 93 packets, 871,117 bytes and unchanged SHA256 6e7e51a50a8fb36e5280b1377c4c44c4d8cd3cad588f8582320b28ca3bdd8d42. All 15 existing street/atlas/grade input files used in this work matched current runtime Git blob IDs. Latest author road polygon/material and centerline geometry, clipped to 12 m of all affected objects, has exactly zero difference from the original production survey. The previous full 15-crossing test was separately checked against the already accepted 12 bank as per-face position, normal and color multisets; only 35 target-local packets were retained. Four non-target packets with candidate sequence/tessellation differences were explicitly excluded. Added/removed target faces lie within 4.611 m of an old/new held marking center and have zero projected intersection with the already accepted 12 crossings' white stripe/warning pad footprints. The existing 12 bank is preserved byte-for-byte. The new overlay runs after it and modifies only the exact scoped differences; unchanged current faces retain their original byte order.

## Six source-exact moves
All source grate identities, angles and scale unchanged. Each has 100% existing road-polygon coverage before and after and has real actual road support. No kerb or asphalt is moved for a grate. Drain grate source geometry is 0.694 x 0.346 m, original ten rectangles, twenty triangles, existing original colors, lifts 11/14/17 mm above road support. All six old grates removed exactly and six moved grates added at their authored points in the same original Drain atlas packets, with no change in count or material, no atlas expansion. No new solid collision face for grates: the original street author emits Drain as non-solid decorative geometry; existing road support remains. The same street visual/physics packet path is used for the three authored lowered kerb ramps; no global terrain change.

| Crossing | Exact old (x,z) | Latest new (x,z) | Road support Y old -> new | White-line gap |
|---|---|---|---:|---:|
| leaf 73 | 8502.80, 6801.20 | 8501.05, 6798.59 | 83.5039 -> 83.5731 | 0.4051 m |
| leaf 73 | 8510.60, 6795.90 | 8508.88, 6793.34 | 83.5063 -> 83.5935 | 0.3989 m |
| leaf 78 | 8492.30, 7411.20 | 8489.67, 7410.39 | 46.1990 -> 46.2000 | 0.3988 m |
| leaf 78 | 8495.60, 7400.40 | 8493.00, 7399.60 | 46.1986 -> 46.2005 | 0.3961 m |
| star 14 | 25298.00, 10343.70 | 25296.71, 10343.70 | 14.8200 -> 14.8329 | 0.4013 m |
| star 14 | 25298.01, 10356.21 | 25296.71, 10356.21 | 14.8199 -> 14.8329 | 0.3969 m |

Original projected zebra overlap total 0.86426551799 m² -> 0 m². New minimum white stripe gap 0.3961 m; warning pad gap 0.2405 m. Independently intersected every new grate with every actual local Marking triangle (not just the three zebra source features): 6/6 zero actual intersection area and zero overlapping faces. Road support uses the actual underlying road triangles; zero boundary fallback, source vertex lift range 10.99–17.03 mm, midpoint lift range 10.98–19.98 mm. Changes in absolute height in the table follow real road grade, not a guessed vertical offset or drainage simulation. Grate count/triangles stay 6 and 120, respectively. The current lamp #536 has already been placed by other work at (8493.24,7398.33); this candidate retains it and every other lamp, including #505 and #10400. Current #536 center is about 1.29 m from new grate 4500; verify in actual game, not treated as a movement instruction.

## Exact crossing and native data checks
35 full-width authored white strips, 6 tactile pads (4 Little Leaf pads x30 rectangles, 2 Xingchuan pads x90 rectangles) verified projected area against source. Two relocated old zebra/pad sets are removed, with original approved 12 intact. Nine static parallel geometric support routes: 3 lines per crossing, 0.1 m spacing, total 1,209 sample points, all finite actual support and no fallback; maximum adjacent height difference 0.027606 m. This is not player collision or a gameplay walk.

| Crossing | Stripes | White projected area expected -> actual | Route sample points | Max adjacent support step |
|---|---:|---:|---:|---:|
| leaf 73 | 10 | 16.64000 -> 16.63932 m² | 354 | 0.02484 m |
| leaf 78 | 12 | 19.96800 -> 19.96761 m² | 414 | 0.02403 m |
| star 14 | 13 | 21.63200 -> 21.63183 m² | 441 | 0.02761 m |

38 packets, 76,658 -> 86,514 triangles, remove 1,949/add 11,805, net +9,856; existing Drain 120 -> 120 replacement triangles. Kerb 27,069 -> 33,516; Marking 12,051 -> 12,260; Sidewalk 35,808 -> 39,008; Drain packet contents total 1,730 -> 1,730. All addition triangles are nondegenerate; all atlas bounds unchanged. New bank 277,710 bytes. No separate render or physics loop; one immutable per-load packet lookup after the current 12 loader. The shared grade banks are unchanged.

Godot 4.6.3.stable exact native headless isolated replay loaded original bank and new bank in production order over all 38 verified real packet inputs. Full position/normal/color SHA256 before/after each stage; **38/38 matches, FAILURES 0**. No scene capture or actual gameplay physics performed by this check.

## Three candidate files
- game/terrain/places/b21_crossings.gd: cfb0a84a1eb170be1278f5c887c470e26004c721 -> 48270421b6d5f407e4e88b71e6dbd91f1ee45ff4; 2,295 bytes; SHA256 5cc5f84b0167d03d5cd4c9b5a2a617928c19eb149afd0a466d83bbe66697701c.
- game/terrain/places/b21_grates.bin: NEW -> 7d54dfa822231c10c012879dae9dab07705537c8; 277,710 bytes; SHA256 a4658fc2f692ba3dbd7cec2823c5d97e9169898d0249994efdffd9cc04415da3.
- game/terrain/places/main.gd: 4634aebc6f661a2e95f7ae264ccb9880719cea8b -> 30890d4fc10183c5404f86e42dad4c78309c52ec; 79,581 bytes; SHA256 26c624997bdff7f09ce5dc372f5f2613501434644a58c5a6c9ecb603de3f4498.

The original bank loader changes only to accept an optional alternate path; default behavior unchanged. The main places loader gains one instance and one call immediately after the original bank. Original 12 bank, world_lamps and primary atlas/terrain assets are not part of the candidate. The supplied headless replay scripts carry exact base packet inputs extracted from the pinned authentic street archives as evidence, not additional production files.

## Separate full-game review (Clarify)
Overlay only the three candidate files onto an isolated current runtime checkout whose affected paths still match the provided base hashes. Preserve all other project work. Confirm each of the three full-width crossings at the actual player eye, from both approaches, including correct light orientation/stop lines, tactile pads, lowered kerb and adjacent sources. Walk across the intended crossing in both directions and demonstrate the gutter grates are no longer through white paint or tactile tiles, are supported flush to the graded road, with no visual artifacts or unexpected collision. Check nearby current lamp #536, and keep it unchanged regardless. Verify the 12 approved crossings remain untouched; station-front #64/#66 stay held and #63 remains vehicle-only. No full-game, FPS or visual acceptance is claimed here. Do not merge before the independent project approves.

### Portable no-display replay
The evidence folder contains native verify.gd, native-probe.json/bin, project.godot and native-463.log. To replay on a disposable minimal project, put candidate b21_crossings.gd and b21_grates.bin and the existing exact original b21_crossings.bin under terrain/places, copy the three native assets and verify.gd/project.godot to project root, and run:

    godot --headless --path <disposable-project> --script res://verify.gd

Expected: B21 two-stage packet replay: 38 old12=>followup packets; 76658 => 86514 triangles; FAILURES 0. This is not full gameplay validation.
