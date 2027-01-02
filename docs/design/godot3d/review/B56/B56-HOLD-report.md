# B56/B16 — Dukou #11202, HOLD (read-only intake)
Current reviewed design b40cc1b38dc1de46bdc31ce174e4eefc013e5159; B56 source unchanged since the assigned e9d48f2 revision.
Runtime dc36c7c056ec0ce9dcbdf6b8d618bc5afdbd6d67. No writes to production, no branch/push, no PR update, no render or personal device.

## Hard prerequisites
Owner's released instructions explicitly say import A08 first: game/maiqiu_houses/house_day.gd plus day/.
Exact current A08 source dependency count = 25 files; current runtime has 0/25 expected paths, 0/25 matching blobs.
Current maiqiu_houses contains the separate 11090 house.gd, materials, yard tree, not the authored A08 program.
B56 original package = 44 files including 41 GLBs; current runtime has 0/44.
Manifest lists every original source/target/Git blob; it is NOT a proposal to integrate A08 or other 69 homes.
Do not substitute old 11090 program, reconstruct geometry, or stage B56 before approved A08 is present.

## Old near/far shell and inside steps
Only #11202 owns the following six records in wheat/dukou/homes.bin:
391562 Timber 2216 -> 1700 after existing window replacement;
410581 Windows 392 -> 294; 414019 Walls 22 -> 22; 414423 Panel 30 -> 30;
414951 Joinery 1702 -> 1422; 430159 Panel 4 -> 4.
Original 4366 triangles; effective post-window 3472 (not a final render count).
Original compiled atlas mixed building cell 16745466 contains 54 records (52 home + 2 village), only six #11202; retain all 48 others. The existing skyline deliberately forces the same corrected full cell at long distance because #11202 moved. Exclude only owner records, never clear the mixed cell.
dukou_halls.gd header.move = same six offsets, SHIFT(-3.31,0,.50).
dukou_windows.bin replaces the 3 listed materials already offset by ORIGINAL(-.74,0,.11);
existing runtime applies additional (-2.57,0,.39), not a new placement.
Entry door original village.json x10086.2430 y50.83 z8556.9098, shifted to x10082.9330 y50.83 z8557.4098 by dukou_halls.entries().
rooms/main.gd shifts the old #11202 plan by the same vector and mounts Interior_11202.
Exact current interior payload: town/interior_data/dukou.bin; one #11202 plan, index offset 10468 relative to payload bank start, absolute 16100; compressed4203 / decoded23202 bytes.
Original collision boxes at indices [1,3,5,7,9,11] (config solids), width1.00m, depth.28m, Y tops 51.00,51.17,51.34,51.51,51.68,51.85. The old lower landing is box0.
No patch for #11202 in dukou_halls.cases, stair_fixes, porch/index, or answers22. This actually confirms the six legacy indoor steps; old room/pivot and their collision must not coexist with authored replacement.
External seven steps are described by the author. However current dc36 runtime raw village/homes and effective window banks did not identify their unique current packet, and all eight dynamic stoop files contain zero #11202 records and zero Dukou records within 20 m (22 total Dukou records). Do not delete one by assuming it is a nearby staircase; verify actual active old game route with Clarify. The existing Ferry11202 custom paving and ramp program is not itself seven discrete steps. This remains a second HOLD, not a claim that the exterior seven steps are absent.

## Ground / gate / adjacent objects
Exact authored pose (10082.93,51.85,8557.39), yaw98.755deg, scale1. Author local X right, Z street.
Yard/house clip requested X[-11.1,8.0] Z[-13.7,3.4]; pedestrian new pavement X[-11.6,8.1] Z[3.19,6.03]; the public road is explicitly unchanged. Do not use the author's preview-only broad cut script: it masks to X[-31,25] and Z range extending far into street, and shrinks every MultiMesh in the rectangle. It has no production owner or collider safeguards.
Existing old dynamic Ferry11202: village_survey.gd mounts FerryYard.new().mount for village, ferry_yard.gd GATE(10086.58,50.80,8564.47), SPACE(10083.80,50.83,8564.90). Adds the old GLB piers and carriage, gate box/track/rail, paved ramps/lips and collision. Remove the exact private yard mount only when replacement can be loaded. Current old parked vehicle #152642 has dedicated park() path; do not delete or move it without an authorized source decision.
Existing ferry_yard.gd grade() modifies the local 1m terrain lift around source O(10082.93,50.83,8557.39), and trim() patches Cobbles offset2897319, raw expected post-existing-cut 24832 faces, removes interval[8788,8854) and adjusts return 20070..20300. level_skirt() and village_survey.gd fence processing use shared Fences packet5391372. Existing terrain world.gd loads shared foundations and then calls ferry_yard.grade. dukou_pads.bin contains 26455 entries in page13_11; 297 grid points are in the authored house/yard rectangle. Do not remove entire foundation page or leave old grading active under new ground.
Raw packet spatial audit (for scoping only; NOT deletion mask):
Highway offset2463484: only 1 positive projected triangle intersection with new pedestrian rectangle (index15910, overlap0.00031 m2); maintain public road unchanged.
Cobbles offset2897319: 122 positive projected fully within yard; 5 intersect pedestrian rect (1 full +4 partial).
Walk offset3353914: yard38 (11 full,27 partial); pedestrian176 (93full,83partial).
Stone offset4173021: yard26 positive projected (22full,4partial), additional vertical pieces not counted by this 2D area test; some components extend beyond author rectangle and down to Y41.674. Never drop whole bank or complete cross-boundary facility.
Kerb offset4369314: pedestrian35 positive projected crossing boundary; vertical faces additionally require ownership-aware cutting.
Fences offset5391372: yard1506 positive projection (1433full,73partial); some connected retaining sections extend beyond rectangle. Preserve other owners.
Props offset13110765: yard1543 positive projection; current original props include third-party/shared existing content, no blanket removal. Source walls/old posts/iron plate must be resolved by exact owner/component and actual effective cuts before any candidate.
Protected source round tree at (10071.5,47.299,8561.6), local(-2.421,-11.938), lies INSIDE the requested old geometry rectangle. Preserve it explicitly; broad preview MultiMesh cut would remove it. Nearest village source lamps are all >=20m from house centre. Neighbor anchors 11203~17.00m,11204~17.69m,11201~22.05m,11205~22.87m; bound margins for nearby original Timber are only ~0.215m left and ~3.327m right relative to yard clip, and #11203 nearest local z -14.989. Do not touch any neighbor.

## Author scene acceptance
New author original scene/script, material values, pose and gate mechanisms are immutable. Source front11202.gd encodes 25 fixed blocks, two ground wedges, two moving gate collision boxes; author gives six outside steps 17cm rise/28cm run, M1/M2 inward90deg, small gate right hinge inward90deg, car sliding3.42m. Author says empty 4.6.3 test passed; not our current game acceptance. The source leaves interiors as false rooms with no furniture. After A08 prerequisite lands, Clarify must load the exact source package, remove only verified previous owner polygons/old collisions/old private mount and obsolete local grade, prove real old exterior flight is retired, check both gate approach routes and all three doors as authored, compare old public road and adjacent objects, test boundary seam and complete actual player collision. Do not claim actual runtime route or FPS from this read-only audit.
