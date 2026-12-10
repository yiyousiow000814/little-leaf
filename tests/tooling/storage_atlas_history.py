"""Immutable, reviewed Storage Atlas qualification suffixes (newest first).

Use a new first row only when a reviewed canonical replay changes the current
manifest through a known suffix and exact, reviewed producer-hash changes.
The reviewer binds the exact source/tree and pixel-proof receipt to that row and
pins the previously accepted manifest digest. A reviewed addition has no
previous hash and is removed before checking that exact predecessor.

The verifier can only reverse the reviewed chain. It never derives new pins from
the live manifest or treats a well-formed, unrecorded suffix as a receipt.
"""
from typing import NamedTuple


class AtlasRollback(NamedTuple):
    marker: str
    accepted_suffix: str | tuple[str, ...]
    sources: tuple[tuple[str, str, str | None], ...]
    prior_manifest_sha256: str
    source_count: int | None = None


CURRENT_ATLAS_MANIFEST_SHA = "4ea51bcc6167d9fb228a92cc22db6c12dee427156e5b71b7eea3dce9212baf14"

ATLAS_ROLLBACKS: tuple[AtlasRollback, ...] = (
    AtlasRollback(
        "; PERF03 world bubbles, painter insertion and packed picking original-three ",
        "canonical Linux X11 Mesa 25.2.8 LLVM 20.1.2 llvmpipe, official Godot 4.6.3, source "
        "700fcf4924ecfb696a47c5458b650e0c4dd63845/tree 907be22250c8175f7a80c3508857efd0845ae2e7, "
        "parity receipt SHA256 558759e47d6585794563da9136332e0004ac1c36c82bd59f4c2e693561c4994c, "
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
                "7fa0709b9d54e2ec377976844ebbca3664083473a78f01f5af75bba3a8f84dba",
            ),
            (
                "scripts/rendering/illustrated_cafe.gd",
                "41f8ab574dc24ec63af2fb6716789137a59da6a193e37678fa284d620d92bd24",
                "b1b1be94716f03926f39ab7b0c5adb495f75f10fd0fada3192dc48c19d624296",
            ),
        ),
        "34f6760eb74423e8cf933512cc5a6702ff9e3d4f3c1d08981bb1895e0df768e5",
        source_count=87,
    ),
    AtlasRollback(
        "; PERF03 seated actor pose and zoom original-three ",
        "canonical Linux X11 Mesa 25.2.8 LLVM 20.1.2 llvmpipe, official Godot 4.6.3, source "
        "34d836e61c8e43b6ffda031d4a0b4b65a918aa4f/tree af7247bc34dc341693b4f2e092c9168482f787a6, "
        "parity receipt SHA256 83318417e3b55448b5ee10f93c2adfe791d20945f1038d6a808d4ddef1a2fce8, "
        "independent 9-image RGBA receipt SHA256 "
        "2e79802d4e60986fc99afad40ab5ddef078c50b18cd938b2994df635345ea23c. Exact source closure "
        "and original-three RGBA verified. Atlas PNG and import bytes preserved.",
        (
            (
                "scripts/rendering/cafe_packed_actor_target.gd",
                "7fa0709b9d54e2ec377976844ebbca3664083473a78f01f5af75bba3a8f84dba",
                "da50302076b3ebd59f16af1fcaafa7e3744369ec0d212cf00ac6de5ebf824484",
            ),
            (
                "scripts/rendering/illustrated_cafe.gd",
                "b1b1be94716f03926f39ab7b0c5adb495f75f10fd0fada3192dc48c19d624296",
                "e45d5317e834128f069179def0aed3f112b60d9b6de8a18f6938c2285d79c42f",
            ),
        ),
        "6f1f2dfca0b79a8de54cfa10de99290f930f4da86ed768f5bc87e2ffbd599733",
        source_count=87,
    ),
    AtlasRollback(
        "; PERF03 shared actor templates original-three ",
        "canonical Linux X11 Mesa 25.2.8 LLVM 20.1.2 llvmpipe, official Godot 4.6.3, source "
        "b00fa4057aa70634f8dc5fcb7c5c83f739a68abc/tree e83a2eb151151378025cb22dbecf7c75a368c047, "
        "parity receipt SHA256 d45468409479ab93f8075d5336d479362f7ccbf7642d10ca77ae0754a201e669, "
        "independent 9-image RGBA receipt SHA256 "
        "2e79802d4e60986fc99afad40ab5ddef078c50b18cd938b2994df635345ea23c. Exact source closure "
        "and original-three RGBA verified. Atlas PNG and import bytes preserved.",
        (
            (
                "scripts/rendering/cafe_packed_actor_target.gd",
                "da50302076b3ebd59f16af1fcaafa7e3744369ec0d212cf00ac6de5ebf824484",
                "4bc673e0c6e09b912a48ee1fc74a6c7784f7e19b926f57190d8576e616606198",
            ),
            (
                "scripts/rendering/illustrated_motion.gd",
                "33cd9f419f7e53ddbf5270fafb09bbe50db919c7b2e9466978a7423817dda36f",
                "58c5758bb5ee560e6e755bdd60b6af70458c014f93aa43b7bb0c48f4f7606b25",
            ),
            (
                "shaders/packed_actor_pose.gdshader",
                "30c3fffff8f2c3a7b165941e50e2a38ad63ea76b09a8be128b4c4256928078da",
                "4fccdbcacf7af40496f8514b1360f2348ddbaaad55377d16992e4e37c6cdca20",
            ),
        ),
        "0cf955dc8fb719287df70c2c91a4da72f59386d9777faaecc8705921a70c55a9",
        source_count=87,
    ),
    AtlasRollback(
        "; PERF03 direct live motion original-three ",
        "canonical Linux X11 Mesa 25.2.8 LLVM 20.1.2 llvmpipe, official Godot 4.6.3, source "
        "7f9d5690e0f9b9c9c9063418b12b4050529a28a5/tree b3cc477b0f0336150c59196e12e70578153e53bd, "
        "parity receipt SHA256 c511b8908d056bdd2ea389faa3e4f046c231eb002681c7e172ef8136faf084bf, "
        "independent 9-image RGBA receipt SHA256 "
        "2e79802d4e60986fc99afad40ab5ddef078c50b18cd938b2994df635345ea23c. Exact source closure "
        "and original-three RGBA verified. Atlas PNG and import bytes preserved.",
        (
            (
                "scripts/rendering/cafe_packed_actor_target.gd",
                "4bc673e0c6e09b912a48ee1fc74a6c7784f7e19b926f57190d8576e616606198",
                "cd6edb25a854a50412be7f8d13087b37ffacff3c14489181f8f8c6b22c98cdb1",
            ),
            (
                "scripts/rendering/directional_character_art.gd",
                "e3276b3d8e5127b6fc51bc0a9821d3c969705303d0a6576f1aca1e72471a369f",
                "33058194b39744fab9b97edb79347a0afe7a99cd75e3272b871eff7c3edad5ad",
            ),
            (
                "scripts/rendering/illustrated_cafe.gd",
                "e45d5317e834128f069179def0aed3f112b60d9b6de8a18f6938c2285d79c42f",
                "32f5c85a6f91711aebcb146ccb651698f5ec9d544ccd3dc485ce4f37bd11dabe",
            ),
            (
                "scripts/rendering/illustrated_motion.gd",
                "58c5758bb5ee560e6e755bdd60b6af70458c014f93aa43b7bb0c48f4f7606b25",
                "8afacb0469ae47c1bc159eb3a799941fa188241ccb6bfb591e8fc691d6ef3990",
            ),
        ),
        "984ed2412f0b5eb20c899dcfb8d75a5062c133ffd219c4afa26f74995421cd54",
        source_count=87,
    ),
    AtlasRollback(
        "; PERF03 original-three canonical Linux X11 ",
        "Mesa 25.2.8 LLVM 20.1.2 llvmpipe, official Godot 4.6.3, source "
        "b3fcfc9b5ef39472173c166cff12d3b3935cc40b/tree aa3d55fcc3eb01fafe987d520715925046eb4600, "
        "parity receipt SHA256 6c69f7f00dc50e0d73068744f299128df9399b23b291ef80b1f0d0a6dd721ca5, "
        "independent 9-image RGBA receipt SHA256 "
        "2e79802d4e60986fc99afad40ab5ddef078c50b18cd938b2994df635345ea23c. The archive matches the "
        "producer closure byte for byte. Procedural, retained imports, runtime READY, saved and "
        "original PNG RGBA match the original three references. PNG and import bytes preserved.",
        (
            (
                "scripts/rendering/cafe_packed_actor_target.gd",
                "cd6edb25a854a50412be7f8d13087b37ffacff3c14489181f8f8c6b22c98cdb1",
                None,
            ),
            (
                "scripts/rendering/directional_character_art.gd",
                "33058194b39744fab9b97edb79347a0afe7a99cd75e3272b871eff7c3edad5ad",
                "7745358e006d531726a90d25ea43b52586d46949200dd5d47dd4f8caf21b4572",
            ),
            (
                "scripts/rendering/illustrated_cafe.gd",
                "32f5c85a6f91711aebcb146ccb651698f5ec9d544ccd3dc485ce4f37bd11dabe",
                "f055c7aab048137f7e92a4ed73b97d5c7ae3cf2c67a6b68e947618e78cc0e22b",
            ),
            (
                "scripts/rendering/illustrated_motion.gd",
                "8afacb0469ae47c1bc159eb3a799941fa188241ccb6bfb591e8fc691d6ef3990",
                "5da17e8aef3491d9470c49d42f4d3df5cd9c2d23e5f5dbb393b89e9c839df6ab",
            ),
            (
                "shaders/packed_actor_pose.gdshader",
                "4fccdbcacf7af40496f8514b1360f2348ddbaaad55377d16992e4e37c6cdca20",
                None,
            ),
        ),
        "faf545583c523baf7413fc2ed27fd65038319a851f544bb84f751a966387fc93",
        source_count=87,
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
