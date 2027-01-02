# B65 wall and floor lamps — precise owner and textured-emission proof

**Status: independent isolated proof, not production, full-game visual or physical-light acceptance.** Author #740 cd550a02e1cb21732cafb89e80c88a70af2dde3a, B65 v2 release baf19f6c. Source 共用/家具/现代小灯说明.md Git 928badb0b4386631a6e4732de84825fa9f6581de, positional manifest 现代小灯.json Git b78733cdb733328c789df7b05a4b221cecc9ef0b; map answer L935–946 and progress checklist L58. Same model keys, replace old oil lamps; use exact new furniture/decor and Snow/Kasa room source. This audit covers the four named wall/floor lamp families, not the entire 370 embedded-furniture families.

## 1. Original source and exact replacement owners

Baseline #765 865de35a8f5ba3dda9bd3f4f6ce9cd7f62e74c38. Current game catalog bf1abddd5d6f2fee1031d3087a0146e141b558d7, palette44a727af1344ce63d42651c7ceb188490120b325, bank32b129fe3babb776066a76ab1bb2e2d6a87869f7. All 7 small runtime catalog and three region index/bank files independently match current Git; parent independently locks complete furnish subtree. Current packed geometry (position, normal, UV, triangle index) array-equal to newly packed copy of old source for all four. Four old source SHA256 match current catalog exactly. Source original GLBs below in docs/design/world/codex/共用/家具/; far suffix _远. All12 old/new actual Git blobs verified.

| Existing key | Old / new near / new far triangles | Author/stock rows | New near Git / far Git |
|---|---:|---:|---|
| 墙·铁壁灯@雪 |988 /3180 /420|1429 (description1430, actual nine source files1429)|7b897d0524f36d57380f1abed79d1816138be8c9 / bc8c0af27cc915df51929f8e8fcfa526a95a04dd|
| 墙·铁皮油灯@笠 |176 /3870 /516|585|1a8cb87e8c60a536d41499fb878e7627b63f99c5 / bf67e489ca3f67bec4f799c3064266b9a40b9178|
| 墙·纸罩壁灯@雾 |72 /2640 /436|1190|3c06e62bbfed90f114ebe38c58127c59f05c3125 / f4e3ed8c134c633e1741fd62fd5e8724e1767c75|
| 灯台@雪 |1136 /3860 /484|361|5ecb4344b24240a218d7eac6ece1f07fd6715b94 / 3795ec5743415c692785af766e2cb0e72bb4027f|

Independent source audit of all189 Snow household IDs matches all189 old bank IDs and per-owner counts. Nine streets 43+260+557+165+23+98+55+26+202=1429. Description count stale, not missing owner. **186 of189 Snow owner records contain one of these B65 keys** (1790 rows =1429 wall +361 floor); Kasa48 of86 owners/585 rows; Onsen56 of67/1190 rows. These are payload owner records, not simultaneous onscreen rooms or full-world walk. Total3565. Existing furnish.gd L367–412 creates one MeshInstance per row using catalog key; same-key replacement makes old mesh unreachable at those actual owners. Do not append new placement rows or a second model. Old compressed spans may remain physically in a staged append-only bank but only the new key span must be reachable. Full-game root counts remain acceptance.

Current answers22 Snow4644 and Onsen16681 retain same fixture count, with existing runtime moves of one floor and wall lamp respectively. Current indoor_fit.json e94373c5cd4fc17bfa5dd05c2b919b2b0f08b08f has one affected correction: snow2527 row5 wall fixture +.038m X. Retain unless exact author supersedes. Five authored shifts separate: snow8141 row47 X−.02, snow2593 row19 X+.02, snow2610 row40 X−.02, snow8128 row42 X−.02, kasa321 row12 Y+.04; yaw unchanged. See owners_light_result.json. No identical placement rows or pairs of resulting B65 bulb points under .05m.

## 2. Source pivot, exact materials and textures

tools/town/furnish_glb.py Git9533fdba0ac4a26ea0e94671dc3addd767126b25. Floor sole normalization would lower new Snow wall near .03943956m (far .038m) and Mist wall .014m, violating source local bulb origin and authored placement. Preserve authored source pivot for three named **new** wall keys only (near/far), do not retain extrapolated old normalization. Old model drops Snow0, Kasa.04, Onsen.045, floor0. New near bounds: Snow wall X±.0863 vs old±.065; Mist Y.014..386 vs old.045..35; floor X negative−.1673 vs old−.12. Exact mesh AABBs, not proof of collision; author says design envelope remains, verify actual window clearance and five shifts, don't resize. All8 new pack-test positions and UVs exactly match author, no origin drop. Old four geometry unchanged.

Each of eight original GLBs: two materials, 灯罩_发光 shade and 漆 paint. Shade baseColorFactor(.45,.45,.45,1); same baseColorTexture and emissiveTexture slot0, emissiveFactor(.8,.8,.8), opaque pixels. Source shade textures byte-identical across near/far; paint atlases may differ. Exact image metadata in source_materials.json:

| Family | Shade dimensions | Source RGB median | Emission median Forward+ | Emission median Compatibility |
|---|---|---|---|---|
| Snow wall/floor |32×96|230,207,166|.6330,.4992,.3051|.8175,.7357,.5900|
| Kasa |4×96|247.5,227,190.5|.7475,.6145,.4144|.8797,.8068,.6771|
| Mist |4×96|230.5,223.5,206.5|.6362,.5933,.4965|.8193,.7944,.7340|

Current stock packer asserts embedded dimension128×128: all8 new source GLBs rejected. Isolated proof permits original dimensions without resampling; fourth-batch grouping worker must provide separate arrays for original resolution and relevant sampler/render classes. Do not resize images or add all dimensions to old single Texture2DArray. New wall/floor inputs no explicit sampler; exact native default filter3 (linear+mipmap), repeat true. Other supplied assets use explicit differing sampler; retain source values in corresponding groups. Existing palette9682 rows,3534 texture entries, every reserved kind.w zero.

## 3. White-emission issue and narrowly tested formula

Current packer ignores emissiveTexture; game/town/furnish.gdshader Git597fc13e7868f231bfe2a079dd6f75d8284b3b38 uses glow.rgb*glow.a independently of texture. For source shades this would lose warm hue/gradient, emitting uniform (.8,.8,.8). Shade should not use diffuse base factor .45.

Isolated proof retains 12-float palette layout, kind.w=1 only for exact named B65 shade with matching base/emissive texture-info index/transform and expected factor; old and paint rows0. Shared source shades deduplicate exactly3 flagged rows (8 references); 11 texture entries and11 materials before per-dimension grouping. For 370 embedded furniture models, repeat exact source material test; don't infer other rows. Separate emission textures need a distinct correct route.

Capture source texture RGB before old Compatibility gamma conversion; engine-equivalent factor×source_color sample (linear factor in Forward+, exact IEC linear-to-sRGB factor in Compatibility), then source strength. Only kind.w==1.0 reaches new expression. Retain old metallic reflection and every flag0 path; bypass old procedural stove panel only on explicitly flagged source emission. No exposure or global recolor. Primary exact Godot4.6.3 sources: [glTF material import](https://github.com/godotengine/godot/blob/4.6.3-stable/modules/gltf/gltf_document.cpp#L2918-L2936) and [StandardMaterial emission](https://github.com/godotengine/godot/blob/4.6.3-stable/scene/resources/material.cpp#L1661-L1686). Source-color uniform/sampler declared material.cpp L993–997.

Native Godot4.6.3 GLTFDocument actual import and generated mesh checks **97/97, zero errors**. All8 exact triangles; shade emission-enabled, multiply operator1, actual Color(.9063,.9063,.9063) from linear .8, energy multiplier1, base/emission decoded image bytes identical, source dimensions. Shader uniform interface6 unchanged. This is headless native load/material-data and expression proof, **not GPU fragment execution**, native scene, actual light render, FPS or full packed runtime. Prototype is proof-only; production writer must separately preserve exact per-dimension and sampler groups and all old unrelated materials.

## 4. Physical light and old visible fixture

Author gives370 furniture keys/371 bulb offsets plus4 wall/floor local bulb definitions (375 model-local definitions, not count of placed lamps), color #ffdfae, soft. Wall/floor offsets (0,.2,.112), (0,.2,.108), (0,.2,.072), (0,1.3,0). Daylight shade emission may be off, no mandated schedule. No lamp range, energy, attenuation, schedule or nearest-pool priority defined. Common decoration catalogue 共用/装修/东西/清单.json ddbcecdf3ec0f3b177db9391c869fcffd85fb7f2 has13 ceiling lamp offsets, likewise no photometry; common decor rule L26 says named 灯_ item replaces old room lamp (different ceiling scope, not B65 wall/floor model).

Current town/interiors.gd 9f8f48e74991e8bb932904e637bb7d5980d222cd uses four pooled OmniLights per district, default #ffe2b4, range4.75m, rooms/main energy .94 and quality/shadows. Chooses nearest existing config[2] light points L604–670, not B65 furniture-local offsets. town/furnish.gd creates physical light only for specific workshop oven, not these wall/floor keys. tools/town/interior_bake.py bc81bfd29cb719be22e7381b3f9dff242dad9c23 L127–151 generates standard pendant and independent room anchor; generic baked hanging wall primitive path only cloud.

Exact three regional payload banks plus entry/stair/answers overlays decoded. 186+48+56 current actual payload owner records with B65 keys,3565 rows. Applied five source shifts and retained2527 owner adjustment only in diagnostic coordinates. Current room payloads have2330 physical pool anchor positions and2330 baked glowing primitive centers in these owners. Zero B65 target bulbs within .10m of any pool or glow center; nearest pool Snow.583236m,Kasa.707150m,Onsen.432371m; nearest baked glow centroid .650407m/.747838m/.516754m. Zero target-target bulbs within .05m. This plus source and current owner path prove B65 local light is not an existing coincident pooled room light. Same-key geometry replacement removes old visible model without deleting unrelated ceiling fixtures. Tests are exact local positions and baked primitive centers, not rendered intersections or complete collision checks.

Do not add thousands of OmniLights or invent range/energy. Obtain author/manager agreement on source bulb mapping into bounded pool, exact photometry, ceiling/local priority and day/night. No old physical anchor deletion solely due B65 model replacement; common decor ceiling replacement is separate scope.

## 5. Remaining acceptance and dependencies

Author B57/B64 explicitly have no far-switch distance; B65 follows same mechanism. Current furnish.model(row[0]) never selects _远 automatically. Packing both exact variants does not prove runtime LOD. Obtain authorized distance or evaluation policy; do not use car40m. Full combined fourth-batch after earlier batches accepted, exact source after authorized texture sharing and original dimensions. Native resident, hotel and hospital day/night/full rooms, five specific shifts and legacy2527 correction, near/far/collision and no old duplicates; forest bright jars, merchandise/workshop lanterns, signals unchanged. Source requires frame evaluation and report if >1% slow frames. No GPU or personal computer use. 

Evidence: source_materials.json, pack_result.json and pack_check.log, native_check.log, owners_light_result.json/owners_check.log, proof-only scripts and shader. This scoped static/native headless evidence is not a runtime branch or PR change.
