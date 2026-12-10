"""Immutable, reviewed Storage Atlas qualification suffixes (newest first).

Use a new first row only when a reviewed canonical replay changes the current
manifest through a known suffix and replacement of existing producer hashes.
The reviewer binds the exact source/tree and pixel-proof receipt to that row and
pins the previously accepted manifest digest. New producer-set operations need
an explicit guarded review. A reviewed addition records None as its prior digest.

The verifier can only reverse the reviewed chain. It never derives new pins from
the live manifest or treats a well-formed, unrecorded suffix as a receipt.
"""
from typing import NamedTuple


CURRENT_ATLAS_MANIFEST_SHA = "360e51f3a5958674a624bdf66b24f413d15dd4f01ce0588560139b361c2b324c"

class AtlasRollback(NamedTuple):
    marker: str
    accepted_suffix: str | tuple[str, ...]
    sources: tuple[tuple[str, str, str | None], ...]
    prior_manifest_sha256: str
    source_count: int | None = None


ATLAS_ROLLBACKS: tuple[AtlasRollback, ...] = (
    AtlasRollback(
        "; PERF10 packed painter initialization original-three ",
        "canonical Linux X11 Mesa 25.0.7 llvmpipe, official Godot 4.6.3, source "
        "352c83b2a169929cfa57725ae8cd4c6c77eeb08a/tree 398bc379bbe96d34a0e6a23cdd3f5aaae891a8d8, "
        "parity receipt SHA256 a81a8135c45690f39657a9a25c915b6ba2e4dd3e29a5405c9a3f00e83160d3e7, "
        "independent 9-image RGBA receipt SHA256 991f255fbb75a04d23e5554939decef90e5286b8354aaa28e224265eaa172262. "
        "Exact source closure and original-three RGBA verified. Atlas PNG and import bytes preserved.",
        (
            (
                "scripts/rendering/illustrated_cafe.gd",
                "1ba010743c8a36a999e8d76ed9e4a011a32bc41429e90184de7bc1794fca2de8",
                "f1ea6c8328796693e6c90fc9f501b8268875d8bcb0d356b3bbfa535fa42b0172",
            ),
        ),
        "324c96aa2bf8f6c6844ac77fea8da7fea608e0ca38a4e9603681f810d6b4af14",
        source_count=87,
    ),
    AtlasRollback(
        "; PERF03 packed renderer main synchronization original-three ",
        "canonical Linux X11 Mesa 25.2.8 LLVM 20.1.2 llvmpipe, official Godot 4.6.3, source "
        "01fb48342595e1a918e6114b5704f2338a2731de/tree 1a545d44da2f8fb4e52095512ea3f3a845f55e41, "
        "parity receipt SHA256 d03ee0d54ed679ded701fb3e8abd8f3029aae95b421f80326740496a2c96bcd5, "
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
        "03239f93b73186477f4a5dd049781b3654bb9b2e1a7eb1558eaec3a69271a289",
        source_count=87,
    ),
    AtlasRollback(
        "; PERF03 shared stance clearance and packed sweep reuse original-three ",
        "canonical Linux X11 Mesa 25.2.8 LLVM 20.1.2 llvmpipe, official Godot 4.6.3, source "
        "bb408dd47337e415c2ed236ae5755e9b1eb147a5/tree 28167355ccc471698e21bb9fc690babd00741484, "
        "parity receipt SHA256 3f2b80420bfe0b6739c29037b01caf159541f319f94c8326289134d6eddc3813, "
        "independent 9-image RGBA receipt SHA256 "
        "2e79802d4e60986fc99afad40ab5ddef078c50b18cd938b2994df635345ea23c. Exact source closure "
        "and original-three RGBA verified. Atlas PNG and import bytes preserved.",
        (
            (
                "scripts/rendering/cafe_packed_actor_target.gd",
                "5c7235416556959ab43bc8e769bb3fe31a4f425fe41eecd4066ecfd4061161d7",
                "bdabb6579ac21c1b2d3acc56948c4d5210c9d14b0e46d07ef68a626cebac705a",
            ),
            (
                "scripts/rendering/illustrated_cafe.gd",
                "f1ea6c8328796693e6c90fc9f501b8268875d8bcb0d356b3bbfa535fa42b0172",
                "e9c53ea750f211ab497411334ccd51aa4e47c6da4c26d1f646e93987ca327db1",
            ),
            (
                "scripts/rendering/shared_work_stance.gd",
                "628bb8977df1c79bfe7d659153444ab3cbd34c992c3d068e3d9f9e54c6da8354",
                "8e35abaff3bdabf6259023a9bb8733e533ad859e3d0f1de0b2f36c1208c355c2",
            ),
        ),
        "2ae181c9db7cb9a9fe30f32d007efe7ac15ad78a85daa446f1571510d6c7b39e",
        source_count=87,
    ),
    AtlasRollback(
        "; PERF03 zoom refill throughput original-three ",
        "canonical Linux X11 Mesa 25.2.8 LLVM 20.1.2 llvmpipe, official Godot 4.6.3, source "
        "3dd24fd1b3000f77a79ca6b6c6058e712615e0ea/tree 97a1b49855d7fad8cb37650a79d11270caec7b10, "
        "parity receipt SHA256 247669ddbcde145f618f55eedec841100d8cbc384c4053de1d46c578f0d910b4, "
        "independent 9-image RGBA receipt SHA256 "
        "2e79802d4e60986fc99afad40ab5ddef078c50b18cd938b2994df635345ea23c. Exact source closure "
        "and original-three RGBA verified. Atlas PNG and import bytes preserved.",
        (
            (
                "scripts/rendering/cafe_packed_actor_target.gd",
                "bdabb6579ac21c1b2d3acc56948c4d5210c9d14b0e46d07ef68a626cebac705a",
                "0fbf874635f66b68c99282e5379d1d514f94ff8179b631c11af775ed8cc1fb31",
            ),
        ),
        "befb4c1e2ce72078668cf0606f1d2b34ca0668e0ea96623a1f3aae03f9e2032d",
        source_count=87,
    ),
    AtlasRollback(
        "; PERF03 numeric trash disposal, CPU ellipse compilation and bounded zoom reuse original-three ",
        "canonical Linux X11 Mesa 25.2.8 LLVM 20.1.2 llvmpipe, official Godot 4.6.3, source "
        "cc7f72ab8382f339be65783401a4a4465f42b6e2/tree 79001c51a27696a4158439050102154eaad7e8a0, "
        "parity receipt SHA256 444f239b7dc030e2d9160c9c1796f9f362bfa25dcaa0361507db1468e49457ce, "
        "independent 9-image RGBA receipt SHA256 "
        "2e79802d4e60986fc99afad40ab5ddef078c50b18cd938b2994df635345ea23c. Exact source closure "
        "and original-three RGBA verified. Atlas PNG and import bytes preserved.",
        (
            (
                "scripts/rendering/cafe_ellipse_geometry.gd",
                "d2f4851158a0f1bfaed15da7eb840300b1df12863ea44c169fcb3143a44cc38e",
                "d65626de73564a09a743307bc4a8f4137aa803390fb76e935428db3a003c62ca",
            ),
            (
                "scripts/rendering/cafe_packed_actor_target.gd",
                "0fbf874635f66b68c99282e5379d1d514f94ff8179b631c11af775ed8cc1fb31",
                "162c18581ec4baccc3d930162ee1d77134be5456c241def418ed4fff5c97b61c",
            ),
            (
                "scripts/rendering/illustrated_cafe.gd",
                "e9c53ea750f211ab497411334ccd51aa4e47c6da4c26d1f646e93987ca327db1",
                "3891d0d6278be8fb8a7aba5668904459e067cabde74a66212cb5b647dd481c1c",
            ),
            (
                "shaders/packed_actor_pose.gdshader",
                "f632aef95a704ba4a1b76894543cbaaeec33d78fe02ae6d99276914f03661408",
                "30c3fffff8f2c3a7b165941e50e2a38ad63ea76b09a8be128b4c4256928078da",
            ),
        ),
        "8ea9ff7f4206ab6d2724663825d661d2a50b8e47d32c029a56e503db19b41f7a",
        source_count=87,
    ),
    AtlasRollback(
        "; PERF03 packed fallback pool expiry and bubble allocations original-three ",
        "canonical Linux X11 Mesa 25.2.8 LLVM 20.1.2 llvmpipe, official Godot 4.6.3, source "
        "7177d3c1dd5fc03255e1ba126b4a0cff6b76b239/tree 35ad04e4cb225fac4b4f24e32f2975b4cedad978, "
        "parity receipt SHA256 af30dceb8439623ba0a73084b38afa88bc2f577b038615a48fdff6a70646f05e, "
        "independent 9-image RGBA receipt SHA256 "
        "2e79802d4e60986fc99afad40ab5ddef078c50b18cd938b2994df635345ea23c. Exact source closure "
        "and original-three RGBA verified. Atlas PNG and import bytes preserved.",
        (
            (
                "scripts/rendering/cafe_character_pick_geometry.gd",
                "180ae09a83e8ca470de99348a97fb16f869d546dec3167c417828734a8faead7",
                "4dee5fdaaf6145f02fc0154d5997b791441aa390d0bd548cec80b5fbfe286bf3",
            ),
            (
                "scripts/rendering/cafe_packed_actor_target.gd",
                "162c18581ec4baccc3d930162ee1d77134be5456c241def418ed4fff5c97b61c",
                None,
            ),
            (
                "scripts/rendering/directional_character_art.gd",
                "e3276b3d8e5127b6fc51bc0a9821d3c969705303d0a6576f1aca1e72471a369f",
                "7745358e006d531726a90d25ea43b52586d46949200dd5d47dd4f8caf21b4572",
            ),
            (
                "scripts/rendering/illustrated_cafe.gd",
                "3891d0d6278be8fb8a7aba5668904459e067cabde74a66212cb5b647dd481c1c",
                "4fc0f0308b630f4939318d540a9af343fb56f218afb5c92832f96c07d3e9e39c",
            ),
            (
                "scripts/rendering/illustrated_motion.gd",
                "33cd9f419f7e53ddbf5270fafb09bbe50db919c7b2e9466978a7423817dda36f",
                "5da17e8aef3491d9470c49d42f4d3df5cd9c2d23e5f5dbb393b89e9c839df6ab",
            ),
            (
                "shaders/packed_actor_pose.gdshader",
                "30c3fffff8f2c3a7b165941e50e2a38ad63ea76b09a8be128b4c4256928078da",
                None,
            ),
        ),
        "18bfe1011319893e5b69d032f258444ef79fec633f6456b81f185ce0126a551b",
        source_count=87,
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
