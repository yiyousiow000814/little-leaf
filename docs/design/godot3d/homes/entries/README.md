# World entrance overlay · #740

The 49 town streams keep the source exterior meshes and use the ground-floor plan anchors and local axes. Only the triangles in a gate opening become movable. Sliders, oversized leaves and near-side hinges use the same camera and streamed world space. Moving panels belong to `world_entry_leaf`. The location probe `can_pass` reports proximity to a mounted panel only. It does not certify a collision-free route.

The [ledger](../../../../../game/terrain/places/entries/ledger.json) lists district, surveyed openings, moving panels and bytes. A complete validation reads all 30,265 geometry replacements against the original house stream offsets, checking boundaries, cut spans, compression and material lengths. Of 17,842 surveyed openings, 14,491 contained panel geometry. The other 3,351 had no detected blocking panel, including open fronts and pre-cut entrances. Counts are for openings, not distinct buildings. These checks cannot establish pedestrian clearance for every approach.

White Crane tower 2416 had a legacy lower sash crossing the door. Its sash now stays beside the plan opening. Corner towers 209–212 use the outer square plinth for the exterior gate and leave the recessed circular floor in place. Shared barn 13732 uses cedar only. No roads, buildings or plan coordinates moved.

Run from the repository root with the map bundle, existing town and interior exports, and VS C++ tools. Re-bake after changes to source house geometry or interior anchors.

```bat
cl /nologo /std:c++17 /O2 /LD /EHsc tools\country\entry_clip.cpp /Fe:%TEMP%\entry_clip.dll /Fo:%TEMP%\entry_clip.obj
python tools\country\entry.py "%MAP740%" "%TEMP%\entry_clip.dll"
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
