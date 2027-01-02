# Independent A11/B12/B50 V3 asset-source QA

Author: PR 740 cd550a02e1cb21732cafb89e80c88a70af2dde3a. Game: PR 765 865de35a8f5ba3dda9bd3f4f6ce9cd7f62e74c38. Source-only/cloud headless; no game branch edits, rendered acceptance, FPS acceptance or merge.

- Full author patch c064fe3c6b3405f0a1ec80b3dde65eb2bddec2c9; incremental author patch 26c6b47e7ccfea98697e6d6fff4137a735583c3f is **not** the applicable path: current game lacks A11 day include and matches all 25 old preimages. Four new paths absent. Isolated full git apply --check/apply passed.
- Note: the manually updated V3 land patch index says 3bdc8ab, but exact applied result is b23700b0dee39a38bb4e0ef5e093dc0b1a50035d, SHA-256 4a8b3da96e743ac0412e8026ea0437885cf25fde64d226a00f0c3264b2309f27. It contains the author V3 shadow condition (layer==0 || layer==4). All other 28 output index prefixes match. Use actual bytes for B20 variant guard; no guard bypass.
- Latest author measurement guide blob 4828d18d79c7b84411ba7940917c32684aa91f9a. Author camera (21399.5,48.13,13110.6) target (21446,47.3,13108.6), vfov49.4°, 1600x900, 15:00 clear, sun az205°/elevation36°, wait40 frames. Top plate <=25, other nine <=20. Native visual/performance/rain/snow/Forward+ verification is separate.

## Patch exact file locks

|Runtime path|Current 765 Git|Applied V3 Git|
|---|---|---|
|game/look/grove.gd|5293cde7809ce0b18987d41289dcb47815c01499|21fe9f139a21b385d1961715226ae07ed5a706c7|
|game/project.godot|6582d4baf1b2ad280dd00e7b14f75ddcd440dc1b|b753b2b2f8fdc53e4e8e7954513e7503dfe7c236|
|game/terrain/cover/tuft.gdshader|30dc40b544b5f80021addc71efd420edcfb6daab|0f160d158fd3b6c4c5490bb814e580cb0db2b414|
|game/terrain/forest97/main.gd|783570297ad028b278f8262356560b213fb898d3|f874ec230870448d72185df3afefdc1fb340406f|
|game/terrain/forest97/sprigs.gdshader|fb0743c2a8303907ca4de3e89689fd8e254c3fad|ef0cbb0beb95d009c785dd41dd4086c86bb6d02a|
|game/terrain/hand/city_courses.gd|6ab9ad067239724229b62a5591f4421c7b28ce33|3d93adefd9cf123f24e4fbe0c12ab5466278846b|
|game/terrain/hand/lime.gdshader|367ffc48f5c152ccf548400b8210006c24ecfc3f|2ae462de9622f294206ff6aca0dae87f6f2f4af5|
|game/terrain/hand/snowgate.gdshader|e3afd672d6377cc1abfaf3e867aac0ce04345ae5|380c04d764194915755783a89c814fbd155d511e|
|game/terrain/land.gdshader|bf7dd8c428cd1d4d6f8d6c61021e69ef1a340cbd|b23700b0dee39a38bb4e0ef5e093dc0b1a50035d|
|game/terrain/places/bridge_tea.gdshader|d4b5b00d1a4721dd5378ec8f2a64a6abcd96ff6c|4e06e58dae928a9c1a416535f1fba575e9b81dfa|
|game/terrain/places/day.gdshaderinc|new|98b84bf257507dbbde241ac55d95aa96ca1570e3|
|game/terrain/places/distant.gdshader|462b0703113338b2e86c45ddd869649cee70c83e|cdca9efadecaf42f0d7f4d15eaf761451611e524|
|game/terrain/places/ferry_finish.gdshader|e76252dcfcbaa58cd8b72cea9969a2946293e888|287e4c4f6bc995c432b76f32de05940a7ab3e5b8|
|game/terrain/places/lake_board.gdshader|1e60bec1ce8b328838855c3a392943cc6a3a60a1|88c4ffc638821d6b1fc4c0d733128d73744c25fa|
|game/terrain/places/main.gd|9b1ec017d855f1dcf3a30f72d0331ea6bc95fef4|6dda4e23569028f3b01b34cbd3edffcaca00460a|
|game/terrain/places/roof_age.gdshaderinc|new|9b401272f135b17894c669762c4a5f6c6ea8a9af|
|game/terrain/places/street_stone.gdshader|08505e3ffd4b2dce01999967d0ed6299f6fa9bbf|19f4fa62c6591160b5c317e12dc8eeb18fe3dbb2|
|game/terrain/sakura_stop/main.gd|ed8d5cce1b9ec8ad48060143530fe26a817f919c|fd25f9ab00bfa5d55a95c2b552cee8354bb1bcf2|
|game/terrain/sakura_stop/petals.gd|new|c0daea03f4abea2d3818bc06edde73744ecf3595|
|game/terrain/sakura_stop/petals.gdshader|new|3bad02dcc6fceef1552cbd7a96c84bfe15fd3987|
|game/terrain/sakura_stop/station_material.gdshader|746cfc3bd5ceafa2b54dcf468b78467190037e46|32a79e70c82fc538e35cf9ace35c25cc7bfb4885|
|game/terrain/worldlight.gd|e82ca66de258b952c4aa58774b28489193d46beb|97d0b0eb200a9ca37d91fc5316cc281a8b08a4c4|
|game/town/coast_grove.gd|456388abde20aaad8ba9eafd60f18a2c1350bb4f|114f44cc13e81cd903117eb3dfe2d506df57079a|
|game/town/homes/shaders/tiles.gdshader|9a5d247d36cef8d8a97ecee1150707784da9d494|cfa5407531d3a1d6073ab2e0d56343033cb2af26|
|game/town/homes/shaders/wall.gdshader|31379ed4f29dd3d89be4c80c7b9b1b5a2b4f22f2|ca2266de5c10ed2192fc77d878cfbad13bcea7b7|
|game/town/shell.gdshader|39055206a1e50a44729ec57449b275de707c0f3c|72c56c3d8eab4ed3ac9a36ab471bcbf7d9a490b1|
|game/town/spring_grove.gd|11544519ed92bd9a963140e1c480e4784e7fb452|7459d66ddf04b5a399583917a79aace9fb5431eb|
|game/town/station/shaders/light.gdshaderinc|8e7439e0e3186b53906ed03e074811e8d222864c|877af4d0421093c41637c9cb7ddeec591befa621|
|game/town/station/shaders/stone.gdshader|cdc5c2b861707ec95344aeaff222df3281d4157b|ef597745d274262632ea2010ff4868d02fa6c6a2|

## B12 existing material and geometry provenance

All 25 binary inputs matched the cached bytes against the exact pinned Git tree: 23 GLBs plus formation/approaches (custom packets), 55,513,046 bytes. Raw GLBs have 68 surfaces / 1,120,617 vertices / 55,057,732 bytes. Counts exclude in-game repeated lamp/tactile instances. No model binaries, route/collision assets, or station font change in V3. Original approved B12 material/control binding kept: 17 textured, 5 paper, 38 untextured, 1 glass, 7 lamp.
Prior station material 746cfc3bd5ceafa2b54dcf468b78467190037e46 is the exact V3 preimage. V3 text adds the lateral deck wall shade only below ORIGIN.y+0.60=46.30m, abs(world normal.y)<0.5 and abs(world z−13106)<2.6m. tex_on branch and sRGB conversion remain intact; 17 textured surfaces, 38 untextured, 5 paper, 1 glass, 7 dedicated lamp surfaces. Paper, glass, bulbs, all geometry/UV/normal arrays and prior collision/solids method stay untouched. Main V3 changes only author scatter, gravel marking, and deck-wall uniform.

|Existing station binary|Git|Bytes|
|---|---|---:|
|approaches.bin|773fc48a8e27628be60d0921a5e7cc9f8fe000a9|245434|
|bridge.bin|3d05e286e13d7312d3a616c48659d4facc41e379|1908340|
|canopy_n.bin|f1b6d31dea274bd4682e8e0693bf3f8759c1af81|2260620|
|canopy_s.bin|13dd6c10f2b240ca2a49c9e1bd125262143eb44e|2260612|
|deck_n.bin|0e1e25f92bba95ac01dcfa927b18c8ad199d9b8e|3094972|
|deck_s.bin|24630cce59837efa691c6d702882f3ce1836ebca|3079412|
|fence_n.bin|72a9ed3837d4eef5cbdfc08ba191db3d1dae609a|2440564|
|fence_s.bin|fe2eb4bb7e50f28131aa86ba57c059ed55344185|2912020|
|formation.bin|1c7b03ac3291bd7995a8300e655c11b3e2e94e35|209880|
|gravel1.bin|302c4c21f8e8ed0adfaab24a05f410e829d53a3f|2724188|
|gravel2.bin|06dbb6e53ea635c6d8685061f6a54f5848431166|2650276|
|gravel3.bin|14ef7eb73895684bc73ba7c5050f2bde02c92002|2670340|
|gravel4.bin|a09d9e1da5e84ec45fdc3251e039e1dead6cd0e4|2656608|
|gravel5.bin|e203dc4aeabacf51ebcd954f1e9052012c288a98|2677200|
|gravel6.bin|64c0ac47f41f97bd5708078d5d9220f9cf23b3a5|2705184|
|gravel7.bin|ef5f13f6167badb54a3706ad2f99b597adc06ff4|2751644|
|gravel8.bin|a7e5c20fcb627d63995b9f72e3f35bce25694bce|2577408|
|hall.bin|0e7ae8cc98701d4c35c96d6b2f077106c60d1b5b|1580764|
|lamp.bin|044a8af296f8eca878946e380a161800a5bc4829|200184|
|props_n.bin|e84b574c65a6eab9550e6545e4e2b74517812ba4|2930164|
|props_s.bin|6f90b4a3fa897b9e7a5cf07532ee726f60dec64c|2736476|
|steps_n.bin|756f7273ecff4595a957ddc9bc1f1e0a90662eff|1154952|
|steps_s.bin|9af0d2121fd7b83c50d5ce6e09b2b3e0987f99d7|1154944|
|tactile.bin|66efac6e4fa3f53edf624dc0a2eddbe9c2f69d99|27364|
|track.bin|d173b9de74e6b6079ebed79d197cd0c79e01a103|5903496|

Unchanged required runtime dependencies (all exact current Git, including previous approved paper, replace and style):

|Path|Git|
|---|---|
|game/quality/quality.gd|f5b9f1ba1385afcce1316e4b0eaf7ed0a86403bb|
|game/quality/levels.json|da9bd38307fbcd229cc75fe7d6a954af7a91e0d4|
|game/terrain/stream_quality.gd|99b38697cfc10d6bbbda654e5ae5df89ad5df521|
|game/house_11082/materials/anime_color.gdshaderinc|8064dbb4a9bf412d3e87fb5b8740455502b92bc8|
|game/house_11082/materials/颜色.gdshaderinc|baa99aa56cdfdc5abed4ab1259e5180deaa48091|
|game/terrain/sakura_stop/paper.gdshader|4d8d2d772dd018e9128744dbba721cac353286f1|
|game/terrain/sakura_stop/replace.gd|41a21fe9b2daab7a288eef96a61fcdc9d92f34c3|
|game/terrain/sakura_stop/glow2.gdshader|099229c97a82ec8148b8ac1205d24093388f7558|
|game/terrain/sakura_stop/light.gdshader|4b19a70cecf15fc6d847f13a43d626b5db707c73|
|game/terrain/sakura_stop/stuff.gdshader|70a7ea1035513385587322a7117d69accada6d20|
|game/terrain/sakura_stop/check.gd|9e38192c6e31282dd6f7ceabd9d15d9a60b84f1c|
|game/terrain/sakura_stop/profile.json|aba2989c45cdd9a8e4b908aa10467e2bbeadff27|
|game/look/style.gd|82221800f91715e0d3b506c2a59fc1763481000d|
|game/terrain/places/b20_variants.gd|3643b0a5adc059a228cd31429f21f6ffdc01aed7|
|game/assets/fonts/Nunito-ExtraBold.ttf|85a5a3e0826ab4354f0d043f2267437857ed7caf|

## Petal quality control (actual Godot 4.6.3, no render)

645/645 assertions passed, no failures: 5 synthetic ground and 99 synthetic air petals in 30 cells, 12 triangles each, shadow off, correct multimesh custom data/color, exact real Quality registry. Live changes low→medium→high→best→low→high update every node and both uniforms. QA-only parent hidden/restored all cells; the actual plant setting has four tiers, no user-facing off. No density thinning claimed, actual author uses distance.

|Plants tier|Ground cell range m|Ground shrink-to-zero m|Air cell range m|Air shrink-to-zero m|
|---|---:|---:|---:|---:|
|Few|10.0|6.45|14.0|6.9|
|Medium|15.0|11.45|21.0|13.9|
|Many|20.0|16.45|28.0|20.9|
|Most|28.0|24.45|39.2|32.1|

Author ground bins are 5m, air 10m. Full station 361 author-reported cells and actual rail head exclusion (abs(abs(z)−.7525)>.16) still need real game count and visible culling checks; no cloud-render claim. Actual rail and gravel assets locked above. Gust is not connected to trains and uses no new behavior; no street/Village petal placement yet.

## B50 exact roof scope and dependencies

Four direct include paths: ferry_finish (kind==1 tile only), lake_board (roof=abs(n.y)>.5), snowgate (course3/4 + positive slope .17<n.y<.985), homes/tiles (roof tile material). City palette adds eight districts; no non-roof materials added, only their existing anchored Roofs packets; breeze/cloud wildcard applies to Roofs only. Existing KEEP_LEAF surveyed-owner exclusions unchanged. Source geometry channels are not rebuilt.
These eight additional district inputs are pinned: 8 exact houses JSON and 12 required binary streams present in current Git metadata. Total 54,781 packet rows; 6,872 Roofs rows including one snow unanchored row, 6,871 unique eligible anchored roof records with valid position/angle fields. This is an upper bound on packet membership, not every face passes authored colors/normals or actual loaded view.

|District|Houses JSON Git|Streams|All packet rows|Roof rows|Eligible anchored|
|---|---|---:|---:|---:|---:|
|maple|9a2e61eccba6c435631aa290a8cca68f20a1d86a|2|18961|3154|3154|
|fogport|d914ddade87b4978c189b30367b8ad46b761e186|1|7085|981|981|
|breeze|b33cd27b1529faaa1e0d31713c2da2fa0f0a0956|1|2726|454|454|
|cloud|6ad3362a198c97f21743eab9ba75baea1e85e4a0|1|3708|616|616|
|snow|e28c9766d05e0100ace77b8919551c2507ead0ed|1|1303|194|193|
|star|dfa33a0a7746d6a2840d50e9803559ab1840570a|4|12637|406|406|
|cherry|abcf0cd4d676e110dc48cc054cfacde5e558223c|1|6743|807|807|
|viaduct|94dee8b96fdf94ef167d37fd85da4962e7211544|1|1618|260|260|

|Required binary stream|Current Git|
|---|---|
|game/town/maple/houses00.bin|1aa66d8bbf8caa077bf8a59f1d7c7ee86828701a|
|game/town/maple/houses01.bin|0ba2d37b858735c75da592b93720466fb72bc5bb|
|game/town/fogport/houses00.bin|ee6c255213424460035a7347df321db0f89d0a8a|
|game/town/breeze/houses00.bin|c0f9a7120e1b9de1797bd3c0bf264ffa5957c5ac|
|game/town/cloud/houses00.bin|1229b851f99b8b0712fabf905dc706a44c28f7b7|
|game/town/snow/houses00.bin|f4d5f4e5e2de913dd47e407b81587dc2cec175f1|
|game/town/star/houses00.bin|c79286205f458cce2b923fcab387a771fadce638|
|game/town/star/houses01.bin|6b4cb4fcf7da17893fa7b4b6098209af7d574879|
|game/town/star/houses02.bin|1368ee6495ff21952d971474089b4f9c9a70b923|
|game/town/star/houses03.bin|24c59708e51cce757dbccd337796967664a829e6|
|game/town/cherry/houses00.bin|eca3691206219710dffb0c21627835aa1c02f48d|
|game/town/viaduct/houses00.bin|74607906641e1058aef57078faed09597504fb5f|

Not complete B50-wide: author explicitly holds curved White Crane roofs, Forest cedar, thatch, Deer Plain, Thousand Layers Bay, Mist Spring, Bridge Head, lime and simple distant roofs; unreviewed new palettes and residual red leaf roofs remain visual HOLD. Full-world station/roof scene draw counts, road tunnel layer4 day/night, actual boundary stutter, rain/snow/Forward+ and independent user/manager acceptance pending. Do not expand roof design or claim all 19,598 houses.

Evidence: exact local metadata-only tree fetch, independent git apply and raw GLB header/hash scan; native petal quality test run in isolated tiny Godot 4.6.3 project. No user computer, game branch write, new asset or source design modifications.
