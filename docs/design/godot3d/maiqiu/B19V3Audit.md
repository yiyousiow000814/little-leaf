# B19 v3 lamp integration — acceptance evidence

Design #740 149b8e3c (latest lamp assets unchanged through 3cf1196b). Runtime baseline c98d22acf, integrated atop B21 eaed8107. Code commit a8afe5cc6c8ff64aa5386d9bff5179ef61955479. Exact authored GLBs and scoped shader formulas; no global lighting/color adjustments.

| Check | Result |
|---|---|
| Source and version | 43 exact near/far GLB pairs: 16 v3 plus 27 unchanged v2, 39 in use, 4 unused. New glow2/light/sprout formulas scoped to intended lamps. Three bank builds byte-identical. |
| Count | 6,580 effective records; 5,833 changed (4,676 geometry+shader, 730 geometry-only, 427 shader-only); 747 unchanged, including 614 legacy outside scope, 122 B20 (71 accepted/51 held), 8 Maple walls, 3 held IDs. |
| Position, dimension and collision | 5,966 actual managed instances; transforms, light position, energy/range and all 1,481 native cell collision lists unchanged. Authored v3 envelope changes only, no rescaling. |
| Old geometry | 1,317 exact stock packet replays, 5,406 geometry-updated fixtures (2,950 original, 2,456 new); 631,613 old triangles removed by unchanged production removal path. Zero exact old-face survivor across 3,377,557 remaining triangles in scanned packets, excluding three held locations below; zero cut-count errors. |
| Material and light | Correct source vertex encoding restored by explicit white instance-color passthrough on 3,167 instances in 34 actual sprout/glow2 styles; not a color tweak. Existing B20 and held shader/geometry/light parameters identical. Overall game versus design color remains an A11 global decision. |
| Actual scene | Godot 4.8 Compatibility/llvmpipe at 760×506: 8 regions, 18 representative positions, 86 matched day/night/side/LOD/rain-parameter image pairs, eye-height street/DEM support. No complete exported-world walk or hardware FPS claim. |
| LOD, motion, surroundings | All 55 active native routes 29/26/24/26/28m far/far/near/near/far; 18/18 matched visual native LOD, 0 runtime/pipeline errors; all 6 B20 control images exact pixel parity. Doors/room layout not part of this task. |
| Weather and FPS | Two stock rain-parameter pairs only; full rain/snow calendar, native 1080p iGPU and full map FPS not verified. |

[Little Leaf](B19V3Leaf.jpg) · [Four regions](B19V3Regions.jpg) · [Villages and protected controls](B19V3Controls.jpg) · [LOD/rain parameters](B19V3Lod.jpg) · [Held source evidence](B19V3Held.jpg)

## Pending design decisions — exact original state retained

- #13180 Snowgate (6973.62988,30.20100,1248.43005), village high: old workshop #20058 in game/terrain/outland/shells.bin stream 25207364 has 21 pole + 96 globe triangles still present through actual localized native shell load; one managed replacement exists. No named cut. No shell, coordinates or material changed. Keep original bank and shader until the author specifies precise removal.
- #11135 Xingchuan (26126.83984,23.97230,11288.21973), White Crane low: old source cut in town/star/town_traffic00.bin offset 2199658; 72 matching pedestal triangles still present in town/crane/town_traffic00.bin offset 1871151.
- #11463 White Crane (26250.11914,21.97990,12447.54980), White Crane low: original cut in town/crane/town_traffic00.bin offset 2045802; 72 matching pedestal triangles still present in town/cedar/town_traffic00.bin offset 176640.
- All three preserve exact original geometry, material, instance color, world emitter, collision and LOD through narrow internal hold aliases. No source geometry or position changes. Held illustration is measured source evidence, not a gameplay capture.
- Existing designed placement differences: Little Leaf #834 and #10560 map low / runtime high, still unchanged. Sea-side #12315 game X/Z 6116.48,10886.07 vs current map 6118,10886.8, unchanged. Southern Lantern #2675 original wall mount (15943.71837,27.5277,12983.53695) appears near roof/eave; no confirmed physical collision, retain the authored placement pending design view. Existing 197 Round27 width adjustments and small coordinate precision differences preserved, not newly changed.
- B20 #12169 is deliberately unchanged: the earlier 51-site hold remains pending Claude, not a failure of B19. The entire B20 122-lamp selection stays untouched.
