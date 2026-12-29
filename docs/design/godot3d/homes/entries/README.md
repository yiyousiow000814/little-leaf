# World entrance overlay · #740

The 49 town streams keep the source exterior meshes and use the ground-floor plan anchors and local axes. Only the triangles in a gate opening become movable. Sliders, oversized leaves and near-side hinges use the same camera and streamed world space. Moving panels belong to `world_entry_leaf`. The location probe `can_pass` reports proximity to a mounted panel only. It does not certify a collision-free route.

The [ledger](../../../../../game/terrain/places/entries/ledger.json) lists district, surveyed openings, moving panels and bytes. A complete validation reads all 30,606 geometry replacements against the original house stream offsets, checking boundaries, cut spans, compression and material lengths. Of 17,842 surveyed openings, 14,491 contained panel geometry. The other 3,351 had no detected blocking panel, including open fronts and pre-cut entrances. Counts are for openings, not distinct buildings. These checks cannot establish pedestrian clearance for every approach.

White Crane tower 2416 had a legacy lower sash crossing the door. Its sash now stays beside the plan opening. Corner towers 209–212 use the outer square plinth for the exterior gate and leave the recessed circular floor in place. Shared barn 13732 uses cedar only. No roads, buildings or plan coordinates moved.

Run from the repository root with the map bundle, existing town and interior exports, and VS C++ tools. Re-bake after changes to source house geometry or interior anchors.

```bat
cl /nologo /std:c++17 /O2 /LD /EHsc tools\country\entry_clip.cpp /Fe:%TEMP%\entry_clip.dll /Fo:%TEMP%\entry_clip.obj
cl /nologo /std:c++17 /O2 /LD /EHsc tools\country\entry_probe.cpp /Fe:%TEMP%\entry_probe.dll /Fo:%TEMP%\entry_probe.obj
python tools\country\entry.py "%MAP740%" "%TEMP%\entry_clip.dll" "%TEMP%\entry_probe.dll"
python tools\country\entry.py --verify
godot --headless --path game --script res://terrain/places/check.gd
set CAFE_OUT=%TEMP%
godot --path game --resolution 1280x800 --script res://terrain/places/check_entries.gd
```

## Godot world views

Same entrance at 3.54 m, 2.25 m and 0.35 m from the threshold. The camera waits for the stream and advances the panel to its settled pose at each stop. These are inspection views, not a timed walking test.

| Entrance | Outside | Approaching | At the threshold |
|---|---|---|---|
| snow 8138 | ![snow 8138 · 0](snow81380.jpg) | ![snow 8138 · 1](snow81381.jpg) | ![snow 8138 · 2](snow81382.jpg) |
| leaf 2420 | ![leaf 2420 · 0](leaf24200.jpg) | ![leaf 2420 · 1](leaf24201.jpg) | ![leaf 2420 · 2](leaf24202.jpg) |
| crane 2416 | ![crane 2416 · 0](crane24160.jpg) | ![crane 2416 · 1](crane24161.jpg) | ![crane 2416 · 2](crane24162.jpg) |
| crane 209 | ![crane 209 · 0](crane2090.jpg) | ![crane 209 · 1](crane2091.jpg) | ![crane 209 · 2](crane2092.jpg) |
| star 10404 | ![star 10404 · 0](star104040.jpg) | ![star 10404 · 1](star104041.jpg) | ![star 10404 · 2](star104042.jpg) |

## Exterior clearance · 49 districts

[Door-by-door checks](clearance.csv) include the opening index, map position, design, measurements and intersecting mesh owners. A fresh bake reproduced all 49 district banks byte for byte. No town or road anchors moved.

At the surveyed threshold, the exterior body test uses the walking capsule's conservative bounding box. Its centre travels from 1.125 m outside to 0.760 m inside. Including the end caps gives the checked depth of −1.31 to +0.945 m at heights 0.331–1.601 m and width 0.37 m. Each check clips the actual exterior triangles to that interval, including adjacent ownership groups and fully open door meshes. This is a level threshold test. Ground elevation, ramps, rooms, objects, and intermediate swing poses require separate walking tests.

| Conflicts | Before | After |
|---|---:|---:|
| Static exterior |561|0|
| Open panel |781|0|
| Both |38|0|
| Unique openings |1,304|0|

Of 3,351 openings without a moving leaf, all had a recorded plan. The 112 obstructed approaches included 106 low cloth hems, three entrances in Antler, two in Viaduct, and one in Star. Two rear turf slopes at 10969 and 10972 were shortened clear of sheds 14970 and 14975. The other changes include lifting low trims, clearing adjoining components, adjusting swing pivots and rolling up wide doors where adjacent panels would cross.

| Design or geometry observation | Openings |
|---|---:|
| Star pocket door design, retracted |2,665|
| Daytime opening with night shutter |355|
| Framed clearance |138|
| Clear but no independent panel detected nearby |63|
| Open side tracks |52|
| Open passage |48|
| Fabric curtain |22|
| Open by day |8|

The 63 unresolved panel identities are marked individually. An unobstructed survey volume does not certify a complete door assembly. Buildings without a surveyed ground-floor opening are outside this opening count.

| Gate index | Outside | Approach | Threshold |
|---|---|---|---|
|antler 177|![antler 0](sweepantler0.jpg)|![antler 1](sweepantler1.jpg)|![antler 2](sweepantler2.jpg)|
|breeze 1|![breeze 0](sweepbreeze0.jpg)|![breeze 1](sweepbreeze1.jpg)|![breeze 2](sweepbreeze2.jpg)|
|onsen 0|![onsen 0](sweeponsen0.jpg)|![onsen 1](sweeponsen1.jpg)|![onsen 2](sweeponsen2.jpg)|
|star 0|![star 0](sweepstar0.jpg)|![star 1](sweepstar1.jpg)|![star 2](sweepstar2.jpg)|

## Tropical houses over the water

Sixteen homes had a side connection but less than a metre of apron at the front. A 1.6 m return now leads from each entrance around the existing deck to the side spur. The inner corners account for projecting rooms and porch vessels. No surveyed house, road or pier anchor moved.

The Godot walk probe went from 1.10 m outside the door into each home and back, with all sixteen passing. It does not walk the full boardwalk. The same scene geometry and static deck collision serve the game and the probe.

| House | Side wing | Water approach | Reversed frontage |
|---|---|---|---|
| Game capture | ![2053](pier2053.jpg) | ![2061](pier2061.jpg) | ![2066](pier2066.jpg) |
