# B14 — static candidate and held items

Design #740 pinned `2c8c5f14650a4416f11efdbaa4dd2ed37f76fe47`; runtime #765 pinned `5ea9140a7d0979776121011e0c6ec89ea166af9b`. No production checkout, branch, PR or user computer modified. No image or full-game render. The only candidate is **Star 5431/5432/5433**, three tables as one group. Clarify retains sole integration, real-game validation and submission authority.

## 1. Ready for Clarify: three Star plaza tables

The latest design explicitly authorizes reuse of the current game's existing tableset: the same round timber table, two benches and two small cups. The source properties, original positions, angle and scale were used, without inventing chairs or changing furniture shape. An exact current geometry-template comparison of three old, already-placed Star tablesets (8428, 8436, 8435) found all 486/486 ordered triangles match after measured existing donor translations, maximum residual 1.954 mm from world-coordinate float rounding; all 378 fixed table/bench color triangles match. The final 36 triangles per donor are the existing randomly colored cups. New targets have no existing fixture footprint overlap at any sampled height, not duplicate tables.

| Original feature | X | Z | Y from actual underlying plaza | Yaw | Scale | Max deviation from original intended bench-foot embed |
|---:|---:|---:|---:|---:|---:|---:|
|5431|25536|10495|12.3449|1.571|1|0.0160 m|
|5432|25540.5|10495|12.3686|1.571|1|0.0112 m|
|5433|25545|10495|12.3776|1.571|1|0.0077 m|

37 center/bench-foot contacts per table were sampled from the actual current ground triangles, excluding the false raised crossing surfaces. The original generator embeds the center column 5.5 cm and the bench feet 2.7 cm; measured contact was within 2 cm of those source embed values. No terrain modification, no independent collision model and no color/material/lighting adjustment.

The sparse candidate removes precisely the old white bars and raised false-crossing floor triangles and adds the existing 162-triangle tableset per approved site. The three old Star raised-crossing surfaces overlap; the removal uses the union of the identified original triangle spans, not a broad rectangular cut.

| Normal runtime source packet | Before | Remove | Add | After |
|---|---:|---:|---:|---:|
|`town/star/streets00.bin@14095967` (Marking)|3,432|912 = 144 white + 768 old raised base|0|2,520|
|`town/star/fixtures00.bin@520553` (Props)|7,457|0|486 = 3×162|7,943|

The actual removed projected white area is 29.962818 m² (source rectangle sum 29.952000), base 142.944824 m² (source rectangle sum 142.944480). No other packet is changed. All surviving position/normal/color arrays retain their original bytes. New props are in existing normal streamed fixture cell 671 and fit its existing AABB; the existing Props material is unchanged. Player collision is the original `game/terrain/footpath.gd::_nearby` mesh-trimesh mechanism for normal active world cells, not artificial boxes.

The candidate contains exactly two intended game paths:
- new `game/terrain/places/b14_star_tables.bin`, SHA256 **81b6c1dd223fe629677601354ab0afefc9d144bbee1fd80fd48e94422eec03e0**
- two additive lines to `game/terrain/places/main.gd` via `main.gd.patch`. Uses the existing parameterized B21 sparse-bank loader after the existing B21 crossing and grate logic. No B21 file changed.

Neither target packet appears in the actual current base grade/tram/trim banks, B21 crossing/grate banks, cars-fix records, district lamp cuts, door-clearance or shelter-grade offsets, or the existing yard/beacon/library/tramhall/station-detail banks. The source identity check prevents silently applying to altered packet geometry. Candidate bank regenerates to the same SHA-256.

Verified detached Godot 4.8 array-only test using the exact existing sparse overlay loader:

```
B14_PACKET town/star/streets00.bin/14095967 3432 -> 2520 tri; exact array parity [v/n/c], collision faces=2520
B14_PACKET town/star/fixtures00.bin/520553 7457 -> 7943 tri; exact array parity [v/n/c], collision faces=7943
B14_DATA_QA errors=0 (headless arrays & shape creation only, not world traversal)
```

## 2. Held plaza locations (8 + 3)

The other eight eligible sites require author-ground decisions; no changes were made. Negative gap means the bench/table foot extends into the surface; positive means floating. Values are from exact current normal-region ground packets, not the raised crossing itself. Do not fill, cut, tilt, or move these tables to invent a solution.

| Region / ID | Static result |
|---|---|
|Cloud 1322|Foot gap -0.7830 to +0.8066 m; 3 foot probes no reliable existing ground.|
|Cloud 1325|Foot gap -0.4714 to +0.3888 m.|
|Cloud 1328|No reliable existing floor at center under old raised surface; old marking height spans 505.8232–512.5806 m.|
|Old Town 5479|Foot gap -0.5733 to +0.5886 m.|
|Old Town 5483|Foot gap -0.3957 to +0.4153 m.|
|Old Town 5485|Foot gap -0.1987 to +0.0993 m.|
|Old Town 5490|Foot gap -0.4744 to +0.5600 m.|
|Old Town 5494|No floating; foot embed 0.0197–0.0840 m, spread > 6 cm, unusually buried beyond the 2 cm tolerance. Author to confirm natural embed or ground rule.|
|Leaf 5421 / 5425 / 5430|**Superseded by B52 specifically**: the new, user-approved clocktower brief explicitly forbids dining tables at these exact three positions (9046.0,7138.9), (9063.8,7144.6), (9064.0,7115.2). The new square paving must wait for Station Front Street's authored ground. Do not add tables or remove old floor independently. Leave these three to B52.|

All 11 eligible old raised crossing sites were independently located in current archives; each had 48 white triangles. Cloud 3 sites total 997 unique old faces, Old Town 5 sites total 1,591, Star 3 sites total 912 after de-duplication. Only Star is removed in the candidate; all other old faces remain untouched.

## 3. Seven roadside shared lines: HOLD all seven linked groups

All seven newly authored centers, line directions and extensions (14 directly named bays) are locked to the latest CSV and map; longitudinal extension discrepancies are below 0.007 m, consistent with source coordinate rounding. Yet repairing only their central line leaves the existing 6.8 m overlapping bay outlines and outdated parked-car positions. The complete affected connected footprint is 22 bays. Within those same groups, the author also marks the following eight pairs as sharing a single line, but supplies no exact line endpoints for them. Their respective source rectangle edge endpoints differ:

| Region | Adjacent shared pair | Endpoint differences (m) |
|---|---|---|
|Coast|5120/5121|0.3200 / 0.3755|
|Coast|5141/5143|0.2973 / 0.3331|
|Coast|5146/5147|0.1569 / 0.2826|
|Cloud|1981/1982|0.2610 / 0.2876|
|Leaf|13592/13594|0.0449 / 0.0449|
|Old Town|8392/8393|0.0173 / 0.0173|
|Old Town|8394/8396|0.2230 / 0.2660|
|Snow|1156/1157|0.1494 / 0.1494|

Only Old Town 8392/8393 is almost coincident, but that group still contains 8394/8396. Moving angle/endpoints on the other linked bays or leaving duplicate old paint would violate the 2 cm source rule. Ask the author to define those shared edges (or explicitly approve a curved/staggered edge reconciliation rule). Do not assume a midpoint rule for those unspecified links.

Snow 1154/1156/1157 lie on the named snow alley's special paving in both the old and new map. Current `reg_roads._snow_bays` intentionally omits curb paint on that material; the actual runtime has zero matching old bay lines on all 12 edges. Ask whether the author intends this snow exception to be overridden locally; never change global snow marking rules.

11 parked vehicles in the 22 linked bays are specified by the source. For ten, the actual legacy wheel-center pattern in exact production files matches the old source coordinate within 0.0003 m and is 0.1432–0.2433 m from the new source point. Leaf 13593 is unresolved (nearest valid wheel-center pattern 1.1968 m away), and 13595 changes the original source kind from car_r to car_v, whereas the existing fleet extracts the regional car_dou. Snow 1155/1158 match old positions but fail the existing regional fleet extraction criterion and remain their legacy carriers. Preserve current geometry; do not adjust the shared fleet algorithm, fabricate an alternative small-car model or alter the unrelated parked road network. The source includes exact new vehicle coordinates; the evidence records IDs, wheel centers, archive offsets and extraction condition separately. Author/Clarify must resolve bay-line geometry, exact vehicle pose/model and local snow expectations before a complete group candidate.

## 4. Clarify handoff

1. Fetch latest #765 and confirm both target packet hashes and counts still match the receipt before applying either half of the Star candidate. Refresh the author B14/B52 design status. Do not overwrite changed concurrent files.
2. Apply the two-line additive patch to the normal runtime and install the single new bank file. It is one atomic three-table candidate; if either packet or unrelated overlay changed, rebuild/check before use. No push by Moon.
3. Use the actual full game and author-approved QA: walk to each of the three exact Star points, ensure original white bars and raised false crossing are fully absent, new table/benches/cups are correctly lit/grounded, neighboring paths/fixtures unchanged, all relevant sides collide as existing game props, walk around and through the accessible space without obstruction. Check day/night and appropriate quality; take matched 1.7 m views and record hardware/frame impact where required. Do not change color or lighting to compensate.
4. Keep the eight failed-static-contact sites and the three B52 locations held. Keep the 22 bays, including seven source shared lines, held until source rules are explicit. No independent paint-only or car-only push.

The companion evidence contains numeric audits with source pins, the candidate bank/patch/receipt, reproducible audit scripts, and actual Godot array/shape outputs. Assertion gates fail rather than guess. Full-game movement, actual loaded-world visual quality, player collision traversal, weather, and device FPS have not been evaluated here.
