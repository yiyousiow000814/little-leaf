# B50 — whole-map roof material inventory (read only)

Design PR #740: `0a472aee3`; current implementation PR #765: `2c60f1108a18d239377b88030be3d03a18e32fd5`. No production edits, new shader, geometry changes, rendering, or push.

## Material program key

- **Base**: `game/town/shell.gdshader`.
- **Panel**: `game/terrain/hand/snowgate.gdshader`.
- **Cedar**: `game/terrain/hand/cedar.gdshader`.
- **Hand**: `game/terrain/hand/lime.gdshader`.
- **Kit**: `game/town/homes/shaders/tiles.gdshader`.
- **Station**: `game/terrain/places/station_finish.gdshader`.
- **Glass (shared)**: `game/town/shell_paint.gd`.
- **Granary**: `game/terrain/places/nanmai_shop.gd`.
- **Mill**: `game/terrain/places/mill.gdshader`.
- **A07/A01**: `game/house_11082/materials/surface.gdshader`.
- **A15**: `game/maiqiu_houses/materials/surface.gdshader`.
- **Pearl**: `game/shell/nacre.gdshader`.
- **Pearl fallback**: `game/shell/paint.gdshader`.
- **Pearl shop**: `game/shell/shops.gdshader`.
- **Star wash**: `game/town/star_wash.gdshader`.
- **Star glass**: `game/town/star_glass.gdshader`.
- The Panel route is configured by `game/terrain/hand/snowgate.gd` (including `game/terrain/places/village_survey.gd`); some city roofs route through `game/terrain/hand/city_courses.gd`. The latter chooses by original color and normal, so eligible-owner counts are not shaded-triangle counts. The seven Little Leaf homes use `game/town/homes/homes.gd`; exact shop roof cuts use `game/terrain/places/bend_shop.gd`/ `east_slope.gd`.
- All ordinary atlas far silhouettes use `game/terrain/places/distant.gdshader`. Separate authored replacements have their own far meshes/materials. A shader can cover many surface types; an untagged roof is not a missing roof.

## All 57 registered atlas regions

| Area ID | Atlas building-owner registrations | Explicit old-bank Roofs/Thatch/LivingRoof (owners) | Known material program routes | Geometry bank under game/ |
|---|---:|---|---|---|
| antler | 255 | 64/0/186 | Base (general opaque shell) | `town/antler/houses00–01.bin` |
| aurora | 53 | 0/0/0 | Panel: 52; 1 unisolated | `town/aurora/houses00.bin` |
| bamboo | 64 | 0/0/0 | Panel: 61; Glass (shared): 1; 2 unisolated | `town/bamboo/houses00.bin` |
| barley | 64 | 0/0/0 | Panel: 60; 4 unisolated | `town/barley/houses00.bin` |
| breeze | 463 | 454/0/0 | Base (general opaque shell) | `town/breeze/houses00.bin` |
| brine | 69 | 0/0/0 | Base: 65; 4 unisolated | `town/brine/houses00.bin` |
| canopy | 860 | 855/0/0 | Cedar 638 eligible; Base fallback | `town/canopy/houses00.bin` |
| cedar | 67 | 0/0/0 | Panel: 65; 2 unisolated | `town/cedar/houses00.bin` |
| cherry | 1,079 | 807/0/0 | Base (general opaque shell) | `town/cherry/houses00.bin` |
| cloud | 616 | 616/0/0 | Base (general opaque shell) | `town/cloud/houses00.bin` |
| coast | 1,148 | 1142/0/0 | Panel 1,142 eligible; Base fallback | `town/coast/houses00.bin` |
| coconut | 64 | 0/0/0 | Panel: 61; 3 unisolated | `town/coconut/houses00.bin` |
| crane | 1,198 | 1173/0/0 | Base (general opaque shell) | `town/crane/houses00.bin` |
| dairy | 19 | 0/0/0 | Panel: 18; 1 unisolated | `town/dairy/houses00.bin` |
| dongcha | 110 | 0/0/0 | Panel: 107; Glass (shared): 2; 1 unisolated | `wheat/dongcha/homes.bin` |
| dukou | 66 | 2/0/0 | Panel: 62; Base: 2; 2 unisolated | `wheat/dukou/homes.bin` |
| fishnet | 91 | 0/0/0 | Panel: 89; 2 unisolated | `town/fishnet/houses00.bin` |
| fogport | 987 | 981/0/0 | Base; Kit 4 east-slope passes | `town/fogport/houses00.bin` |
| heron | 76 | 0/0/0 | Panel: 69; 7 unisolated | `town/heron/houses00.bin` |
| huwei | 53 | 0/0/0 | Panel: 30; 23 unisolated | `wheat/huwei/homes.bin` |
| indigo | 69 | 0/0/0 | Panel: 69 | `town/indigo/houses00.bin` |
| kasa | 75 | 0/75/0 | Base (general opaque shell) | `town/kasa/houses00.bin` |
| kiln | 103 | 90/0/0 | Base (general opaque shell) | `town/kiln/houses00.bin` |
| lantern | 70 | 2/0/0 | Panel: 62; Base: 2; 6 unisolated | `town/lantern/houses00.bin` |
| leaf | 2,190 | 2171/0/0 | Panel 2,122 eligible; Kit 7 homes + 6 shop roof passes; Station 12 indexed roofs; Base fallback | `town/leaf/houses00–01.bin` |
| luoyu | 101 | 2/0/0 | Hand: 8; Panel: 89; Base: 2; Glass (shared): 1; 1 unisolated | `wheat/luoyu/homes.bin` |
| maple | 3,189 | 3154/0/0 | Base (general opaque shell) | `town/maple/houses00–01.bin` |
| moss | 44 | 0/0/0 | Base: 43; 1 unisolated | `town/moss/houses00.bin` |
| nanmai | 73 | 0/0/0 | Panel: 52; Granary: 1; 20 unisolated | `wheat/nanmai/homes.bin` |
| nori | 69 | 0/0/0 | Panel: 68; 1 unisolated | `town/nori/houses00.bin` |
| oasis | 529 | 0/0/0 | Base (general opaque shell) | `town/oasis/houses00.bin` |
| oldcity | 1,664 | 1642/0/0 | Panel 1,642 eligible; Base fallback | `town/oldcity/houses00–01.bin` |
| olive | 86 | 7/0/0 | Panel: 75; Base: 7; 4 unisolated | `town/olive/houses00.bin` |
| onsen | 68 | 0/22/0 | Base (general opaque shell) | `town/onsen/houses00.bin` |
| oyster | 93 | 0/0/0 | Base: 88; 5 unisolated | `town/oyster/houses00.bin` |
| pans | 71 | 1/0/0 | Base: 71 | `town/pans/houses00.bin` |
| persimmon | 52 | 0/0/0 | Panel: 47; Glass (shared): 1; 4 unisolated | `town/persimmon/houses00.bin` |
| plum | 58 | 0/0/0 | Panel: 56; 2 unisolated | `town/plum/houses00.bin` |
| qiaotou | 81 | 1/0/0 | Hand: 10; Panel: 70; Base: 1 | `wheat/qiaotou/homes.bin` |
| resin | 30 | 0/0/0 | Panel: 30 | `town/resin/houses00.bin` |
| ridge | 114 | 1/0/0 | Panel: 113; Base: 1 | `town/ridge/houses00.bin` |
| sail | 62 | 0/0/0 | Base: 59; 3 unisolated | `town/sail/houses00.bin` |
| sandpost | 38 | 0/0/0 | Base: 37; 1 unisolated | `town/sandpost/houses00.bin` |
| seagate | 95 | 1/0/0 | Panel: 90; Base: 1; 4 unisolated | `town/seagate/houses00.bin` |
| sheaves | 153 | 1/153/0 | Base (general opaque shell) | `town/sheaves/houses00.bin` |
| shell | 75 | 0/0/0 | Pearl 75; frame/shop fallbacks | `shell/pearl.bin` |
| shingle | 19 | 0/0/0 | Panel: 19 | `town/shingle/houses00.bin` |
| snow | 196 | 194/0/0 | Base (general opaque shell) | `town/snow/houses00.bin` |
| snowgate | 38 | 0/0/0 | Panel: 37; Base: 1 | `town/snowgate/houses00.bin` |
| star | 2,044 | 406/0/0 | Base (roof/slab), Star wash/glass details | `town/star/houses00–03.bin` |
| strand | 57 | 0/0/0 | Panel: 54; 3 unisolated | `town/strand/houses00.bin` |
| sylvan | 30 | 0/0/0 | Base (general opaque shell) | `town/sylvan/houses00–01.bin` |
| tea | 53 | 0/0/0 | Panel: 52; 1 unisolated | `town/tea/houses00.bin` |
| viaduct | 290 | 260/0/0 | Base (general opaque shell) | `town/viaduct/houses00.bin` |
| westbay | 60 | 0/0/0 | Panel: 60 | `town/westbay/houses00.bin` |
| wheat | 109 | 23/0/0 | Panel (Mai variant) 59; Base 45; Mill 1; A07/A01 3; A15 1 | `wheat/homes.bin` |
| windgrass | 48 | 0/0/0 | Base: 42; 6 unisolated | `town/windgrass/houses00.bin` |
| **Total** | **19,598** | **14,050 / 250 / 186** | Counts are owner registrations, not distinct physical roofs. | `terrain/places/index.bin` |

## Independent connected-world structures outside the atlas

| Stream | Registration basis | Roof/exterior material programs | Geometry and count index |
|---|---:|---|---|
| Cape (south point) | 92 (71 home / 21 large) | Base (cape/main.gd slots; glass/light variants separate) | terrain/cape/index.json and terrain/cape/shells.bin |
| Outland | 537 (raw 546 minus 9 explicit retired/replaced entries) | Base; 14 owners also use terrain/outland/store.gdshader for cylindrical store subsets (not isolated roof counts) | terrain/outland/index.json and terrain/outland/shells.bin |
| Ancient tree above Sylvan | 176 unique house-entry records (17 plot records are a subset) | terrain/elder/bough.gdshader, mounted by terrain/elder/village.gd, spatial-paged paths/spans/hollows/free/rooms/supports; roof faces not owner-indexed | terrain/elder/entries.json, plots.json, paths/spans/hollows/free/rooms/supports.bin |

Special whole-station and depot assets also have separate mounting/replacement paths. They are not additional ordinary house-owner counts. The current tables do not infer a globally deduplicated physical building total or count every separately modelled canopy/equipment roof.

## Verification and exact limits

- `tools/country/places.py` defines 57 areas (49 town, 7 wheat villages, island). All 57 active atlas registration counts reconcile with the exact frozen source indexes after applying the compiler's explicit Crane 13732 shared-border skip. 19,598 is the area-qualified registration count, not globally unique house numbers. There are 19,389 different number strings, with 211 equal-ID pairs across areas; 201 pairs are within 20 m. These are review leads, not grounds to delete or deduct a building.
- The original archive has 14,050 owner records labelled Roofs, 250 Thatch, 186 LivingRoof, and 264 SnowDrift. Labels overlap and can include old geometry retired at runtime. Flat and mixed tops often share Walls, Timber, Stone, Joinery, or glass; explicit labels do not enumerate all roofs. E.g. Star: 2,044 owners; 406 explicit sloped Roofs; all have Walls; `star_homes.lid()` emits flat tops to base Walls. Oasis: 529, no separate Roofs group. Sylvan house mesh does not use the special elder canopy shader because `sylvan.index_for()` explicitly excludes houses.
- The 35 source-material villages have 2,222 authored house records versus 2,277 atlas registrations: 2,146 source owner IDs have every identifiable authored roof material slot matched in the actual owner bank; 409 share a non-Panel tag with other geometry, 1,717 owner IDs have a matched Panel route and 18 have a matched Hand route. 69 source records lack a roof material label; one source ID (Fishnet 1954, separate-author record) is not in the atlas. Six have a mismatch to the frozen owner bank: Dukou 17144, Nanmai 17205, Persimmon 17175, Seagate 17261, Strand 17268, Tea 17224. 56 extra registered owner IDs outside those author lists are preserved in the dataset; 114 area-qualified owners in those 35 villages have no isolated verified roof route after explicitly labelled fallback accounting. Do not invent material assignments or add new roofs for these.
- Wheat: the 109 indexed owner records are partitioned by visible roof routes: 59 active clay-panel records with Mai shader defines; 45 base fallback; 2076 mill shader; 11082/11084/11051 source surface; 11090 separate source surface. Old 86 clay Panel registrations include retired or unselected rows. Native 11082 far LOD update is included in baseline.
- Shell: old island house owners are not the current shell style authority. `shell/connected.gd` actually mounts `shell/pearl.bin` with 77 records, 75 positive-ID outer shells and 2 non-house records; every positive owner has an outer pass using `shell/nacre.gdshader`. Original atlas 75 registrations agree in count; old homes/shops groups cannot be added as new houses.
- Cape, Outland and Ancient Tree are independent streams connected by `terrain/world.gd::connect_places()`. Outland removes exactly 9 records: 13566, 13567, 13612, 13617, 9865, 5813, 1966, 1972, 1975. Three other equal-ID registrations remain within 20 m of district owners (13642 Nanmai 2.85 m, 13227 Pans 3.03 m, 9867 Breeze 1.45 m); inspect when appropriate, no deletion. Cape's three overlapping number strings are more than 4.3 km away. Ancient Tree's 176 entry numbers overlap only the Leaf number namespace 5.7–7.1 km away.
- These checks are static source and archive-manifest verification. No per-pixel or per-triangle rendering validation and no material replacement were performed. For city color/normal split paths, do not treat candidate counts as proof of shaded coverage.

## Reproducible files

The accompanying CSV provides exact index filename, per-area count and route qualifications; owner evidence JSON gives source IDs, slot keys, actual matched/missing keys and the alternative-path owner sets. The secondary JSON contains cross-region repeated IDs and distances. The two Python audits, compact source-derived roof labels, and frozen Git blob lock are bundled for reproduction on the same pinned checkout. Before replacing anything, use the new shared tile delivered by the design author, then verify one district at a time.

## Short receipt for PR 765 B50

Read-only roof inventory at `2c60f110`: 57 atlas areas / 19,598 area-qualified building-owner registrations, with Cape 92, active Outland 537, Ancient Tree 176 distinct house-entry records separately. Current shader/program path, geometry bank, count and exceptions listed by region. 35 author-material villages: 2,146/2,222 source records matched every identifiable roof slot; six exact mismatches, one separate source owner absent, 69 without roof labels; 114 regional owner routes unable to isolate. City palette coverage is owner eligibility only. No roof or material changes. Waiting for the authored shared roof-tile package.
