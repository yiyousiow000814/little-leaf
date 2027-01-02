# B52 + B60 + B21 station-front eight signals — HOLD, paired installation only
Design read 3d5ce93d39dfa99ad561b55047b546088fefa2a6, B60 release 10bcefc5; runtime read 5c88dc0318bca07d7f251a8e5ac41f22e8becab5.
Final refresh design 7e7809e439546c14f508465ee0f5bde815413458, runtime cd1f9675aa249eba476b24492b1ee372ee62e750: relevant B52/B60 design directories and Leaf game sources unchanged.
No production edit, install, branch, PR update, push, full-world render or personal computer use. No separate tower installation.

## Prerequisites passed
All four direct B60 game prerequisites exist and match author reference dc36c7c0 byte-for-byte by Git blob:
mai_sun.gdshaderinc, relative.gdshaderinc, town/station/shaders/leaf.gdshader, town/station/textures/leaf_spray.png.
The B52 required four shader globals exist in current project.godot. Palette transitive include exists, verified by clean static mesh load.
Original B60 397 source files and B52 64 =461 exact source/target/blob entries; all direct scene dependencies checked.
Current production has neither game/leaf_street nor game/leaf_clock. Placement B60 all 11 raw authored parts at (9100,66,7099), no rotation/scale.
B52 original location (9056,64.0339,7131), yaw -0.05rad, scale1; enable Square and SquareGround; part_b plaza remains hidden AND not in Body.
All 11 real authored ConcavePolygonShape3D resources read off-tree in Godot 4.8, 346910 actual collision faces.
Part a..k: 40235,80965,32180,7632,34670,19370,30850,17918,36536,33326,13228; backface=true for all.
Author visual triangles401964 includes hidden part_b plaza10050; visible391914 excluding hedge instances. Scene source assets remain untouched.

## Hard HOLD — west end must not get a step
Author says both extreme 14m portions are unchanged: new street starts at s14 and ends at s1070. No permission to alter old continuation.
Seam sweep using EXACT authored scope boundary straight segments (east 328..337 in a, west 694..707 in k) and authored a/k Body vertices.
19 points each .05m inside and .05m outside on the same cross section. Existing original Leaf street/earth archive hashes verified at current 5c88.
Old road hit surfaces were actual Asphalt triangles. All 19 east samples matched, new-old -0.00470..-0.00450m.
All 19 west samples had positive new-old heights +0.03014..+0.38040m; 14/19 exceed the existing Footpath.STEP=.295m.
Worst west point seam (8225.09685,7127.75710), old street00 offset5029187 face840 Y69.85157956,
new k_body face682 Y70.23197567, vertical step +0.38039611m.
Near central samples x8222.78..8223.55 / z7116.73..7120.41 show +0.377..+0.378m.
Exact k_road.res original mesh 1606 faces and k_body first 1606 faces vertex-for-vertex equal; face682 is actual carriageway,
NOT incorrectly classified sidewalk top. Verified with exact source dependencies, no shader parse error in final headless check.
Actual raw bank current modifications checked: street_fix, tactile_fix, crane_fix, motorway_fit, reveals, station_edges,
station_paving, station_lane, B21 crossings and grates, B14 tables: no entries for source asphalt packets 5029187/2523097/4426610/6547773.
The old East station grade/retire and local stone-lane domains do not cover the west end. Do not reinterpret as terrain or line-only error.
A compatible west transition/endpoint, or bounded permission to modify old 14m, is required from author. Do not independently grade,
shift the whole new street, lower only k, move the adjacent road, or install the eastern section or clock alone.
Audit B60-seam-check.json lists all 38 measured rows. audit-b60-seams.py reproduces from four precise old packet bytes and two actual author Body extracts.

## Paired clock ground and old geometry
B52 full original source unchanged; previous tower-only candidate must NOT be installed separately.
790 actual new B52 SquareGround projected intersections with supplied B60 absolute grade grid: 0 old/new terrain heights above source Square collider.
B60 terrain grid37548 exact absolute nodes, 110 separate delta-only hillock nodes, surface grid29576; all surface keys in absolute grade,
no duplicate keys or relative overlap. One written terrain value > road map by .056m at (9061,7151), but actual b Body has two
hits63.37109 and64.12732; the higher collider covers the terrain, so not a confirmed protrusion at exposed surface. Do not change source.
Existing old #411 near owner 5 packets 0,638,2337,2936,3510 total2128 faces; far mixed cell8355994 4830->3512 with
exact old four triangle intervals in manifest, keep neighbors. Old interior canonical owner 411 and Entry_411 must retire with whole square.
Current B60 retire CSV69 rows=46 move+23 remove; 14 plaza rows exactly match B52 15 removal records; include missing B52 (9054.07,7149.71)
once, not duplicated. Preserve explicitly kept mailbox/notice (9041.31,7111.74). B52 additionally specifies three round-table sets
(9046.0,7138.9),(9063.8,7144.6),(9064.0,7115.2); resolve exact old components, not entire mixed packet; old paving remains until paired activation.
The source author trial itself left old 411 shell visible, uses transient nodes and broad spatial removal/regrade, with /tmp assets:
not a production integration script. No blanket removal or destructive cut is authorized here.

## B21 / B19 positions — prepared exact reconciliation, NOT applied
Eight old signal positions match unique rows of current 148-site controller: 67,108,88,87,106,65,63,104
(in new source order; last current old position differs by 5mm). Preserve other140 entries and original old baked geometry cut records.
Author explicitly new eight vehicle lights including replacement of three old standalone pedestrian styles; use authored exact yaw/position.
B60 main lights64 IDs all uniquely exist in runtime old/new map, none skip/missing. 36 author moves,28 'unchanged'.
18 of 28 unchanged target XZ within .05m, 8 more within ~.061m rounding, two source-vs-later-B19 positions differ:
#773 1.010m and #10370 2.001m, with author known #10370 1.32m walkway. Author says B60 final map wins, but coordinate with B19/Clarify;
preserve existing model/photometry/old phase tuple, not reassign unrelated lamps. The two separate alley rows match IDs10463/10663 exactly,
both outside main64. Source target positions recorded; B52 seven new markers (five low street and two wall lamps) are not any B60 64
position (closest 26.4m), and must use the authorized B19 model/photometry path. Existing old #740 not in64; preserve until owner proves retirement.
Act on these only with coherent paired source, not an isolated partial update.

## Other scoped objects and grade integration
B60 source explicitly 13 crosswalks, 10 bus bays/10 shelters, 22 replacement hedge lines, one U-turn s439, zero old circular mid-road planters,
zero yield-triangle rows. Current author asset hidden plaza and new hedge meshes already included: do not regenerate.
For incomplete road-height sample grid, original scene Body supports 7/8 queried lamps, remaining #521 unchanged outside scope; keep old Y.
Moved alley lights, tree, display, shelter have actual Body support where grid incomplete. Three moved yard gates have no new-map or Body
height; exact author trial relative y deltas -0.021,+0.141,-0.013 are supplied, verify existing owned object/pivot before moving whole gate.
Two parked cars are sent outside authored new road area (9040.372,6982.41) and (9058.265,7168.794); trial nodes use old terrain-height delta,
not a fabricated new road surface. Actual support/ownership must be checked there. No guessed adjustment.
Preserve all other districts, other road sectors, house walls, old grade outside exact nodes, B14 Star, existing B19/B21 outside scope.
After author resolves west seam, run actual complete paired Godot player/vehicle QA: before/after surfaces, source-grade and old geometry
retirement/LOD/collision, both 14m seam walks and drive, two left-turn/controlled-axis junctions, all 8 signals and old cuts, 64+2 lamps,
all 10 shelters and crosswalks, 22 hedges, no duplicated old plaza furniture/ground/411 facades and interiors, clock faces/doors, all source
routes and authored camera comparisons. User currently requested no cloud visuals; Clarify full game review does not yet exist for this candidate.
