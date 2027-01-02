# A18 — Maiqiu 11051, 11084, 11082 — HOLD / author-exact source assembly

## Pinned inputs

- Design PR #740: ce78262fc29fc8958b63b0cdb9efd3939b3666bd.
- Runtime PR #765: 18e80da7f7ad2e89626c950dc22226d9aa016d55. No production files changed.
- Author complete A18 rooms tree ac4c04216e8cebbfccf46b03234426f6cbcd3d1c (unchanged from prior design head). Instructions blob 7cc08e60c4cc3ed94765b73cdf8e99c5bca6821e.
- All 1,822 source files (1,816 unique blobs, 123,893,923 bytes) independently checked against Git object IDs. Isolated Godot 4.8 import updated 88 texture-import sidecars; originals restored and all hashes checked again before archival. No generated imports/cache, altered materials or invented objects in the source archive.
- Runtime exteriors: 372 exact verified files under game/house_11082 and game/slope_homes, including existing outer geometry, scripts/materials, held unchanged during tests.

## Static/import checks

Isolated headless project using GL Compatibility, no displayed frames or full world. Imported successfully, zero error lines. Author's exact check_rooms.gd exited 0 with final line "全部对". Counts:

| House | Rooms and items | Total |
|---|---|---:|
| 11051 | K1 115; S1 115; S2 101; S3 50; S4 61; S5 44; S6 76 | 562 |
| 11084 | T1 146; T2 71; T3 19; T4 88 | 324 |
| 11082 | R1 79; R2 124; R3 38; R4 45; R5 43; R6 76 | 405 |
| Total | 17 rooms | 1,291 |

Using existing exterior placements and unmodified author place_rooms.gd, mounted all 17 rooms. Source _clear_old removed 21 old slope interior entities (one mesh group, three lamps, 16 old collision entries, one stair). Both fake window-room nodes hidden; existing exterior lamp API still runs. Room origins X/Y/Z in metres after Godot transforms:
- 11051 (7316.2085,68.0000,8656.7422), storeroom floor 65.245.
- 11084 (7302.8701,64.5700,8640.8701).
- 11082 (7287.2598,64.2000,8528.1299).

17 rooms retain 326 collision-object nodes on author layer 1; 644 merged render mesh nodes across room groups. These are node counts, not runtime draw calls. Source merging, 30m mesh range with 2m margin, 24m outside hiding and 0.15s visibility cadence untouched. Four lighting phase calls set all 17 room day coefficients correctly; no world time mapping or shader visual validation.

18 door movements individually pass: six exterior main/rear leaves at 82 degrees, two cellar leaves -95/+95 degrees, ten interior leaves to specified -88/+88 degrees, all return to closed angles. Current runtime's original six main/rear constants remain 100 degrees; latest author outer scripts differ only by six exact angle substitutions. Exact replacement blobs:
- game/slope_homes/slope_homes.gd: runtime ab2c5b19b4cc57dc7746e5038e2ef052cbbb54de → source 014022ec88b2f0fdbad968dd47db9d1b879bb2cb
- game/house_11082/house_11082.gd: runtime cc76b6a9b1aba81bdc65e5e1194ca61309c0d5bd → source 5e3b10dbed70f89f70acf38b4c66cd578f4ab48f

These are documented dependencies only, not replacements applied to production.

## Stops confirmed in exact source assembly

**H1. Shared cellar portal race, 11051 M3.** Exact place_rooms.gd checks both exterior leaves at dispatch but delayed close callback checks only the closed leaf's key. Open left; close left with 0.30s tween; 0.10s later open right with 0.04s tween. After 0.35s, right exterior leaf remains open but inside["11051"].open["M3"] == false. Sequential open both/close one and close both pass. Assembly: 46 pass / 1 fail of 47 total. Ask author for revised source script.

**H2. Ten internal door leaves lack collision.** Each source moving-door scene is a mesh only, no collision node, and neither author house script nor object supplies a moving physics body. Exact production wall-capsule dimensions (radius 0.185m, height 1.27m, centre 0.966m above foot, mask 1|8|16) queried at 33 points 0.05m apart across each aperture, fixed local ±0.8m normal line. Physical probes for all ten closed doors find zero blockers across 33/33 samples, identical to open. No dynamic collision in current footpath refresh() covers these author room meshes without new integration. Ask author to confirm expected closed-door behavior and provide exact colliders; do not add them speculatively.

| House | Internal doors tested |
|---|---|
| 11051 | M5 kitchen, M6 parents' bedroom, M7 bathroom, M8 children's bedroom |
| 11084 | M4 bathroom, M5 bedroom |
| 11082 | M4 kitchen, M5 bedroom, M6 bathroom, M7 grain room |

**H3. 11051 M5 and M8 aperture floor support.** At offsets -0.05, 0, +0.05m along the source portal normal, production-style ray (+0.295m/-0.62m, layer 1|8, normal |y| > .48) obtains no walkable support, in closed and open state. M5 centre (7315.6797, 68.0, 8651.8389); M8 centre (7309.1128, 68.0, 8654.5557) metres, exact floats in JSON. Remaining eight inner entrances have 33/33 support. Production uses the actual world's height fallback if ray support absent, not included here; it may be lower than upper floor. Do not fabricate floor bridging. Ask for explicit threshold/floor support.

**H4. Exterior route validation pending.** Seven exterior apertures (cellar double leaves one opening) all block centre when closed and clear centre when fully open. 11051 front door straight line has two farther outside samples (+0.75m and +0.80m) touching existing Solid/pier_105, with last also touching existing rear-yard gate body. This alone does not establish that no route exists. 11051 front offset -0.30m, 11084 front and rear +0.10m each show one unsupported sample. All four exceptions and exact collision paths in JSON. Verify real route from street around retained exterior features after Clarify's A12/A16 work; do not move pillars, gates, platforms or original ground to pass a straight-line probe.

## Stair: local pass only

Original 11051/K1 ramp shape 4.115726m × 0.100000m × 1.060000m, normal-derived slope 42.6576 degrees, surface endpoints (7316.8110,65.2671,8649.0283) and (7314.4893,68.0559,8650.9707). Exact production-sized capsule and step/normal/ray thresholds across author ramp plus 0.25m beyond both ends: 72/72 support and no wall blocks uphill, 72/72 downhill, max step 0.06532m/0.06530m respectively. Lower floor 65.245m, upper 68.000m. This is not the full production character/controller or full-world walk. Production terrain/footpath.gd uses its own controller rather than author CharacterBody floor-angle and safe-margin parameters; do not adjust global settings.

## Required integration order once author resolves holds

1. Clarify checks actual A01/A07 exterior placements and A12 v6 + A16 approaches. Three A18 homes retain their authored individual platforms; A12 source explicitly omits them. v6 removes prior eight-gate lock restriction, has 54 active apertures/94 leaves; the 52 parking corner awaits author. Do not use v5 locks/numerical gate counts. Re-measure A01 rear-yard threshold (previously 27.6cm) after external integration. No A12 work here.
2. Import complete corrected author tree to game/rooms unchanged. Author source check must pass. Exact author six outer-angle fixes belong with review. Mount source assembly into actual child SlopeHomes.houses and Sample11082.house once per active wheat-region root (not wrappers a second time, not every frame). Retain RefCounted controller for that root, clean on unload.
3. Retire current coarse 11082 room occupant only on successful author-room ownership; terrain/rooms/main.gd::District.select skips 11051/11084/11090, not 11082. Prevent stale old mai_sample.follow resetting window_rooms.visible. Neither old 11082 furniture/render/collision group nor a speculative replacement should remain.
4. Route eight exterior room leaf changes through rooms.set_open; preserve three A01 yard gates and existing 11082 G1/G2 yard functions. Current mai_slope.follow drives yard gates only; mai_sample.follow independently drives old M1/M2 and fake-window logic. Route only M1/M2 to new API once owned. Ten interior keys use author's rooms.set_door; confirmed physical doors and any time-state/interaction mapping must be supplied. Do not invent universal auto-open or global weather/business logic.
5. Use exact author baked lights and local room look. Follow current environment exposure and ACES flag via rooms.set_tonemap; exact four source time labels require agreed mapping to game's continuous sky clock. No global exposure, SSAO, shadow, footpath or other material adjustments.
6. Clarify: full-world visit each room from both routes, check closed blocking/open passage, stair, full door sweeps, furniture collisions, unloading without duplicate furniture, visual day/dusk/night and exterior approaches. Re-run author check. Same three full-world locations before/after with doors open for 60s each, mean, slowest 0.1%, frames >16.67ms; stop/report if >1% exceed 16.67ms (author threshold). Existing isolated RTX3090 results are not actual-world or ordinary iGPU sign-off.

No production code, branch, art, lighting, gate, road, terrain or player configuration changed. Source archive is only a byte-exact installation package, not finished feature. No GPU/visual result or full-game player acceptance claimed.

## Reproduction

- Isolated Godot 4.8 compatibility project; source trees at res://rooms, res://slope_homes, res://house_11082.
- godot --headless --path <project> --editor --import
- godot --headless --path <project> -s res://rooms/check_rooms.gd
- Copy the three diagnostic scripts to project root; run each via godot --headless --path <project> --fixed-fps 60 -s res://a18_*_check.gd. They write JSON one directory above project. Assembly intentionally exits 1 for source portal race; collision/stair exit 0 after collecting evidence, not as full-feature gates.
