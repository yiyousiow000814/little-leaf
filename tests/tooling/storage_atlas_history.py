"""Immutable, reviewed Storage Atlas qualification suffixes (newest first).

Use a new first row only when a reviewed canonical replay changes the current
manifest through a known suffix and replacement of existing producer hashes.
The reviewer binds the exact source/tree and pixel-proof receipt to that row and
pins the previously accepted manifest digest. New producer-set operations need
an explicit guarded review, not an approximation with these replacement rows.

The verifier can only reverse the reviewed chain. It never derives new pins from
the live manifest or treats a well-formed, unrecorded suffix as a receipt.
"""
from typing import NamedTuple


CURRENT_ATLAS_MANIFEST_SHA = "4c35b5309d3c277c99cb521ffb953b2cf75425058a79dffad304d541e58c1891"

class AtlasRollback(NamedTuple):
    marker: str
    accepted_suffix: str | tuple[str, ...]
    sources: tuple[tuple[str, str, str], ...]
    prior_manifest_sha256: str
    source_count: int | None = None


ATLAS_ROLLBACKS: tuple[AtlasRollback, ...] = (
    AtlasRollback(
        "; human art capability trial original-three ",
        "canonical Linux X11 Mesa 25.2.8 LLVM 20.1.2 llvmpipe, official Godot 4.6.3, source "
        "a74e009b4356df8b317c958666d848211215f7b9/tree f55005800855e94f74a2e1647feb72831f27079e, "
        "parity receipt SHA256 c48d5df0b89435a6f1f8fb7e795486d6f1478fa12f4604cf8c6a5db713914279, "
        "independent 9-image RGBA receipt SHA256 "
        "2e79802d4e60986fc99afad40ab5ddef078c50b18cd938b2994df635345ea23c. Exact source closure "
        "and original-three RGBA verified. Atlas PNG and import bytes preserved.",
        (
            (
                "scripts/rendering/directional_character_art.gd",
                "2a16a29557479771f948fd5e5f51491ddc06ce8ff98e6f0e1d95b5a5f65bf0f3",
                "8a03dfb7cc398850d506dd946e8ee215d2cd06e905c1f2789ecdb9a2eb7b949d",
            ),
            (
                "scripts/rendering/illustrated_cafe.gd",
                "a9dda24d8549f5273f860dd40444540bee0dd7c426f7632adbbdd9283dc5b3aa",
                "858059a6d8da26e16eca936c837007233a50a3af0a65c2361cf032babd0180e8",
            ),
        ),
        "d33fafa96ca930f9a20f46448e047bf9de2d252751ed31f5c9dab588e19d6763",
        source_count=85,
    ),
    AtlasRollback(
        "; calibrated illustrated cafe original-three ",
        "canonical Linux X11 Mesa 25.2.8 LLVM 20.1.2 llvmpipe, official Godot 4.6.3, source "
        "c0d2dc5dba7455f90273d4054cf2b42433860cb8/tree 418590ed7344cbaa5e37331c6d3bf9eb21f3c54b, "
        "parity receipt SHA256 57410fafaeb076b77e1fc62c3bba96662014e8019f60d499adc6918b67509cd3, "
        "independent 9-image RGBA receipt SHA256 "
        "2e79802d4e60986fc99afad40ab5ddef078c50b18cd938b2994df635345ea23c. Exact source closure "
        "and original-three RGBA verified. Atlas PNG and import bytes preserved.",
        (
            (
                "scripts/rendering/illustrated_cafe.gd",
                "858059a6d8da26e16eca936c837007233a50a3af0a65c2361cf032babd0180e8",
                "22648db538bea3723949ab1f2d02dafbc03b8a368857e68872b4cfe286df2ad4",
            ),
            (
                "scripts/rendering/illustrated_ground.gd",
                "b69bd53b4b44fe5dc020270113f4323668c484f459738e8953f0e0658bbb85f3",
                "72abe6f3f98e3e4cf9ed0a52c99b585f7c0eda574c1976c1d8c11e5face2a6fc",
            ),
        ),
        "9f68e2dbe0d5ecc170f70918b1751d1b3cdefaba63586f383ecd39724f45920c",
        source_count=85,
    ),
    AtlasRollback(
        "; illustrated 2D cafe original-three ",
        "canonical Linux X11 Mesa 25.2.8 LLVM 20.1.2 llvmpipe, official Godot 4.6.3, source "
        "e4a7d60a0c6c73606eb3ee3f9beda1b7c73ccfee/tree f6b25996ae0a216b3b822e92b759c4d45e5cf558, "
        "parity receipt SHA256 7c6e9018a64b8c000b74bbea769b8d749fa2a494dcc4429b67257bbadace293f, "
        "independent 9-image RGBA receipt SHA256 "
        "2e79802d4e60986fc99afad40ab5ddef078c50b18cd938b2994df635345ea23c. Exact source closure "
        "and original-three RGBA verified. Atlas PNG and import bytes preserved.",
        (
            (
                "scripts/rendering/directional_character_art.gd",
                "8a03dfb7cc398850d506dd946e8ee215d2cd06e905c1f2789ecdb9a2eb7b949d",
                "3ec1f639711ed0c34588ef4fba842f2a2884d27a4c769b3241a37643ccf3c65e",
            ),
            (
                "scripts/rendering/illustrated_cafe.gd",
                "22648db538bea3723949ab1f2d02dafbc03b8a368857e68872b4cfe286df2ad4",
                "27a1f8c9f03b6cb7f83e2c7a7d6f480b10f55997449f1a2e4a6cb24241cc519d",
            ),
        ),
        "926066e710cdcdb660f6b73eedbf7ab8e99df37ef4c7ee099dfa3595f5504e25",
        source_count=85,
    ),
    AtlasRollback(
        "; professional cafe showcase original-three ",
        "canonical Linux X11 Mesa 25.2.8 LLVM 20.1.2 llvmpipe, official Godot 4.6.3, source "
        "ee1936dd2097e5c440ee39ddcae80c7545ddb343/tree 81e1ea159bbb8fe37f4cd3f3a59a88792ecb7588, "
        "parity receipt SHA256 4fbd27e30932e51d7e7aa0daa81e8721bf1ec6c26aa3038a5ac03a8ba525054a, "
        "independent 9-image RGBA receipt SHA256 "
        "2e79802d4e60986fc99afad40ab5ddef078c50b18cd938b2994df635345ea23c. Exact source closure "
        "and original-three RGBA verified. Atlas PNG and import bytes preserved.",
        (
            (
                "scripts/rendering/directional_character_art.gd",
                "3ec1f639711ed0c34588ef4fba842f2a2884d27a4c769b3241a37643ccf3c65e",
                "7745358e006d531726a90d25ea43b52586d46949200dd5d47dd4f8caf21b4572",
            ),
            (
                "scripts/rendering/illustrated_cafe.gd",
                "27a1f8c9f03b6cb7f83e2c7a7d6f480b10f55997449f1a2e4a6cb24241cc519d",
                "98be40fe7850035c829b86d354c4745bacee1ea039a2271d794a844634798e5c",
            ),
            (
                "scripts/rendering/illustrated_openings.gd",
                "d90de4bcf69601a0c2fec7b005c8b663bb05f3cb5362d2c47932da206441806d",
                "3a193cd0d0ae2809e64ee521cf892c7eee4df1fa107b02348e1e8046d75cb9c0",
            ),
        ),
        "c479d381ac5aec8af18e9ba2b0982256260c2dc474d32a84a2487fb7fe7a7601",
        source_count=85,
    ),
    AtlasRollback(
        "; single clothing layer original-three ",
        "canonical Linux X11 Mesa 25.2.8 LLVM 20.1.2 llvmpipe, official Godot 4.6.3, source "
        "6f018a380adedffc26f3e90ef3b90ae805dbe935/tree b68c98191b62afc642607f23c0ea928d3aacd012, "
        "parity receipt SHA256 13953d1fcdc07530ff22ced5fddd47a5ea3a26d4402583d428e0940395bb7c36, "
        "independent 9-image RGBA receipt SHA256 "
        "2e79802d4e60986fc99afad40ab5ddef078c50b18cd938b2994df635345ea23c. Exact source closure "
        "and original-three RGBA verified. Atlas PNG and import bytes preserved.",
        (
            (
                "scripts/rendering/illustrated_cafe.gd",
                "98be40fe7850035c829b86d354c4745bacee1ea039a2271d794a844634798e5c",
                "75b0fc083d860f33c01f4d72eda2c61086c1d242a574a765f673e78e1724ee09",
            ),
        ),
        "59c13d4a3cbfb0cf13e198cf047e3d13f0233604f52974f9af5bb43b98886c9f",
        source_count=85,
    ),
    AtlasRollback(
        "; modeled cafe review art original-three ",
        "canonical Linux X11 Mesa 25.2.8 LLVM 20.1.2 llvmpipe, official Godot 4.6.3, source "
        "7952b82194c4c84e012b485301aa98c012dd958a/tree e710145105397072d11414f931994f63aa0ae29c, "
        "parity receipt SHA256 15a48debfffc386233c06532eba0c66157f477ce4e3ed35ad346e63dcffa6ac8, "
        "independent 9-image RGBA receipt SHA256 "
        "2e79802d4e60986fc99afad40ab5ddef078c50b18cd938b2994df635345ea23c. Exact source closure "
        "and original-three RGBA verified. Atlas PNG and import bytes preserved.",
        (
            (
                "scripts/rendering/cafe_checkout_art.gd",
                "f768825366650a8e137144bc36760352f3bd53a779a85554cc3e9ec6421c88c3",
                "66d1cb9c1e236962e2f70fdb66ed9fe30f08d0a163cebf907e34557dcc31d143",
            ),
            (
                "scripts/rendering/environment_greenery.gd",
                "0085a97db64c08f09db955bfdaec1f437a6b8f5d8de58238d12135fcd2b5cd85",
                "f289e815bc2269fc37366bf85940383eec62a5f85fa2c25fc6baf5597ec69d77",
            ),
            (
                "scripts/rendering/illustrated_cafe.gd",
                "75b0fc083d860f33c01f4d72eda2c61086c1d242a574a765f673e78e1724ee09",
                "aaffed2a2a8589e1c6a961589958913fc1fc4ab6792d4ddf81c5ae7e5218e11e",
            ),
            (
                "scripts/rendering/illustrated_openings.gd",
                "3a193cd0d0ae2809e64ee521cf892c7eee4df1fa107b02348e1e8046d75cb9c0",
                "e88f106dfcaa8b12eda9440340d7c0a327c88b1027d74c8c1287584570b2ebee",
            ),
        ),
        "9e0cbe3df2a1d479ddfe756b121a6c6f9c6073eb40fb58e3414676981b867355",
        source_count=85,
    ),
    AtlasRollback(
        "; asset-based cafe art preview original-three ",
        "canonical Linux X11 Mesa 25.2.8 LLVM 20.1.2 llvmpipe, official Godot 4.6.3, source "
        "5e940262d774136b54c10f4bfaa9c99a4cf753c9/tree db434b14d1dd35242821aa30d8d1a46221546879, "
        "parity receipt SHA256 55c58b28105e95691b24e0f1a667966e8052df791e0e35ee49ac566cd7c1aff7, "
        "independent 9-image RGBA receipt SHA256 "
        "2e79802d4e60986fc99afad40ab5ddef078c50b18cd938b2994df635345ea23c. Exact source closure "
        "and original-three RGBA verified. Atlas PNG and import bytes preserved.",
        (
            (
                "scripts/rendering/cafe_background_cache.gd",
                "c52a428b9d00f9f809f41b430da299e0969c3b615ca8a5807a8762c2557ef2fb",
                "11cb8b2ff175dc354533c1ce043c53520ea062797aca7a837c168520549d14fd",
            ),
            (
                "scripts/rendering/cafe_background_native.gd",
                "29a0b586f3e85a5b93c42b0929b445cd59445bddc999de6c846b7c375f69c6e5",
                "ddfd9e41b72d48e1506f03f980fa98b3ec7f13945f1899d0ae98daae46d0d03d",
            ),
            (
                "scripts/rendering/cafe_character_pick_geometry.gd",
                "38543cc71affe0c81cbe6ecd6af637f309ecb674c4e25c1540a480d82ddcc78d",
                "4dee5fdaaf6145f02fc0154d5997b791441aa390d0bd548cec80b5fbfe286bf3",
            ),
            (
                "scripts/rendering/cafe_prebaked_atlas.gd",
                "49f2f6a2d35e374e1e7ae4ec1117d042b5efd2d1a9e2d25ad076f6d55173d681",
                "3f81a90da4349ebbc98824ede26d132256a98977581f3e3cf1dcae4a86489157",
            ),
            (
                "scripts/rendering/cafe_shape_2d.gd",
                "6374906ab62e1c03f70185773a2ca66a15663e9b614ddbd8b0da64be13edda86",
                "1a50c97cfe511b76ee9df4450670a63384064a1e3c32ea8db67d00be438967ed",
            ),
            (
                "scripts/rendering/cafe_shell_draw_cache.gd",
                "0c617a8147254d3d88016b73a0d1493702529bd08be0b571d4e3a36c44a6d08f",
                "80f881a500b93cfd77ae2a03b50fb0f69062fe6d7ef0254e3b705d56c7dcc209",
            ),
            (
                "scripts/rendering/illustrated_cafe.gd",
                "aaffed2a2a8589e1c6a961589958913fc1fc4ab6792d4ddf81c5ae7e5218e11e",
                "4fc0f0308b630f4939318d540a9af343fb56f218afb5c92832f96c07d3e9e39c",
            ),
            (
                "scripts/rendering/illustrated_ground.gd",
                "72abe6f3f98e3e4cf9ed0a52c99b585f7c0eda574c1976c1d8c11e5face2a6fc",
                "32a906a874b1d34614a78a5225461601199516a284866942aa7dccf76f3739aa",
            ),
            (
                "scripts/rendering/illustrated_openings.gd",
                "e88f106dfcaa8b12eda9440340d7c0a327c88b1027d74c8c1287584570b2ebee",
                "068253f3f5ee43f419831697476f14221ffa61938e1c39b097095a85f84e3493",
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
