"""Immutable, reviewed Storage Atlas qualification suffixes (newest first).

Use a new first row only when a reviewed canonical replay changes the current
manifest through a known suffix and explicit producer hashes.
The reviewer binds the exact source/tree and pixel-proof receipt to that row and
pins the previously accepted manifest digest. List new producer names and
hashes in additions so reversal verifies them before restoring the old set.

The verifier can only reverse the reviewed chain. It never derives new pins from
the live manifest or treats a well-formed, unrecorded suffix as a receipt.
"""
from typing import NamedTuple


# Godot 4.6.3 Linux X11 llvmpipe at 7e0b09bf0bc1f032e0f0101b3af3cb893dad5387.
# Both pages matched original pixels. Receipt SHA256 72570afd79bc8e70b36bfe78bea416dec5b2ea81fb4685a6bf9c6496c1a3ef21.
CURRENT_ATLAS_MANIFEST_SHA = "9c1f8b6fc4311ccd12ee93af6b90f4543c94fb7146383f386171cfb86e1d2387"
LAST_THREE_ATLAS_SHA = "ed6de079ab73a145e6cabd541b6d26a4ed03dfd72ee9540da180790dba442abe"

class AtlasRollback(NamedTuple):
    marker: str
    accepted_suffix: str | tuple[str, ...]
    sources: tuple[tuple[str, str, str], ...]
    prior_manifest_sha256: str
    source_count: int | None = None
    additions: tuple[tuple[str, str], ...] = ()


ATLAS_ROLLBACKS: tuple[AtlasRollback, ...] = (
    AtlasRollback(
        "; Kitchen and live water service ",
        "a9817f556ab9f24dc2d0a8fc9469cd24ac8519df / tree 1c220d165abb20b1851e7b252394623d61eef9aa. Godot 4.6.3 Linux X11 GL Compatibility. Original three regenerated, imported, runtime, saved and source RGBA match. Receipt SHA256 b41180a599ef805509341c0a929388c6816d52e183e329a86327c8f59551ef71.",
        (
            ("scripts/rendering/asset_frames.gd", "5b88ff79fa367ad3d8d0925f80b5d7db739455ac0e6f6b11ce9b9537ec692010", "e17c67df71c2e3868cf014058273c2d468018a235e01df911fecf8079f2d46d7"),
            ("scripts/rendering/asset_plain_water.gd", "412e0d94505cb06da7c4b17467685ac1561b7ac7709f2aeb3bf4acfb82e81872", "09fc485c637d40b6955a5163a89e7bf7b09a283fae7681e8873aea77098182bd"),
            ("scripts/rendering/cafe_sink_wash_art.gd", "66f6bef1a2bc42eec43ebde361a44b703632caadd3a7df5c48bfaf9bfa066b51", "953aab7adef1d8df664ed773e6c8c6f3c7760f4943c46e979fc6486952856b20"),
            ("scripts/rendering/directional_character_art.gd", "fc3d749dbc2ae6d4f950074e4b5ebe2619972933807d51fd04a2da36f16f9a0f", "03f85e291f300d99efb55bd06176990e59bb0303814ae992709ff9f8ea3445fc"),
            ("scripts/rendering/illustrated_cafe.gd", "4667d88e28cc382a0df0b51d60d806dbca879cc019786f261ee9595b6f6631ce", "11976da8fc4f2837bb75478436b376889a5b41508d7687495e5a2388a6c1e94f"),
            ("scripts/rendering/illustrated_furniture.gd", "928273f5428331c06e1d355f858eb0ab2b2885f50cbdcb5bb46a9ce37ad8bac4", "9e94b40a4f28cc94e295fe73c861e81ba3611cb300c8806ef2b240f90637697a"),
        ),
        "cc4c7cf4d6d2d442eec911c578f8e670cdc786ea8929a6ae291a2381fd6498d9",
        source_count=100,
        additions=(
            ("assets/furniture/basic_sink.frames", "4f6e869387b8ca0e08ce39114aceda170b8ba0a5e286bf4fd6be78d935c6f419"),
            ("assets/furniture/kitchen/Pour.png", "13e1ea0e2d4839bf065e30cc8f328eb5b60edd0de7eddafb431c65481a91088a"),
            ("scripts/rendering/basic_sink.gd", "9792c4ca5a9e2f0f6647bd2f98e24d681f39eda140d1fab5a91fadcb83ccd0cf"),
            ("scripts/rendering/blink_live.gd", "8cc070c21dd4ada525ee30dd158223138fe426af601ae8baafcc469020a4680a"),
            ("scripts/rendering/blink_rig.gd", "1f06d3c13454cdab7e1a923241e7cd3c9a1e873691edcefa0d2cb33c4a178c70"),
            ("scripts/rendering/blink_timing.gd", "2bf44c9760783d0891dc27c6f600b6ae4be363af3a0df4ccd73fc0406e47aa0c"),
            ("scripts/rendering/kitchen_hd.gd", "2b86c0e6bd9236b41a04b75877eea8bfa607a9e98c47e6ed2fc7f6de54a4574d"),
        ),
    ),
    AtlasRollback(
        "; Resident roster qualification ",
        "e04efcd8ceff9476ba795379c36a9b4f3b6a3e21 / tree 9d9fe4ae70dc26157c0b7413a2bbc4962f54a86a. Godot 4.6.3-stable (official) X11 gl_compatibility local native parity. All three regenerated, retained, saved and direct source RGBA match. Receipt SHA256 659a20f5c45e4fae08c5fe29b2292cafa496681d8eb2de38373efa573bc5225d.",
        (
            ("scripts/rendering/illustrated_cafe.gd", "11976da8fc4f2837bb75478436b376889a5b41508d7687495e5a2388a6c1e94f", "63f53807e9da2d151c0acb17ed6ab76b75f0fc8c85a2cd5ba92d487597d9f022"),
        ),
        "857a7620063ef6d14fea6d48f764b5aa6e852e07b0d72daa768a54882cf09b56",
        source_count=93,
    ),
    AtlasRollback(
        "; Split actor lifetime qualification ",
        "b950054703deb27fdd028d9c47c01e6f6be3077c / tree f2b9f5cab1b42a5ec5780b10ba3af21845001f2e. Godot 4.6.3-stable (official) X11 gl_compatibility local native parity. All three regenerated, retained, saved and direct source RGBA match. Receipt SHA256 dd8b42947679bc61756da2a985bb0f5b32ebddf554d7b399be4bf754d93c6e83.",
        (
            ("scripts/rendering/illustrated_cafe.gd", "63f53807e9da2d151c0acb17ed6ab76b75f0fc8c85a2cd5ba92d487597d9f022", "89311946356aba4d003f9f2ac799124318c2b6d9aef1c250e289142d21eddd4f"),
        ),
        "6f0c9c1089b6ce501cdc5bdb552ac69c61829ed06302e9b87fe14d5e47f27e93",
        source_count=93,
    ),
    AtlasRollback(
        "; Incremental scene qualification ",
        "c6db2df194efbf6113fde5821f3cd79cd122861a / tree 08ed62b7ef7daca165b1c1148541836723af6acd. Godot 4.6.3-stable (official) X11 gl_compatibility local native parity. All three regenerated, retained, saved and direct source RGBA match. Receipt SHA256 9399dea1ed79361dcb13d7868b88f4834c871d1f1075da4c294ea65fe320c446.",
        (
            ("scripts/rendering/cafe_native_draw_node.gd", "c8723b430bd20cd1e9ccb0e0af9bd8cb63156bcb4431ad8770e4ef02583d8163", "b7caecda0669e81a96c8ff26d9aae8099f9e3fe5241a9b3a0b5d1fa74b6ce005"),
            ("scripts/rendering/directional_character_art.gd", "03f85e291f300d99efb55bd06176990e59bb0303814ae992709ff9f8ea3445fc", "57a9b9f4efd499e6b927962cd8a0acfda0cf380fb9f9d77200143570dbe8287d"),
            ("scripts/rendering/illustrated_cafe.gd", "89311946356aba4d003f9f2ac799124318c2b6d9aef1c250e289142d21eddd4f", "08f48a4e298ad2fa10fc0189d910aef944ebce0ba78d975e5326d25dd64e2403"),
            ("scripts/rendering/illustrated_motion.gd", "88347ebb8285a7a8c1e858fdf166023e685b19d815b7d94723683faa36cdc29a", "22a86b4f6efc8f69e15452dd204226c00fb6d3783ea9ca1026bbf2513c899dd6"),
        ),
        "d0fa6d176a34dcc80dd133193d17639c5c5b2af1ad7fd4fc92eb0e3bea3e7377",
        source_count=93,
    ),
    AtlasRollback(
        "; Motion snapshot qualification ",
        "70aa052b8bb4a88800513c84b4e6b40fd8acea2e / tree 3e5716c3d886b1280604f86cc89644937d65d777. Godot 4.6.3-stable (official) X11 gl_compatibility local native parity. All three regenerated, retained, saved and direct source RGBA match. Receipt SHA256 95a735fa59cd61de6402182c909a50413831179fb43e98cb765ee58a0ea92e01.",
        (
            ("scripts/rendering/cafe_native_draw_node.gd", "b7caecda0669e81a96c8ff26d9aae8099f9e3fe5241a9b3a0b5d1fa74b6ce005", "6727545d112a12d9516e4b7ac1d6038f501efdb4da0d0c97de255db1bc0d5eff"),
            ("scripts/rendering/directional_character_art.gd", "57a9b9f4efd499e6b927962cd8a0acfda0cf380fb9f9d77200143570dbe8287d", "9d4aaece3fa57161ebb27853933bd29d3990b58f802810f41e5d10cb83111264"),
        ),
        "cbe32812b02c65b73add2faf1a54c40ad00a92306f2fba2f244aabbc64c92835",
        source_count=93,
    ),
    AtlasRollback(
        "; Actor and table retention qualification ",
        "04f42d46969251b9391588ecbe4cba47a0019908 / tree b333eaca4c05f622da176be93e095c0280ba3c5a. Godot 4.6.3-stable (official) X11 gl_compatibility local native parity. All three regenerated, retained, saved and direct source RGBA match. Receipt SHA256 88cf670afc2aeb140bc1c0cb4c649d7e371fd7cd5155d332b6414c791385ea4c.",
        (
            ("scripts/rendering/illustrated_cafe.gd", "08f48a4e298ad2fa10fc0189d910aef944ebce0ba78d975e5326d25dd64e2403", "6bb92473effa60589d90a8aff37c39c77260a24eccef00c41cf2edb88db7063f"),
        ),
        "ce43ed33bb2a3f00c49550f6389d7b18f9aac09661e99b3c09c45cb3e7be197b",
        source_count=93,
    ),
    AtlasRollback(
        "; Work pose qualification ",
        "8fda3800576e963538d258fb19c68f1e015bba9d / tree 6eb582a090df9e986402f7187cb9e99bdc48a462. Godot 4.6.3-stable (official) X11 gl_compatibility local native parity. All three regenerated, retained, saved and direct source RGBA match. Receipt SHA256 20b491a5ac14ba3ba59b08817ba4855e889195539cdf1b7f9360220b2f8a283e.",
        (
            ("scripts/rendering/directional_character_art.gd", "9d4aaece3fa57161ebb27853933bd29d3990b58f802810f41e5d10cb83111264", "9de37830601160d0661e5ee7b6c1382073c46194cb7a2f2ca997e3ef3f6a4e53"),
        ),
        "5cb26dd94cf39831a2e6894704bdd9d328ca09c1a7681837a07a3024fc7e62de",
        source_count=93,
    ),
    AtlasRollback(
        "; Guest cue qualification ",
        "ddba63a8ce859b80f5e7b3e3d74e9ab84b5ec86a / tree f198a05b3d8f33887b552eb02fad4e989d942b13. Godot 4.6.3-stable (official) X11 gl_compatibility local native parity. All three regenerated, retained, saved and direct source RGBA match. Receipt SHA256 427289e2147d08020b9f01952f64fc823d4af06b4fa36a5be02404e4b7e5aeba.",
        (
            ("scripts/rendering/illustrated_cafe.gd", "6bb92473effa60589d90a8aff37c39c77260a24eccef00c41cf2edb88db7063f", "ebc40cbef757b81c5f15254888de4a48933df8a62d97294ffbe33e53b5f95792"),
        ),
        "29823886b53c0537cfda1a19a9696c055d9212dc85613313b91684f2153be7cc",
        source_count=93,
    ),
    AtlasRollback(
        "; Sink workface qualification ",
        "ee4ba8bd19ebdeeb625fa8bcaef91eaf4c127a35 / tree f8eb8306b4b18951eb57386c30d616084aed3a56. Godot 4.6.3-stable (official) X11 gl_compatibility local native parity. All three regenerated, retained, saved and direct source RGBA match. Receipt SHA256 f08c3574026c2d5a2078b0fc2117722612c711e2c5fa0a74285007b74165cbdd.",
        (
            ("scripts/gameplay/cafe_dishwashing.gd", "e59ec07c4cc2074cbfd4b6f3fb7b93e03828119a6ab077bdb90a882d78339e3b", "2ef30d79deb8b38f841ff949c46c375d5ce5c713651af031c053988c8f0b8298"),
        ),
        "83a3bc3a4ed01a4e76c7ca985c695d1346aa2d457218d805d365da340af8677a",
        source_count=93,
    ),
    AtlasRollback(
        "; Seated body reuse qualification ",
        "b22c0fbdb7d4324b1e10edf96240ae79261c3f6b / tree 8730acd0fc1ed6362d6cf1dbf5d0242b6c604b09. Godot 4.6.3-stable (official) X11 gl_compatibility local native parity. All three regenerated, retained, saved and direct source RGBA match. Receipt SHA256 f3ad50d352e7b123a6d0b96a52dcdef60487ca8454f2d477f2c08778f1dcbb33.",
        (
            ("scripts/rendering/illustrated_cafe.gd", "ebc40cbef757b81c5f15254888de4a48933df8a62d97294ffbe33e53b5f95792", "fbba4ae8982c743601170141a8fc5626b1419f47d2fa9601408331f1ff2cf0be"),
            ("scripts/rendering/illustrated_motion.gd", "22a86b4f6efc8f69e15452dd204226c00fb6d3783ea9ca1026bbf2513c899dd6", "6b2cc73f2a45bd1dc2ef400d3c6762f862d7b041ec9b8fe3211bcfd2a9ec514a"),
        ),
        "944dfb4f62eea7723be324e29cc467873436d80a7c62432fa951851b78969900",
        source_count=93,
    ),
    AtlasRollback(
        "; Grounded stride qualification ",
        "e9e056c2f7c95e1a7e03f3d7b5651854a4455ce1 / tree ed84672cf87568680c8776604d97619c9dd5a26f. Godot 4.6.3-stable (official) X11 gl_compatibility local native parity. All three regenerated, retained, saved and direct source RGBA match. Receipt SHA256 9f8334fd469ff20318b95642275e034364f808098ffa08203879e9da92f86114.",
        (
            ("scripts/rendering/illustrated_motion.gd", "6b2cc73f2a45bd1dc2ef400d3c6762f862d7b041ec9b8fe3211bcfd2a9ec514a", "891a90032bed6cfb9f76a09e023808a3f69d8cc47a453365ce0cd22ebdc7a7fa"),
        ),
        "310ff576bdd6b1448ef179ea3a187d784caa918c180ddfaa54afac6cd2cba9fe",
        source_count=93,
    ),
    # Native replay tree b352298842220554ef2e99e1fcdc708aa1e2d3f5.
    AtlasRollback(
        "; Service scheduling and pose cache ",
        "52322f7c9e98d7e68609feb8812de75141e43b80 Godot 4.6.3-stable (official) X11 gl_compatibility local native parity. All three regenerated, retained, requested, saved and direct source RGBA match. Receipt SHA256 2b6a693c0b5c66ab34e49dc9f0fb2f3064e8e6b60765b122574afb3d8c73c914.",
        (
            ("scripts/rendering/illustrated_cafe.gd", "fbba4ae8982c743601170141a8fc5626b1419f47d2fa9601408331f1ff2cf0be", "7747a61db8f304e49f74526962a6bfe5e7dc7c1290df8f3fe302a03c0e1b74ea"),
            ("scripts/rendering/illustrated_motion.gd", "891a90032bed6cfb9f76a09e023808a3f69d8cc47a453365ce0cd22ebdc7a7fa", "c009ca963de0f9fe95debd1cb40c51f556ff4c7dfd268011a8b7e17a4598a683"),
        ),
        "10769b29d984b68f09cd78046f06b2a2cb175e020229ef3fdc16d507853d11bb",
        source_count=93,
    ),
    AtlasRollback(
        "; White Water cabinet and restored starter oak qualification source ",
        "6149d16fa9dc42a7a7707bb979dd115374404660 / tree 017305df3aedecdffdccd4c3bc528e4b062b1f71, https://github.com/yiyousiow000814/little-leaf/actions/runs/49957490526/job/153984240484 attempt 1. Godot 4.6.3 Linux X11 GL Compatibility. All nine retained, regenerated and source PNGs match the original three in encoded bytes and decoded RGBA. Atlas parity receipt SHA256 a1aa38c564a534c25cc7c86149d1ceb42c5e3a402d3174e12d1a67f854924678; summary SHA256 bd4fb1da8e01883c16d9c1877261939cc8076a63864d1ed407b29261979cd176; atlas archive 17071778477 SHA256 67fb05c1d5fd26758c2f28dbc52e3afb4b1043adb4264eee91e1939ec1935dd3.",
        (
            ("scripts/rendering/directional_character_art.gd", "9de37830601160d0661e5ee7b6c1382073c46194cb7a2f2ca997e3ef3f6a4e53", "acc37c9ca66381dae56ec740e366b3f610c884b3517e8180297b4619462680ea"),
            ("scripts/rendering/illustrated_cafe.gd", "7747a61db8f304e49f74526962a6bfe5e7dc7c1290df8f3fe302a03c0e1b74ea", "76730bd37adef8cddbcb849f5fc955ee2a118420b09c3787873032751ff6640f"),
            ("scripts/rendering/illustrated_furniture.gd", "9e94b40a4f28cc94e295fe73c861e81ba3611cb300c8806ef2b240f90637697a", "f36b9bfcc031b9c878a1f87bb891ef3a08f9b0dd784bff2105d4ecdfccde6bf8"),
        ),
        "7e791bb194f0dd2d5c0567eb6e7bdc0683b43d76dbc4c86ae5ae4ef72c621ecc",
        source_count=93,
        additions=(
            ("assets/furniture/plain_water_t0.frames", "fc13085b00631d4ccf097bfb82ebe83115a3f40c6dc7610bed12ac73e04bebf7"),
            ("assets/furniture/plain_water_t1.frames", "27226148019872d4bb9adcb9c95f69b0a7a77457cb5c6960676634a60c949b8b"),
            ("assets/furniture/plain_water_t2.frames", "79eb6b300d9b30f3f45b2a168d6fd7fdaa8c620b642f4eace4492fda284747a9"),
            ("assets/furniture/plain_water_t3.frames", "42234ca08f028435c704c64c74f3af993580ab0bab5e2d87d5b971a6fbefe987"),
            ("scripts/rendering/asset_frames.gd", "e17c67df71c2e3868cf014058273c2d468018a235e01df911fecf8079f2d46d7"),
            ("scripts/rendering/asset_plain_water.gd", "09fc485c637d40b6955a5163a89e7bf7b09a283fae7681e8873aea77098182bd"),
            ("scripts/rendering/atlas_sprite.gd", "cf01d8ac78ea657c2ec7910472b7899d78dc275f4436af17645817da51a47775"),
        ),
    ),
    AtlasRollback(
        "; Chef work-tile and side pickup qualification source ",
        "c5e9d6fc8300af6b696a253045d2ecc5178cbf77 / tree 8a8f9a0038b6d5d3277f3da782a8058d28296463, https://github.com/yiyousiow000814/little-leaf/actions/runs/49846015505/job/153592108586 attempt 1. Godot 4.6.3 Linux X11 GL Compatibility. All nine retained, regenerated and source PNGs match the original three in encoded bytes and decoded RGBA. Atlas parity receipt SHA256 ec77d977efaf689684c59060af5ee25b2522e3d10c8941966da74c06d3916c9e; summary SHA256 7689d881e9d248344308572f4c05ebf2df5b7278e3a15d4dc6cb93b8c4c67e71; atlas archive 17022436568 SHA256 f1343832914c7d625dc4ee7a37fae3897cc58b2cf54e0270729001b4c8908cb1.",
        (("scripts/gameplay/cafe_dining_sets.gd", "d5cf2436e17bf2664a34606c7077675c9d2da6b45015db69c0e3215c1b51f967", "d50a1ce379094b6c4168afbaffcfc909c257554f4c84579eb7235e7c0d67d606"),),
        "e8960ec00f226bcfcadec0c3a08f18554893c4bb7feb9dfcd1b978d872189724",
        source_count=86,
    ),
    AtlasRollback(
        "; Web entry qualification source ",
        "54ee81abda427fd78ef549fc2175a0abfc96eb5e / tree 3356d15fd096a26b4062019f8e749a5f95e6bba1, https://github.com/yiyousiow000814/little-leaf/actions/runs/49837159522. Original RGBA matched for all nine images on Godot 4.6.3 X11. Receipt SHA256 2dde3c41abf9dd7ccc6ce24904eadac78cae861c56de7317905c1e8d661e5de1.",
        (
            ("scripts/rendering/cafe_background_cache.gd", "b0992c6bfee5fe633d131fcb5017e586d4f9e2e35e728ef01b2e44f1d955b8cf", "11cb8b2ff175dc354533c1ce043c53520ea062797aca7a837c168520549d14fd"),
            ("scripts/rendering/cafe_shape_2d.gd", "80a957948804f7ee0a21146a3102c8b48312399d533e7b10ecc831b52d1240c0", "b5cf98619dcbed4bc541b373299dd70eb7833386c3349012f6b9ff3737fdfb89"),
            ("scripts/rendering/illustrated_ground.gd", "a320b0b6f30370e4e07e2947547468cdec9e88fa09113b59afccee32580633e4", "32a906a874b1d34614a78a5225461601199516a284866942aa7dccf76f3739aa"),
        ),
        "34bb766735fb10e67ddc31a5ef14fff4651be722bf3243b4bb2fbabcd22e0025",
        source_count=86,
    ),
    AtlasRollback(
        "; Shared planes #557 qualification source ",
        "9376e2aa0a48575d92280f5e6a5ce5d786f6dc80 / tree 989bbad82aaa6d0438ad4ef6b185d97d5a671d04, https://github.com/yiyousiow000814/little-leaf/actions/runs/49837083108. Original RGBA matched for all nine images on Godot 4.6.3 X11. Receipt SHA256 791a6bd9df73c158b560c6ffa1521058d1141ab85d63f14d8cbe8e8dae8a4a53.",
        (
            ("scripts/gameplay/cafe_dishwashing.gd", "2ef30d79deb8b38f841ff949c46c375d5ce5c713651af031c053988c8f0b8298", "b11e60709bf0ab3935029b55046e03416560e2ff736dbd138056027c1ac5f23a"),
            ("scripts/rendering/illustrated_cafe.gd", "76730bd37adef8cddbcb849f5fc955ee2a118420b09c3787873032751ff6640f", "f53793a1d3a390e42186c44ef8707e9084f114dc7821a90946de2a52f5aaea06"),
        ),
        "f71892e5d94dc6f214b4e7f4e3d8767d5f9907bf3147b7812bb4e3696a359140",
        source_count=86,
    ),
    AtlasRollback(
        "; Dirty-seat service admission qualification source ",
        "d24145a837f6a0fa455c9c2da812c10b5c3cf901 / tree 0555ba8e59ab79c3b3223f9cd3b8b679a27c6c01, https://github.com/yiyousiow000814/little-leaf/actions/runs/49804625214. Godot 4.6.3 Linux X11 GL Compatibility. All nine retained, regenerated and source PNGs match the original three in encoded bytes and decoded RGBA. Atlas parity receipt SHA256 90c7edeb2443cee54da3a0404a69e2af29f0df81903476041fca947f03e1b7a9; atlas archive 17004156939 SHA256 115b1e46d873efd6469749536cecba00650267f62d7d73c1b6a7588c9ca5403e.",
        (
            (
                "scripts/persistence/cafe_runtime_codec.gd",
                "dded1373e10619485c9a0ca43a945d349351c01f4bbd1491605b560bd6dea9b6",
                "458310e00545e2fca676db56ae4638e656865279e57bf82f03f3828626e8ad8d",
            ),
            (
                "scripts/world/cafe_parking.gd",
                "fced2527c60ebc4d2ba03b37d331e35fde218ba121fe9bd7934639fb3dbd8bd9",
                "8e6b7612be24a45dc4c5b70e1c7339f0135d6504655840f5e7ba6941b8e1cbe8",
            ),
        ),
        "1deda58958d4a19f8e046196b502b4b6fd0e2563d85f141910f6764d78f8e5f2",
        source_count=86,
    ),
    AtlasRollback(
        "; Starter floor corner oak qualification source ",
        "f34f5b75a3873ca3149cc1d616ff8eeaacb27957 / tree 5081618a85ccb6ade73263aaa8af8345a4a60209, https://github.com/yiyousiow000814/little-leaf/actions/runs/49784928927. Godot 4.6.3 Linux X11 GL Compatibility. All nine retained, regenerated and source PNGs match the original three in encoded bytes and decoded RGBA. Atlas parity receipt SHA256 4711117c828bd22847f5d7e223ff5b335a736c345cb786c580062eec6f369249; atlas archive 16991504221 SHA256 2c407b8ea3378ab5ba1b101b84c6d89fc2fa20bda596d72d1545a424594537d1.",
        (
            (
                "scripts/rendering/illustrated_cafe.gd",
                "f53793a1d3a390e42186c44ef8707e9084f114dc7821a90946de2a52f5aaea06",
                "961ca8170b48238ec971aec7074b53fe916402149926131b6bcb73d949ce72c2",
            ),
        ),
        "05af0169a2e56ab4b4fdcc438e9b159a4f488719315306bc35e568799aa9310f",
        source_count=86,
    ),
    AtlasRollback(
        "; Rug Decorate preview source ",
        "4e039593e4595ea3e206bd75d1084c3732c06b3c / tree 6c16bcc7faa40a5c9a11a9661b162988f34179fb, https://github.com/yiyousiow000814/little-leaf/actions/runs/49765351990. Godot 4.6.3 Linux X11 GL Compatibility. Canonical replay independently decoded nine images; the three retained, regenerated and runtime PNG sets match byte-for-byte. Atlas parity receipt SHA256 921855370cd99bcd3730e4a0365e8edb19e1745da464cbe48d688c65ec569ab9; atlas archive SHA256 8f1ad904fd052b162673ff0a381cadaaac2df6c8d23bdb341d65d4fe967c2ccf.",
        (
            (
                "scripts/rendering/illustrated_cafe.gd",
                "961ca8170b48238ec971aec7074b53fe916402149926131b6bcb73d949ce72c2",
                "3d3d6201516c241689829f2d62e2f81987d795adb5a6471c40d2b69a30783ae5",
            ),
        ),
        "ebb4614d091de57686bb3a045be1d701a11f968e13d5de5db332da8acf816210",
        source_count=86,
    ),
    AtlasRollback(
        "; Full-tile square dining source tree ",
        "cc69baed6bf96de95a9c636501566da9113c5ca1, Godot 4.6.3 Linux X11 GL Compatibility, Mesa 25.2.8 llvmpipe. Canonical regenerated, imported and runtime atlas textures and both native PNG checks matched all three reference RGBA digests. Parity receipt SHA256 0705dca17cb979d4eac173e3b2eeca75ca8e86db78b6748cfdf4b4dad4b9aebe. The atlas images, imports and cells are byte-identical to main.",
        (
            (
                "scripts/gameplay/dining_placement.gd",
                "6bd367b5098d2dff59c19d38c30d0df21e6162db24b7e52f4bebdd4f2d9bd73d",
                "b8968c491cb1added9519e3e248b067e66b5c44f5cbf2bf545d6daf293a65689",
            ),
            (
                "scripts/rendering/dining_style_art.gd",
                "52e535ee995a6b9beb63418767a775de13be89c548679280d65b1b8eaf087afd",
                "ab655262ec610bb100d29d28d65217b5c0ea7b6d0d89c30d7b10f05bb32062f3",
            ),
            (
                "scripts/rendering/table_work_contact.gd",
                "3dccb2c14815bd8fdf7e9a426bb57a70c0762b3f8dbf06c702b510b366f868f5",
                "ed5ec5b3cc8754909e2ad1241cc067eb6a22659295cb216e925e7c97d91d8d98",
            ),
        ),
        "dde9c25b6ca6d047ac435c981929e159e844ab1225fc215a31560b7a053675bf",
        source_count=86,
    ),
    AtlasRollback(
        "; Inactive Economy after stable native drawing slots tree ",
        "70356d391f5c8332b09d3ae138e16286fad0ba0c, Godot 4.6.3 Linux X11 GL Compatibility, Mesa 25.2.8 llvmpipe. Canonical regenerated, imported and runtime atlas textures and both native PNG checks matched all three reference RGBA digests. Parity receipt SHA256 a04d87f9ff9d6bda9752d3c66a77c8a1834401cd896d1aaf3efc9cc9737823d8. The atlas images, imports and cells are byte-identical to main.",
        (
            (
                "scripts/gameplay/cafe_dining_sets.gd",
                "d50a1ce379094b6c4168afbaffcfc909c257554f4c84579eb7235e7c0d67d606",
                "d574ff52d33a8acceeaa40011779d0a8143ffdab55efea50f1d4362b3df73333",
            ),
        ),
        "37af09e1c61233acbea304de370081253bc23d3c1d8de9590b3e3f9526dc1e17",
        source_count=86,
    ),
    AtlasRollback(
        "; Stable native drawing slots source tree ",
        "c13a4619a9176b236bb4cc8c449c9a4d551ad0d5, Godot 4.6.3 Linux X11 GL Compatibility, Mesa 25.2.8 llvmpipe. Canonical regenerated, imported and runtime atlas textures and both native PNG checks matched all three reference RGBA digests. Parity receipt SHA256 3f14e9fc15a738f129fc0410560222a23a632145a56df151b8b951ec05ddeb48. The atlas images, imports and cells are byte-identical to main.",
        (
            (
                "scripts/rendering/cafe_character_pick_geometry.gd",
                "5dabcd576fc5bc50bc0c41c3cb3835545828ea2e8680ed759bed508e7e4a5046",
                "4dee5fdaaf6145f02fc0154d5997b791441aa390d0bd548cec80b5fbfe286bf3",
            ),
            (
                "scripts/rendering/cafe_shape_2d.gd",
                "b5cf98619dcbed4bc541b373299dd70eb7833386c3349012f6b9ff3737fdfb89",
                "1a50c97cfe511b76ee9df4450670a63384064a1e3c32ea8db67d00be438967ed",
            ),
            (
                "scripts/rendering/illustrated_cafe.gd",
                "3d3d6201516c241689829f2d62e2f81987d795adb5a6471c40d2b69a30783ae5",
                "6bff12c8c724640b417b66dfbc06a056644457c7fcd59418ba123bd46ed5b30a",
            ),
        ),
        "2fde59b598e26dce99759f1ae39437d3d7b007b4468943478782a53c02220249",
        source_count=86,
    ),
    AtlasRollback(
        "; Service contact and road join qualification ",
        "source d2a6c205d01ff64e55cae86dc3e8d5c3eaed6945 / tree 40a3f163b6dcf347076949da56b223f731b09fac, https://github.com/yiyousiow000814/little-leaf/actions/runs/48928489889. Godot 4.6.3 Linux X11 GL Compatibility. Three regenerated, runtime and source atlas sets matched all nine RGBA references. Receipt SHA256 203159ec1b2c43e0189874c2eff2c199c37e6554718d8d3a17918e2406e982b5.",
        (
            ("scripts/rendering/cafe_sink_wash_art.gd",
             "953aab7adef1d8df664ed773e6c8c6f3c7760f4943c46e979fc6486952856b20",
             "295a503c4f8b7341155d9108e2056c6aaefaab76bde255210a2c58252f256b28"),
            ("scripts/rendering/cleaning_tool_pose.gd",
             "df8b839241db0d2de06eaf46e81c65300a498aebb9d3ffed9042f0ddff50944f",
             "7db4ce29ec3899d79999b54be0cd24355069b9f9b002fb38a390c4e5f509429b"),
            ("scripts/rendering/illustrated_cafe.gd",
             "6bff12c8c724640b417b66dfbc06a056644457c7fcd59418ba123bd46ed5b30a",
             "81e4a4a9328099afa7ed5d6fa80b70e5486e904db0a181b80ed0a89bb74a0ce7"),
            ("scripts/world/exterior_environment.gd",
             "2daa3d9e6cd0137e832764eb283b6628c0f2977a5a9c669f58767685af65a5a5",
             "2fdfb1a4698fcc4ea8ef70caa24420807511dfde2f0f0da500418214f4faf0d2"),
        ),
        "d78c683db87dd22ace7d9aa1b35495a29ff99e0853ed0cb35f62c7799cf89c3f",
        source_count=86,
    ),
    AtlasRollback(
        "; Compatible decor variant qualification ",
        "source ee1095482319181755d9a28b6e704ce3e075a3b9 / tree e254d78f40ce95d7c8790f98193364574642d65e, https://github.com/yiyousiow000814/little-leaf/actions/runs/48922305179. Godot 4.6.3 Linux X11 GL Compatibility. Canonical regenerated, imported and runtime atlas RGBA matched all three retained references. Parity receipt SHA256 1aa9e23519e82abbcd75a756e7203e5c81b6bb990505155630e389ca22e13474.",
        (
            (
                "scripts/rendering/illustrated_cafe.gd",
                "81e4a4a9328099afa7ed5d6fa80b70e5486e904db0a181b80ed0a89bb74a0ce7",
                "0009b56a10cb276e617cd3596888a65685b40418d83a5e3365d2add7715b11a0",
            ),
        ),
        "e9facaecbee44a6f4eb0fe4f7a5175ae8ee2471341301c1a8f98a5dd42ceb06a",
        source_count=86,
    ),
    AtlasRollback(
        "; Catalog and compatible character qualification ",
        "source 17792ec0c126f0746db94355c1836482ef473f32 / tree a7920e0451faba0d52c6223675847e50f674d78c, https://github.com/yiyousiow000814/little-leaf/actions/runs/48919991363. Godot 4.6.3 Linux X11 GL Compatibility. Canonical regenerated, imported and runtime atlas RGBA matched all three retained references. Parity receipt SHA256 a71e6cf4d668ca406e41ed8480fee913c3e21a74b794748cae6991d9cabb1b11.",
        (
            (
                "scripts/gameplay/cafe_dining_sets.gd",
                "d574ff52d33a8acceeaa40011779d0a8143ffdab55efea50f1d4362b3df73333",
                "300fe1979fd31f3700dbb02441cd0c96ba17406f4388755ef5e8bccf395a3dd3",
            ),
            (
                "scripts/gameplay/cafe_floor_tasks.gd",
                "607e1219b249a210a6898cf85b08da18567eafdd6d7093e11fac3a51a37b542e",
                "194af821c04b964f7b61d6b861e7b3b00add0d5889d1ff2fc24b13b878919ebd",
            ),
            (
                "scripts/gameplay/cafe_staff_relocation.gd",
                "0373401b82ffdd7e1eb1e15112736598ae5e0fa1aab7cd60e5f331d603e51be9",
                "f89e219b822e8d95c6bdbf58b607f1e1c2d47f43838a323d4f2c0319b0552d1b",
            ),
            (
                "scripts/gameplay/floor_cleaning_approach.gd",
                "c617f4bd891c02b33da02a8eb17fda26f2bcd0da3c12bbc76fa6867fe89bb315",
                "b43fec8c370d608faeaec5a57c9c40894ad699b36fdce8d58bb5f88e189243fe",
            ),
            (
                "scripts/persistence/cafe_layout_hold.gd",
                "04e323b78552f571e1e7ed775605970a2e830fb88dbee4839225982753b8cd12",
                "9b8eac3c4dfdc4f57ef1d5bea10c44de660447510b54357b2588bc6c6734124a",
            ),
            (
                "scripts/persistence/cafe_runtime_codec.gd",
                "458310e00545e2fca676db56ae4638e656865279e57bf82f03f3828626e8ad8d",
                "b261dabaec7d3c4942afb34163aeb0f5025d0bf122fe5b5a3fcf45ee79be165b",
            ),
            (
                "scripts/rendering/directional_character_art.gd",
                "acc37c9ca66381dae56ec740e366b3f610c884b3517e8180297b4619462680ea",
                "748c1400196809f1e082a57608545f71947ae85d4b8168d60318f5ff80457a81",
            ),
            (
                "scripts/rendering/illustrated_cafe.gd",
                "0009b56a10cb276e617cd3596888a65685b40418d83a5e3365d2add7715b11a0",
                "c1f4e1e9ee13649920badb6c5d56166c076ae090e16bf48696f62b5b7cd7d0ba",
            ),
            (
                "scripts/rendering/shared_work_stance.gd",
                "96ce551d85e4b9146b8fceb5f1b9bb82ebe972370f223236bdf4ffe3ead812a2",
                "628bb8977df1c79bfe7d659153444ab3cbd34c992c3d068e3d9f9e54c6da8354",
            ),
        ),
        "897e2b382d8644e07921cf595bf1fe9b5dab186104a9d7145722180f9e2da841",
        source_count=86,
        additions=(
            ("scripts/gameplay/cafe_menu.gd", "242df47e83c1c93341fe9b9b58c27ce96747e222748871cab542c48727f87927"),
        ),
    ),
    AtlasRollback(
        "; Storefront and exterior polish source tree ",
        "f2474deabb783d0a8ae5bba57c4aa8cb5c253fea, Godot 4.6.3 Linux X11 GL Compatibility, Mesa 25.2.8 llvmpipe. "
        "Canonical regenerated, imported and runtime atlas textures and both native PNG checks matched all three reference RGBA digests. "
        "Parity receipt SHA256 baeb986fececfd57f0facfc2668de0c121b86eda99f633fa89a93c8a3fcf1c2e. "
        "The atlas images, imports and cells are byte-identical to main.",
        (
            (
                "scripts/rendering/environment_greenery.gd",
                "87229e376289bf192a0dd96140b542279429f92333e0bfffc749eec07b1fe6f3",
                "f289e815bc2269fc37366bf85940383eec62a5f85fa2c25fc6baf5597ec69d77",
            ),
            (
                "scripts/rendering/illustrated_cafe.gd",
                "c1f4e1e9ee13649920badb6c5d56166c076ae090e16bf48696f62b5b7cd7d0ba",
                "5d0eb8705f4f7cb715498a918d4f9543d89de3b250c88be3b351f5f0e50981c0",
            ),
            (
                "scripts/rendering/illustrated_openings.gd",
                "49da96a841623d34aa935fbb44f2a22c9b5dd853d7c7737264e3209cbd575328",
                "068253f3f5ee43f419831697476f14221ffa61938e1c39b097095a85f84e3493",
            ),
            (
                "scripts/world/exterior_environment.gd",
                "2fdfb1a4698fcc4ea8ef70caa24420807511dfde2f0f0da500418214f4faf0d2",
                "d7bac9e219156aa5fc4576d35b5d9a717cd9c4a8536abed27f0fff81e256627a",
            ),
        ),
        "7c61dd74cd0dc890bae01ed08b736b1560a89f5d5cc134ed6178995a528ea743",
        source_count=85,
    ),
    AtlasRollback(
        "; Shared work stance source tree ",
        "af33079489e40d10e605c613964eb4ddcf652c6b, Godot 4.6.3 Linux X11 GL Compatibility, Mesa 25.2.8 llvmpipe. "
        "Canonical regenerated, imported and runtime atlas textures and both native PNG checks matched all three reference RGBA digests. "
        "Parity receipt SHA256 525b576e594869f56adfaa6b8ba54d58ed3f88d8a0c984be2f77f045baeb118c. "
        "The atlas images, imports and cells are byte-identical to main.",
        (
            (
                "scripts/rendering/illustrated_cafe.gd",
                "5d0eb8705f4f7cb715498a918d4f9543d89de3b250c88be3b351f5f0e50981c0",
                "69d63b86aa5ea384e7520f612be9ba8b9c9b0fac731a33c05094a6f5e9a57ee6",
            ),
            (
                "scripts/rendering/shared_work_stance.gd",
                "628bb8977df1c79bfe7d659153444ab3cbd34c992c3d068e3d9f9e54c6da8354",
                "8e35abaff3bdabf6259023a9bb8733e533ad859e3d0f1de0b2f36c1208c355c2",
            ),
        ),
        "29ed3989dd91a7860005c225a6406e74522e6b574aaac22d38baef980238bbab",
        source_count=85,
    ),
    AtlasRollback(
        "; Covered stove pickup source tree ",
        "626a90e8d0d8adb81cd454cdbcd05e3f4855028f, Godot 4.6.3 Linux X11 GL Compatibility, Mesa 25.2.8 llvmpipe. "
        "Canonical regenerated, imported and runtime atlas textures and both native PNG checks matched all three reference RGBA digests. "
        "Parity receipt SHA256 c9e2d3dd0038d66b031d58cf2edecc8064e9ef4cee92f8500a214f40d8b39b5d. "
        "The atlas images, imports and cells are byte-identical to main.",
        (
            (
                "scripts/persistence/cafe_runtime_codec.gd",
                "b261dabaec7d3c4942afb34163aeb0f5025d0bf122fe5b5a3fcf45ee79be165b",
                "aeaa4a70421b5039195365011ca77c60ee331dde7de7e486b4ebd724cee6d64b",
            ),
            (
                "scripts/rendering/directional_character_art.gd",
                "748c1400196809f1e082a57608545f71947ae85d4b8168d60318f5ff80457a81",
                "f0298f9db4c5bef6d089b0e7bd60c980c5a5928d9df252b83b3c03c8c9b78877",
            ),
            (
                "scripts/rendering/illustrated_cafe.gd",
                "69d63b86aa5ea384e7520f612be9ba8b9c9b0fac731a33c05094a6f5e9a57ee6",
                "3365e44277a1ec3496f770269b74870dbc554ec0ba0ad11129d82cfaff5f2eb0",
            ),
            (
                "scripts/rendering/illustrated_furniture.gd",
                "f36b9bfcc031b9c878a1f87bb891ef3a08f9b0dd784bff2105d4ecdfccde6bf8",
                "ef165839273899ed7f9d06160f6343ff4925ae08e1c3950e0bb43f4dd48567ad",
            ),
        ),
        "fb8a00035dd3e2a1bd132be7651bec25c7af6d5b32714d78a9f10ae6d4527180",
        source_count=85,
    ),
    AtlasRollback(
        "; Gameplay closeout source tree ",
        "3baae62445ef4a1a7b341bbf6bee9fde300e0772, Godot 4.6.3 Linux X11 GL Compatibility, Mesa 25.2.8 llvmpipe. "
        "Canonical regenerated, imported and runtime atlas textures and both native PNG checks matched all three reference RGBA digests. "
        "Parity receipt SHA256 1e316d94be5bf051a41c74589c323ea534c12853d083c1b52d18bdc9bedc31a1. "
        "Only the three changed source hashes advance.",
        (
            (
                "scripts/rendering/directional_character_art.gd",
                "f0298f9db4c5bef6d089b0e7bd60c980c5a5928d9df252b83b3c03c8c9b78877",
                "7745358e006d531726a90d25ea43b52586d46949200dd5d47dd4f8caf21b4572",
            ),
            (
                "scripts/rendering/illustrated_cafe.gd",
                "3365e44277a1ec3496f770269b74870dbc554ec0ba0ad11129d82cfaff5f2eb0",
                "4fc0f0308b630f4939318d540a9af343fb56f218afb5c92832f96c07d3e9e39c",
            ),
            (
                "scripts/rendering/illustrated_motion.gd",
                "c009ca963de0f9fe95debd1cb40c51f556ff4c7dfd268011a8b7e17a4598a683",
                "5da17e8aef3491d9470c49d42f4d3df5cd9c2d23e5f5dbb393b89e9c839df6ab",
            ),
        ),
        "c3216df0270363770005979954b49222d712b7871cbe028f34ad568e3241584e",
        source_count=85,
    ),
    AtlasRollback(
        "; PERF03 Web indexed floor strokes original-three ",
        "canonical Linux X11 Mesa 25.2.8 LLVM 20.1.2 llvmpipe, official Godot 4.6.3, source "
        "4f0b67b97a60826ca5426b5fca2f7a07405411da/tree 05da94421769c598c991577601d352d10b0fcdc9, "
        "parity receipt SHA256 84f1a8a48668d042a461221e0cc8d3f3698749c68b2ba8b091774a8e1b6e8e8e, "
        "independent 9-image RGBA receipt SHA256 "
        "2e79802d4e60986fc99afad40ab5ddef078c50b18cd938b2994df635345ea23c. Exact source closure "
        "and original-three RGBA verified. Atlas PNG and import bytes preserved.",
        (
            (
                "scripts/rendering/illustrated_ground.gd",
                "32a906a874b1d34614a78a5225461601199516a284866942aa7dccf76f3739aa",
                "6b54b7b3cad894d9d91ad547af3275bd51eabbadbc1fcccc65286b43e82bc04a",
            ),
        ),
        "18bfe1011319893e5b69d032f258444ef79fec633f6456b81f185ce0126a551b",
        source_count=85,
    ),
    AtlasRollback(
        "; PERF03 default bubble cache allocation fix and painter insertion original-three ",
        "canonical Linux X11 Mesa 25.2.8 LLVM 20.1.2 llvmpipe, official Godot 4.6.3, source "
        "d5d1eca75bb011e3bbab6055314b572a08bb2ea6/tree 24158d04cd806c95a1551dc955b75091faf49aa6, "
        "parity receipt SHA256 b8d174b328225b10b31611ecf5a60de3ac68e0026cac5380edf7d247563830cf, "
        "independent 9-image RGBA receipt SHA256 "
        "2e79802d4e60986fc99afad40ab5ddef078c50b18cd938b2994df635345ea23c. Exact source closure "
        "and original-three RGBA verified. Atlas PNG and import bytes preserved.",
        (
            (
                "scripts/rendering/illustrated_cafe.gd",
                "4fc0f0308b630f4939318d540a9af343fb56f218afb5c92832f96c07d3e9e39c",
                "6cf622b2fb72e9016ab749aac936483444a7a2c69e6bea1a94520d7b4d7b86ee",
            ),
        ),
        "5cdcc6d2646920606330c14517d01850526a3e18cea5741aff02b27cb65d52ce",
        source_count=85,
    ),
    AtlasRollback(
        "; PERF03 default world bubbles and painter insertion original-three ",
        "canonical Linux X11 Mesa 25.2.8 LLVM 20.1.2 llvmpipe, official Godot 4.6.3, source "
        "261db754fe40c88bdef5134c3e3ebccc85db6311/tree b0813a6e3b213bb11d2d33b8f57dc6b2bdb901f5, "
        "parity receipt SHA256 5ed68c74e51703ace1d91bf19794af33d2c534f44946e1d8f79977475d7b25b9, "
        "independent 9-image RGBA receipt SHA256 "
        "2e79802d4e60986fc99afad40ab5ddef078c50b18cd938b2994df635345ea23c. Exact source closure "
        "and original-three RGBA verified. Atlas PNG and import bytes preserved.",
        (
            (
                "scripts/rendering/illustrated_cafe.gd",
                "6cf622b2fb72e9016ab749aac936483444a7a2c69e6bea1a94520d7b4d7b86ee",
                "f055c7aab048137f7e92a4ed73b97d5c7ae3cf2c67a6b68e947618e78cc0e22b",
            ),
        ),
        "faf545583c523baf7413fc2ed27fd65038319a851f544bb84f751a966387fc93",
        source_count=85,
    ),
    AtlasRollback(
        "; Native painter slot and contact clock comment qualification ",
        "source f049e64064dbdb6c6b81d9851207fb549eb2d596 / tree "
        "330ba0a5fab91f109d39922fc57e2fe8ce1f6d43; verified Godot 4.6.3 Linux X11 canonical "
        "original-three RGBA; Actions run 47960382825; exact parity receipt SHA256 "
        "b2822d823e84b7af336fe74b27706e1d887665c39beb46179685650459625df2; Illustrator SHA256 "
        "f055c7aab048137f7e92a4ed73b97d5c7ae3cf2c67a6b68e947618e78cc0e22b; native draw node "
        "SHA256 6727545d112a12d9516e4b7ac1d6038f501efdb4da0d0c97de255db1bc0d5eff",
        (
            (
                "scripts/rendering/cafe_native_draw_node.gd",
                "6727545d112a12d9516e4b7ac1d6038f501efdb4da0d0c97de255db1bc0d5eff",
                "485c298089fb735ccad3e99af0980b19eb4d44b5e434b1f1dc2c1a7c6baa60a3",
            ),
            (
                "scripts/rendering/illustrated_cafe.gd",
                "f055c7aab048137f7e92a4ed73b97d5c7ae3cf2c67a6b68e947618e78cc0e22b",
                "47b5d694faffb2a87fd859db0103c50b4f4c397625a787858e905dbdd378c53d",
            ),
        ),
        "ca97073ba5948a49efd14ddd5163379e1ec94f2632a2b79bcc3cc9ad741af450",
        source_count=85,
    ),
    AtlasRollback(
        "; Native meal sort and walking shoe qualification ",
        "source 229272943aa5a9e333dbbcc7a7513cdba554ab25 / tree "
        "4e1360ba3d0d8ead84fb24f7e12600f675bf02cd; verified Godot 4.6.3 Linux X11 canonical "
        "original-three RGBA; Actions run 47951471453; exact parity receipt SHA256 "
        "c90b7e7a2746556de4b6ea139a27b505e06b2ad8b6246e49c065387fd9a98663; Illustrator SHA256 "
        "47b5d694faffb2a87fd859db0103c50b4f4c397625a787858e905dbdd378c53d; directional art "
        "SHA256 7745358e006d531726a90d25ea43b52586d46949200dd5d47dd4f8caf21b4572",
        (
            (
                "scripts/rendering/illustrated_cafe.gd",
                "47b5d694faffb2a87fd859db0103c50b4f4c397625a787858e905dbdd378c53d",
                "f54e84a9867c5121933d6032c187c2d69ae586dd0fd5ded2fe0097ce1e7f8fe2",
            ),
            (
                "scripts/rendering/directional_character_art.gd",
                "7745358e006d531726a90d25ea43b52586d46949200dd5d47dd4f8caf21b4572",
                "b2375b9f3ae3183e5441751c7640a9b2c844f150a7866b70cceddc3cb32aba29",
            ),
        ),
        "e370ff6254b535a6894b28d48ad5241b1c16f2e1896ee23f6d3e71b12d7b22a3",
        source_count=85,
    ),
    AtlasRollback(
        "; Native renderer contact trace qualification ",
        "source 2b1ddd998acd64c3e1b668e2c4e26d362bf20409 / tree "
        "d15c4f43bcfab84ec728945a0da5ba563a140af8; verified Godot 4.6.3 Linux X11 canonical "
        "original-three RGBA; Actions run 47947423088; exact parity receipt SHA256 "
        "8593ef7e89fe03e83accd067138544aedfe4f94725a9a01bc04853a65abb5856; renderer SHA256 "
        "f54e84a9867c5121933d6032c187c2d69ae586dd0fd5ded2fe0097ce1e7f8fe2",
        (
            (
                "scripts/rendering/illustrated_cafe.gd",
                "f54e84a9867c5121933d6032c187c2d69ae586dd0fd5ded2fe0097ce1e7f8fe2",
                "7e0862e995e611a06a52910fda42559232925d1e2e34b6f146fb3a935b12a405",
            ),
        ),
        "f3217292e754d04f68c4e99ec12467efc5b8ff07d85ffc252c359128f0d10e89",
    ),
    AtlasRollback(
        "; Native sweep plateau manifest compatibility ",
        "base cd995e4ce78f978a99d1702f2521ba8046a9d2f3; renderer SHA256 "
        "7e0862e995e611a06a52910fda42559232925d1e2e34b6f146fb3a935b12a405; verified Godot 4.6.3 "
        "Linux X11 canonical three RGBA; Actions run 47870625122; exact parity receipt SHA256 "
        "3ad5e5142fd661cb15741cac8326f9790a5922067c23f08c6d44c350816d153d",
        (
            (
                "scripts/rendering/illustrated_cafe.gd",
                "7e0862e995e611a06a52910fda42559232925d1e2e34b6f146fb3a935b12a405",
                "8a165583964cc9821a55b4881e1890894db83a754f43d17b0e51bd4ecac475ab",
            ),
        ),
        "e1df131d8c3d3311a0e14ef88eb314a754c7ab0cf6aa7f8b2ca103448055de30",
    ),
    AtlasRollback(
        "; Native installed wall manifest compatibility ",
        "base f6455cffc24e1674ba768fe723dcb520c01464c3; renderer SHA256 "
        "8a165583964cc9821a55b4881e1890894db83a754f43d17b0e51bd4ecac475ab; verified Godot 4.6.3 "
        "Linux X11 canonical three RGBA; Actions run 47867345692; exact parity receipt SHA256 "
        "442c58ae397dc762c3d7ebefd1826ce8bbeb197ad223cb47e24ff2ec0beca420",
        (
            (
                "scripts/rendering/illustrated_cafe.gd",
                "8a165583964cc9821a55b4881e1890894db83a754f43d17b0e51bd4ecac475ab",
                "9beae6cc21e7090d1fb32ed7b28a41e5a9bc573e99955d95704a3b8f888201da",
            ),
        ),
        "7fd45d120da13e97c54e6373b21f0edc94bb630ead52628e228f8d7a26db518f",
    ),
    AtlasRollback(
        "; Native stove heat lookup compatibility ",
        "base f1599f42e1d211389db3382e1f2c53e0e6df4ee3; renderer SHA256 "
        "9beae6cc21e7090d1fb32ed7b28a41e5a9bc573e99955d95704a3b8f888201da; verified Godot 4.6.3 "
        "Linux X11 canonical three RGBA; Actions run 47865413509; exact parity receipt SHA256 "
        "9501548d4a7b861993a9aa4b548b8e1db8e764aaeb0f3462c332ab40ba745132",
        (
            (
                "scripts/rendering/illustrated_cafe.gd",
                "9beae6cc21e7090d1fb32ed7b28a41e5a9bc573e99955d95704a3b8f888201da",
                "d406e3a7c5e1ae91ad22150fc4558c6ab366a47aa482132979b167d6322ae240",
            ),
        ),
        "5c35c7ad022801dc66c84b8cdd4440cd75195a1f72a1df20981c1d453ad031cf",
    ),
    AtlasRollback(
        "; Native seated guest visual-clock compatibility ",
        (
            "source b56a41a9337a00da747172c9c2eba16c46b4d517",
            "47862312001/job146779362368",
            "ca6a717054eb7ae94b0edb33bedeaee72585bff8078993eb52d13f8426b1cd9b",
        ),
        (
            (
                "scripts/rendering/illustrated_cafe.gd",
                "d406e3a7c5e1ae91ad22150fc4558c6ab366a47aa482132979b167d6322ae240",
                "3fadb231b03ea5a0a7b00c7cde724fba7678a52799ab1b09eb6b989e10f4823c",
            ),
        ),
        "4cb683d9372a2f2b3697fc2086d6f43380ad66b5ef33f53bb1c25787ff95df3a",
    ),
    AtlasRollback(
        "; PR416 authored street tree qualification ",
        (
            "https://github.com/yiyousiow000814/little-leaf/actions/runs/47775066310",
            "26cb5d53689d9b96dc6915705f74bd8de52bed72",
        ),
        (
            (
                "scripts/rendering/illustrated_cafe.gd",
                "3fadb231b03ea5a0a7b00c7cde724fba7678a52799ab1b09eb6b989e10f4823c",
                "ab7f4942e446c1e0d4116635d8aa5329b2ae82ff5ec6bd0cc99db2c86ee1926b",
            ),
            (
                "scripts/world/exterior_environment.gd",
                "d7bac9e219156aa5fc4576d35b5d9a717cd9c4a8536abed27f0fff81e256627a",
                "e473850fdc256b277180ab6f234f08674e8976f5662c693a22220edba28dcd74",
            ),
        ),
        "ed101c2b61ceab0b2b9fc94461afb96918fde93a726a1f9ad74854b7b508151e",
    ),
)
