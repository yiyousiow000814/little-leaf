# B28 rescue-only author revision 7415c7e4 — HOLD

Read-only targeted verification against author PR740 head `9bb71e7425ab48522f65096fa9ed42067ec46134` and runtime PR765 head `552374ecca040b5d8b253b08e5f65681c6b97598`. This review does not change the separately accepted large ferry. No production files were edited, baked or pushed.

## Author's repair verified

The rescue GLB is exactly `6f48470ec461f85c8ad3089f510eb92ad57a5a75` (1,403,744 bytes), from author 7415c7e4. Source subtree unchanged through the tested latest 740. The preceding 38e7401c GLB was `0747961d57e97521440b2abbc195b7d8bc1f07bb`. The author's new GLB changes only the aft rescue ring, its bracket, the two door rails and the far rear wall:

| LOD | Previous source faces | Latest source faces | Unchanged geometrical triangles (10µm coordinate tolerance) |
|---|---:|---:|---:|
| Near | 14,710 | 14,710 | 14,422 |
| Mid | 4,807 | 4,839 | 4,679 |
| Far | 958 | 960 | 920 |

The 176 changed connected ring faces give an actual diameter 594→530 mm. The ring's maximum Z and the adjacent negative-Z rail's minimum Z give a 28 mm overlapping projection before, 9 mm separating clearance after. At every actual ring vertex, the author's rear-wall width profile gives 43.7 mm projection beyond the wall before and a minimum 27.0 mm inside the wall after. Its bottom Y is now 1.770 m, exactly the bracket top Y (1.770 m). These are geometrical source checks of the repaired ring, not a new collider or an in-game final visual sign-off.

## Existing runtime collision still conflicts with the author model

Current runtime m18_0, m18_1, m18_2 are exact preserved blobs `b8821b067b58c0aeafef78a44652732f2d0d9f23`, `2a7fe8cdf14d0caa6ac34162e175dc29f7b16774`, `43b61fa094dec896a9666e0dfcb8a7d2cf328105`. Actual Godot 4.6.3 loads all existing scenes and the new GLB: faces 20,288/4,114/1,011 → 14,710/4,839/960.

The actual Deck.attach generates exactly 68 collision faces both before and after the approved large-ferry integration. Packed collision vectors and 10 real native physics-ray results are byte-identical across 76e0bba and 552374e. Latest raw visual data and current actual production PackedScene arrays were independently loaded by Godot; forward intersections are sampled in ship-local metres:

| Point (X,Z) / feature | Existing visible surface Y | Author visible surface Y | Existing collision Y | New visible minus collision |
|---|---:|---:|---:|---:|
| (-4.04, 0), engine hatch | 1.399978 | 1.449996 | 0.984846 | 46.51 cm (old 41.51) |
| (-3.45, 0), aft seat | 0.988583 | 1.384939 | 0.980308 | 40.46 cm (old 0.83) |
| (-3.02, 1.18), stretcher | 0.962807 | 1.601511 | 0.980865 | 62.06 cm (old -1.81) |
| (2.015, 0), fore compartment | 1.456579 | 1.616218 | 1.145889 | 47.03 cm (old 31.07) |
| (-2.50, -0.85), ordinary port aft aisle | 0.975623 | 0.975617 | 0.982018 | -0.64 cm |

Three raised-object-only native rays (seat Y1.55→1.15; stretcher 1.70→1.30; front compartment 1.85→1.35) have no hit. A further closed-cabin torso check finds the rear visible surface at X-1.688037 vs collision X-1.580000 (10.80 cm), and the near side walls at Z+1.119987/-1.124004 vs collision Z±.960000 (16.0/16.4 cm). Side-wall mismatch substantially predates the buoy change. These are direct source/mesh versus native collider measurements, not a human traversal or collision reachability simulation.

All seven runtime rescue ship placements remain unchanged and wet (Y=0): #172 Haimen; #176/#177 Long Bridge; #179/#187 Wind Ferry; #194 Lamp River; #202 Maple. Runtime moorings blob `8e4502dad030d4cbb549332bd747d432583ef82d`. No route or player traversals claimed.

## Decision

The ring revision is geometrically good, but **hold rescue ID18 entirely**. It is a full cabin/seat/stretcher redesign relative to the production resource, not merely the small ring correction. The current 68-face collision is visibly inconsistent. The author explicitly says rescue cabins are visible from outside only and doors do not open; that does not authorize treating the exterior seat, stretcher, fore compartment or cabin envelope as pass-through. Request the author's correct walkable/blocked surfaces for these specific places. Do not invent collision, cut the original new model, or move any boat to bypass the conflict. Keep the exact old seven rescue boats and the already accepted ID20 ferry unchanged.

This was a headless geometry/physics check only; no rendered images or native GPU FPS. Once the missing collision policy/geometry is supplied, rebuild only rescue ID18 under the current ferry-aware source selector and verify 69 other scene files plus the new large-ferry cabin unchanged. Manager performs real route acceptance.

Evidence: `qa/native.json`, `qa/native_76e0bba.json`, `qa/audit.json`, `qa/buoy.json`, `qa/audit.log`, `qa/native.log`, `native/verify_current.gd`, `qa/audit_geometry.py`, `qa/buoy.py`. The local binary mesh and collider arrays are retained for reproducing the intersection math.
