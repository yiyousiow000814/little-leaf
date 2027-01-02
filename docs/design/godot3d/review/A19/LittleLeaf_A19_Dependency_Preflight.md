# A19 Bridgehead Village tea pavilion #2012, source-only preflight

**HOLD — not an install candidate, not a Godot PASS.** No repository changes, commits, PR updates, desktop use, rendering, or gameplay. Scope: author v2 pavilion exterior and interior together; grass/turf shadows remain a B50 dependency, and A18 remains unopened.

## Original source identity
- Design #740: `93a794301511ca44cfb05b8c38ff406515c43f35`; A19 resumed in source v2 at `5f89587c`.
- Game #765 baseline inspected: `0b8f103e800418d4fda44a13c3c9d3f67a607987`.
- Author instruction and checklist blobs respectively `f93c458beb4e5e16c5d3624be3706ee943a3853a`, `5ae8fd4be39ed51d07e29a718d0a415b08feef20`. Full exact source path prefixes and source Git blob hashes are in the JSON manifest (filenames must remain exactly as authored).
- Original pavilion package: 605 files (16 GLBs, 270 binary resources, 314 scenes, 3 scripts, 2 UID metadata). Two exact source trees and file hashes are listed in `a19-dependency-preflight.json`. Do not remake the pavilion or split exterior-only from the ten-room interior.

## What the static source actually proves
| Room | Shell | Furnishings | Moving | Total |
|---|---:|---:|---:|---:|
| T8A |31|88|13|132|
| T8B |19|31|7|57|
| T8C |12|7|3|22|
| T8S |9|1|1|11|
| T9L |42|98|12|152|
| T9P |21|20|11|52|
| T9Q |13|10|3|26|
| T9C |13|9|5|27|
| T9W |8|20|2|30|
| T9K |13|20|6|39|

Total **548** pieces; all ten room scene definitions have the three light/floor references; exterior has 31 direct collision nodes and all 12 required model nodes. Author root position (7762.0, 78.72, 5035.3), yaw 144.386 degrees; M1 main door swing 86 degrees; kitchen slider travel +0.925m; family door slider +0.885m; interior hides at 24m. Author door animations and original assets unchanged; do not infer new opening triggers. This confirms textual structure, **not** mesh loading, textures, collision functionality, actual movement or visual quality.

## Exact dependency closure, incomplete
317 pavilion scene/script texts parsed (319 including UID companions). 803 reference edges; no unresolved explicit text paths at these pinned trees. The one already-existing runtime path directly named is `maiqiu_houses/house.gd` (Git blob `f5b17755bd6bf8f7320fd008434fe9d4fe7cf3ec`, matches authored script).
Author explicitly links the shared source folder from the three-house interior package, without changing it. Precisely **62 direct shared dependency paths** are referenced: 61 shared mesh .res and `rooms/shared/room.gd`. Its original .gd.uid is separately identified. Current game has no `game/rooms/` source tree; `game/terrain/rooms/` is a different existing implementation. This is the exact **text-only lower bound**, not the complete dependency graph. **347 binary files** remain to be recursively checked: 270 pavilion .res, 16 pavilion GLB, 61 shared .res. Explicit text-path missing count 0 does not rule out missing binary dependencies.

The linked shared author tree contains 1,507 entries; do **not** install all 1,507 entries or bring A18's room scene definitions into the game. The lookup-only JSON is an authoritative path/hash directory, not an installation list. A19-specific shared dependencies can be staged inertly only when actually reached from the pavilion; never activate A18's `rooms.place_rooms`, open its doors, or add its rooms. If transitive resources depend on A18-specific scenes or unknown content, stop and report. Reuse existing house script and current runtime material shaders: five house shader hashes differ from newer author files, and author explicitly directs use of existing material programs. No global shader or color change; B50 grass/shadow remains separate.

### Manager verification procedure, isolated scratch checkout only
1. Pin/check both refs and verify each pavilion and exact direct shared file against its Git blob hash before copying the original object bytes to their authored `game/`-relative paths in an isolated checkout. The 605-file manifest is not a patch. Preserve exact names, UIDs and any reached import metadata. Do not stage other homes or blindly copy the shared tree.
2. Recursively enumerate dependencies for the 347 named binary resources with actual Godot resource import/dependency tooling (`ResourceLoader.get_dependencies()`, interpreted using its UID/path form; examine GLB external URIs as well). For each reached `rooms/shared/` path, resolve its exact source Git hash using the lookup-only table; check any textual dependencies and their exact companion metadata. Repeat to a fixed point. No invented asset, unresolved path, silent import-fallback, texture/material substitution or global shader override. Flag syntax/API mismatches against existing materials; only the author resolves ambiguous visual or semantic differences.
3. Run the author's unchanged `godot --headless --path game -s res://rooms/qiaotou_2012/check_2012.gd` after import. Source checker Git blob `6fbb6170b75878d6d3af6d6b5264b9067d203177`. It must print the original 548-piece line and success line, exit 0, verify nonempty meshes/light maps/floor maps and 31 collision children. Preserve stdout and check log; this preflight has NOT run it. Verify source courtyard layout and all source door behaviors with actual player/physics.
4. Only after dependency closure and source scene pass, integrate entire original A19 exterior+interior together and perform old-geometry retirement below. No change to another building, A18, nearby utility fixtures, route, grass or B50. Repeat source checker at the candidate head and verify normal streamed activation/unload, no duplicate rendered/collision geometry, all authored door operations, room/floor transitions, lighting APIs and automatic distance behavior. Author has specified 47 route checks, daytime/nighttime exterior and interior photographs, and three 60-second 1920x1080 fully-open-door tests (record average, p99.9 frame time and frames over 16.67ms; >1% over budget means stop, no arbitrary simplification). Actual GPU/full-world evidence belongs to the independent manager. No FPS or visual approval claimed here.

## Existing #2012 exact retirement plan (not applied)
The current production atlas/index verified by original Git blob identity. Seven old homes records in qiaotou cell 12 match the ordered #2012 records in the village index, **4,466 stored triangles before production overlays**:

| Old packet offset | Stored triangles |
|---:|---:|
|84107|2142|
|102059|378|
|105461|24|
|105883|14|
|106205|1894|
|121081|4|
|121254|10|

The raw `homes.bin` and `village.bin` geometry have not been decoded on this preflight; current village.bin differs from an older available cache. Verify record identities, owner and exact geometry masks against the pinned current archive before retirement. Do not delete cell 12 (49 home references include neighbors) or whole village packets.

- In `game/terrain/places/main.gd` the old `bridge_tea.open` and isolated old tea-bin injection at 105461, special slots at 105461/105883, and tiled-face conversion at 121081 must not duplicate the new author scene once the original old #2012 groups are retired. Check the old bridge-sash/hand regional overrides and far/near path for #2012 only, and leave all unrelated household overlays untouched.
- Preserve the `bridge_tea.utility` hook at village offset 3879743, cell 29, unrelated nearby utility pole/wire. It is not part of the 2012 replacement.
- Exact author front path/rail correction only in village offsets 3443219 (cell23, 2,976 packet faces), 3502217 (cell27, 4,606), 3559737 (cell28, 264). Use the author's local x interval [-7.3,-3], inward v [-2,2.6], and specified portions, never erase these entire packets or rebuild the slope. Independently check path and rail neighbors before/after.
- Old entry hinge (7758.61799,78.21,5032.87768), old yaw -2.52005285 radians, width 1, height 2.15, plus `TeaHouseSill` in `terrain/entries/main.gd`. New author floor Y=78.72. Retire old entry and sill together when the author scene supplies the new ones. Do not simply delete the entry record: current entries code looks up `region[1]["2012"][0]` to add the sill. Removing without guard would break the regional load. Check approach step, threshold and collision continuity.
- Old generic room data exists for #2012 in `town/furnish/qiaotou.json` [0,916,2855] and its original interior-data bank. The existing `terrain/rooms/main.gd` selection does not skip it. Suppress only the exact old #2012 room when the complete author scene is loaded; never erase neighbors or activate A18.
- Current and source path hashes, full record/cell matches, separate materials hashes, and numerical scope are in `a19-runtime-retirement-preflight.json`.

**Stop/resume condition:** exact binary dependency closure plus author scene headless pass, then verified original geometry retirement and normal-game GPU/physics acceptance via Clarify. No implementation, PR or source asset changes made.
