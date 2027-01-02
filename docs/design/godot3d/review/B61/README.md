# B61 – exact-author parking tower asset candidate; runtime HOLD

Pinned author 7e7809e43954; game 3329fe35cd69. Latest checked 9bb71e7425ab / fd0efdb07448. Relevant B61 models/design and game banks unchanged. The one updated B61 note directs #17288 to separate B62; untouched. #17302 inspection only. 22 Star towers and Sail #17297 untouched. No production writes, no PR/branch update, no visual render or user device.

## Candidate asset result
Four GLBs were generated directly with the original region lao.js outside() and kit.js geometry/texture program, Node+Canvas only, no renderer. Conversion maps exact authored bands/openings/materials/roof/exterior records. A temporary export copy substitutes only the unused room.js furniture import with a throwing guard; no geometry/material functions changed. Explicit Sakura/Crane upper facade panel rectangles and closed upper shell were used, not invented upper interior rooms. Authors' positions and right/inward vectors retained at scale 1. Source paths and blob locks in B61-manifest.json.

| Style | placements | triangles per original source model | material surfaces / textured |
|---|---:|---:|---:|
| Maple | 14 | 95,564 | 11 / 10 |
| Fogport | 6 | 129,460 | 12 / 10 |
| Cherry | 3 | 800 | 7 / 7 |
| Crane | 1 | 656 | 6 / 6 |

Godot 4.8 GLTFDocument: all four actual assets imported; 36 material surfaces, 33 with source textures, 36 real trimesh shapes. All four passed Y=0 floor ray, open entry ray Y=1.1m, blocked side and upper wall rays. Existing official large_plan/Home room payload shapes: 18/18 floor support levels across four types; Maple 120/120 spiral stair tread hits, maximum rise .177778 m vs production .295m step limit. These are local static checks, not complete player walk, native world mount, FPS or visual approval.

## Existing/missing rooms
All source component model IDs exist in the actual furniture catalog. Existing official builder generated:
- Maple 14 new eight-level rows (8 rooms, 120 steps, 681 collider records, 25 lamps, 16 furniture items per tower).
- Cherry 3 new single-level rows (1 room, 20 collider records, 4 lamps, 1 cabinet each).
- Fogport six already-existing eight-level rooms (8 floors/9 rooms, 502 collider records, 32 lamps and 17 furniture items each).
- Crane one already-existing ground room (20 collider records, 4 lamps, 1 cabinet).
Existing seven furniture layouts exact. Existing room counts, light and door data agree; raw room bytes differ with wedge triangle arrangements (64/64 Fogport, 6/6 Crane). Keep seven native room/furniture payloads unchanged. Their newly generated files are QA references only. New 17 room/furniture rows are staging candidates only and must not be activated before matching shells.

## Exact old retirement
24/24 authored floor elevations equal current anchors. Actual 48 owner-indexed near packets (24 Iron + 936 Walls tris per tower; 23,040 raw triangles). Old paint strips extend outside the 8x8.4 tower footprint; never delete broad boxes. 23 skyline owners individually exactly matched 616/616 source large triangles, index ranges per cell recorded in manifest.
Crane #17328 actual preexisting entries/crane.bin cut Removes Walls [100,108), adds 24 static +16 moving gate #965. Actual skyline matches 608 original, 12 appended static +8 appended gate large triangles, exactly 628. Retirement ranges [11951,12571) and [12940,12948) of mixed cell 4945370. Other 23 have no existing entry-bank record. Total effective old near 23,072 / effective old skyline 14,796 triangles. No actual runtime retirement executed.

## HOLD before integration
1. Direct author geometry totals 2,117,712 triangles across all instances (91.9x old raw). No source B61 near/far assets or new threshold given, so do not use full originals at all distances or infer separate B62 rule. Native manager must verify exact appearance, scoped LOD/optimization and FPS. No new far proxy invented in this package.
2. Runtime must mount only exact ID transforms; retire those source-owned near and far records and the old gate (not shared cells); ten Fogport/Cherry/Crane roof caps are 24.9m vs old 24.8m cell heights; expand only each target cell bound. Full terrain, threshold, physical player traversal and world stream lifecycle still need native checks. No global color/terrain changes or asset scaling.
3. Crane current legacy dynamic gate type1 translates. Author new upward gate is 85% raised in reference. Clarify scoped behavior rather than silently dropping functionality or duplicating old gate. Hold this ID until resolved.
4. Complete the 17 missing interior/furniture rows only with matching shell lifecycle. Existing seven must not be replaced. The append utility is a separately staged, source-locked procedure (see its test log); never activate incomplete development.

## #17302 inspection only
Actual old Godot physics rays: 3.12 and 9.2m hit, 6.2m and base 0 missed. Cached original game ground source blob 49f0b96489ccbfe653c61496dd097ca7b3d8a3e7 center/near median RGB (166,173,112), green. Old #17278 similarly hits 3.12 and 24.2, misses 0,6.2,9.2m. No modifications.

The staging-only append utility was also actually run against exact seven pinned native production bank files in RAM. Added exactly 14 Maple +3 Cherry room and furniture rows; all previous payload bytes/indices identical. 54/56 unrelated area zone compressed payloads byte-identical, within target zones unchanged 1,886 Maple and 768 Cherry cells retained; changed only 67 Maple and 14 Cherry cells, one new Maple cell. The generated seven-file outputs are kept in isolated RAM; compact portable package includes exact append source and raw data, not duplicating existing whole native banks.
