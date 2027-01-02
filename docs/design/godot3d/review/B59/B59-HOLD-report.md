# B59 Seashore Station — HOLD, source-preserving audit
Design #740: 93a794301511ca44cfb05b8c38ff406515c43f35 (released B59 9e6d0c32).
Runtime read #765: 0b8f103e800418d4fda44a13c3c9d3f67a607987; refreshed 5c88dc0318bca07d7f251a8e5ac41f22e8becab5 (B14).
Rail, station, coastline, global look and original atlas blobs remain unchanged at refresh. No installation, remote writes, PR edit, full scene render or personal computer.
No partial station package is staged. All findings require author/Clarify decisions before a candidate can be built.

## Source and scope
Source placement (6149.55,20.40,10849.54), yaw +6.92deg, scale 1. 210 exact Git blobs in Godot package,
199 sea files and 11 shared/look files. All 168 direct source scene references are present in this manifest.
Scene has 737 serialized nodes (root + author 736), 240 fixed and moving collision shape nodes,
2 lifts, 16 street-lamp collision nodes, cfg 11 clock faces, 60 ballast groups, 1132 tactile instances.
Source station, material, locked doors (M12, M13, M06, M14 and undelivered rooms), lifts and embedded furniture are not recreated.
Do not enable set_look or global lighting. Author requires real GPU before/after at platform, entry, lobby and
60 FPS after new look before enabling. The supplied standalone author walk evidence is not current game acceptance.

## HOLD 1 — Actual old and new railway
The author instructs fixed 19.30m track top, local Z -54.5..56, north end joins existing outside track.
Exact authored track_w5.res and track_w4.res (original source material dependency closure)
loaded off-tree by Godot4.8; original surface vertices/index loaded without a world or render.
60 horizontal actual authored steel top faces at local Y=-1.10; earliest steel vertex local Z=-67.099998,
not the documented -54.5, extending 12.60m toward the protected outside railway. Track_w5 AABB includes
non-top mesh parts as far as -67.225. This is not a speculative inferred seam.
Old rail source: exact five HTTP206 compressed page ranges (4,5,6,102,103) selected by original lines.json
at reviewed commit, decoded header lengths and original actual upper rail-strip vertex colors (185,188,192 sRGB).
All six head cross sections measured at the same local plane. Paired tracks:
- At actual authored steel north Z=-67.1000: existing top 19.6368 / 19.8068 / 19.6331; source 19.3000.
  Vertical discontinuities 0.3368 / 0.5068 / 0.3331 m; max local-x centre mismatch 0.1035m.
- Even at documented Z=-54.5: existing top 19.5508 / 19.6592 / 19.5786; source 19.3000.
  Vertical discontinuities 0.2508 / 0.3592 / 0.2786 m.
B59-actual-seams.json gives all 12 old/new exact world rail head centres, not the rail-bed height.
This cannot be repaired by grading terrain below the track; outside rail geometry is expressly protected.
Design owner must confirm true north endpoint and provide a compatible rail transition/profile or authorize precisely
bounded changes, including horizontal gauge alignment. Do not move station, change authored track or blend by guess.

## HOLD 2 — Author's two road height sources disagree
The five plaza exit centre points in 广场地面.json are all 12.00m. The specified 站前路 from 道路高度.json,
interpolated at nearest centreline positions, is 12.0000,11.9538,11.8146,11.5384,11.2024m.
At (6106.09,10910.62) the source heights differ 0.46155m, horizontal centreline distance 0.1983m.
At (6108.90,10917.94) the source heights differ 0.79757m and horizontal distance only 0.0199m.
The old actual raw Paving packet town/coast/streets00.bin offset5364931, indices1354,891,1096,999,899,
provides Y11.225584,11.107649,10.971760,10.901492,10.892545 at the five author points.
At last endpoint, current raw paving vs plaza differs 1.107455m; road profile vs current raw paving differs 0.309881m.
All eight exact nearby coastline street records were checked by projected triangle barycentric intersection;
only this Paving record supplies a surface at the five points. Do not label source profile as current game geometry.
Author authorizes grading to the coherent source, not choosing between contradictory model/road endpoints.
Request corrected unified profile, including exact model-to-public-road seam and the new connection to the old 10.8m.
Do not use old survey grade mask (coast k=2) blindly: it predates this B59 package and is only active with --station-survey.
No terrain changes are prepared.

## HOLD 3 — Shared station look changes other existing stations without set_look
Current station.gd differs only by added author set_look; lift.gd adds a single-sided car-door fallback.
Current coat.gdshader references house_11082/materials/anime_color.gdshaderinc;
new coat references res://look/anime_color.gdshaderinc, always replaces anime with anime_q,
and ALWAYS changes old night lamp coefficient vec3(1.02,.80,.53) to vec3(1.22,.78,.40).
Other q effects and shade tint are also introduced. This is not a byte-neutral default no-op.
The 3 new look files and rail_shadow.gdshader are missing in the current runtime; mirror.gdshader is exact match.
Existing Leaf/Oasis/B12 materials and lift paths must not be overwritten blindly, nor B20 material routing invalidated.
The original B59 .res files reference authored material .tres paths and the common shader paths.
Ask author/Clarify for a scoped sea-only material/resource route that preserves exact authored B59 behavior and old station
defaults; no global exposure or color change, no set_look until the required real GPU checks.

## Retirement boundary for eventual candidate
Normal world does not mount the old coast survey package unless --station-survey (mount main.gd branch).
Old coast 22 parts remain at terrain/stations/coast/*.bin; do not enable that whole flag or replace forest.
Existing trim.gd area/rails/grade/clear_old are coast survey-only; old shell/doors/room skip is likewise gated.
Exact old owner metadata for 16605: 9 original house records, cell3981109 exclusively, 3674 faces.
16607: 7 records, cell3981894 (46 records), 558 faces; retain the other39 records.
Source current town/coast/houses.json does not contain owners 55,56,57,16606; do not invent deletion offsets;
locate their actual silhouette, platforms, old station assets and collision in the loaded world first.
The old survey lamp filter lists coast platform IDs 12191..12198 plus 12315 and12316; current old rows remain present.
B59 author source supplies16 lights; do not add a second set or retire unrelated neighboring lamps or bus shelters.
Retain other buildings, bus stop, rail outside final authorized seam, source 8 trees only by confirmed coordinates, and
all unrelated shared grade/roads/materials. Preserve old files until an independently verified new scene can replace them.

## Reproducible evidence
audit-b59.py operates on the five exact compressed rail pages, extracted author mesh buffers from two original .res
files, eight original street packets, author road and plaza JSON. Run with Python + NumPy; prints all six rail heads
at each boundary and exact road contact results. B59-static-check.log and B59-actual-seams.json contain the results.
rail-static.log shows actual resource load and three mesh surfaces; original .res geometry is unchanged.
The provided manifest maps all 210 exact source blob IDs, with 11 shared path comparison and runtime blob provenance.
The author section 9 still requires full-world stock-look pictures, 12 player routes, 15 collision tests, two lifts,
roundabout driving, signs, 16 lamps, foliage, no terrain intrusion, no duplicate old mesh, and GPU FPS. No such acceptance claimed.
