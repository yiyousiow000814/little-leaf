"""Discover procedural asset identities and flag unreviewed inventory sources.

The reviewed extractors bind stable names to production painters and data.
A matched producer identifies an asset; it does not establish dimensions
or prove the asset's appearance in a completed frame.
"""

from __future__ import annotations

from collections.abc import Iterable
from hashlib import sha1, sha256
from pathlib import Path
import re

REVIEWED_REVISION = "eacde0f2fb242596bb4504211215120eeb320b35"
RENDERING = "game/scripts/rendering/"
WORLD = "game/scripts/world/"
GAMEPLAY = "game/scripts/gameplay/"
REVIEWED_DIRS = (RENDERING, WORLD, GAMEPLAY)

VIEW = RENDERING + "illustrated_cafe.gd"
FURNITURE = RENDERING + "illustrated_furniture.gd"
COOKING = RENDERING + "cooking_tool_pose.gd"
DINING = RENDERING + "dining_pose.gd"
ACTOR = RENDERING + "directional_character_art.gd"
TABLET = RENDERING + "waiter_tablet_art.gd"
SINK = RENDERING + "cafe_sink_wash_art.gd"
FLOOR = RENDERING + "cafe_floor_geometry.gd"
FLOOR_ART = RENDERING + "floor_mess_art.gd"
OPENINGS = RENDERING + "illustrated_openings.gd"
GREENERY = RENDERING + "environment_greenery.gd"
SHELTER = RENDERING + "bus_stop_shelter_art.gd"
STAFF_RING = RENDERING + "staff_ground_ring.gd"
COIN = RENDERING + "cafe_coin_mesh_renderer.gd"
NEIGHBORHOOD = WORLD + "exterior_environment.gd"
TRAFFIC = WORLD + "ambient_road_traffic.gd"
START = GAMEPLAY + "cafe_starter_preset.gd"
GROUND = RENDERING + "illustrated_ground.gd"
MOVING = RENDERING + "moving_art_atlas.gd"

REVIEWED_PATH_FINGERPRINT = '4f8c3b0186d4ce7c3cb465033f26b973a6b390fc488b4c1e39b55d23c1ccaab7'
REVIEWED_BLOBS = {
    RENDERING + "asset_cafe.gd": "5bd9b2a0ada7ebfd59ef64048306fc089e64616d",
    RENDERING + "asset_steam.gd": "3515cc26bec37c2b93fafd6f3b51dd0d29010196",
    RENDERING + "asset_exterior.gd": "bcf226d01692d757e48cc9e47bdf0322f46f672c",

    RENDERING + "asset_frames.gd": "a4a3511c44d73291db54c7efb6bc0b25d534458a",
    RENDERING + "atlas_sprite.gd": "eaf437341e7dfae1b961f11ea943866d9c49c856",
    RENDERING + "asset_stove.gd": "70cff956aa4604636685bd7a2662945d571a1f86",
    RENDERING + "asset_terrain.gd": "36167e8ebb296d96f8235f65b7bf9499e3ee7d38",
    OPENINGS: "7cb24103abb21a0d2d0ec7118f28fd98691d6dbd",
    "game/scripts/rendering/illustrated_cafe.gd": "5723626e0569cc7ba60353d3952c8776a2e5c6c9",
    "game/scripts/rendering/illustrated_furniture.gd": "e87bf6043523b5efb95cb0cef55a7e2367b57701",
    "game/scripts/rendering/cooking_tool_pose.gd": "3745148b5c9b11952007a44976e0ed0507ea7a84",
    "game/scripts/rendering/dining_pose.gd": "4ff74cc074b07799e9491cc6e49da2f34bdd8b51",
    "game/scripts/rendering/directional_character_art.gd": "811fbfb9532b7960e4eb6da400bb3f51f6d2006d",
    "game/scripts/rendering/waiter_tablet_art.gd": "aa123dbeb920c2742d6835ffce256a9e6dd18d14",
    "game/scripts/rendering/cafe_sink_wash_art.gd": "eff9d8726fdd4f6f3cdd1465f287e0c8099d361b",
    "game/scripts/rendering/cafe_floor_geometry.gd": "289ba9667563a440e5f0fb37d9efa1e2030d243c",
    "game/scripts/rendering/floor_mess_art.gd": "0e415dcb020e28f58c82ff69f8745f86e8a139e6",
    "game/scripts/rendering/environment_greenery.gd": "f3858d2357a331a273ed8044a5a0aa2d93fc62fb",
    "game/scripts/rendering/bus_stop_shelter_art.gd": "9b57c57a154b27db05d282629e594658cb82e04a",
    "game/scripts/rendering/staff_ground_ring.gd": "3116de6e2fc26c08be4841f9127afa2c966add59",
    "game/scripts/rendering/cafe_coin_mesh_renderer.gd": "e7a9536b97f84404c325e7fa9ee85b4b3d1f471c",
    "game/scripts/world/exterior_environment.gd": "65fedd3a971d7843a3ba49f90e4e367a75b6805c",
    "game/scripts/world/ambient_road_traffic.gd": "9d874dee17cd5c76f9cac9c32667c9902da4c3a0",
    "game/scripts/gameplay/cafe_starter_preset.gd": "3691f602effdc804a43161a85a117e2acfd84e6e",
    "game/scripts/rendering/illustrated_ground.gd": "20347e19b01d4b9db9949aadfe91410afbc80991",
    "game/scripts/rendering/moving_art_atlas.gd": "571531556691cc8cf49072f207d2538cd8e998d2",
}

# Reviewed together at the extension branch head. The menu contains
# service metadata only. No new species or attachment is installed in
# production. Decor aliases reuse existing solid furniture painters.
# A different painter, menu or additional file reopens review.
EXTENSION_REVISION = "c62b44a3a8bfb2617926b79cfa986ffdf00f8e44"
MENU = GAMEPLAY + "cafe_menu.gd"
EXTENSION_BLOBS = {
    # First pour, held stroke, lifted dish and asphalt overlap change
    # existing geometry only. Keep the four producer files inseparable.
    VIEW: "c8da8a59f70da8e47a7a273e64374f5d6acd8677",
    SINK: "1df6cd2195aa4428b117b0b7c70c4172902475d5",
    RENDERING + "cleaning_tool_pose.gd": "072b5b891524d2748d7e4f9a25cd175a651fbaa5",
    NEIGHBORHOOD: "f5e257664df096c65ab906cf2287a7e500a6cf8e",
    ACTOR: "78b18cc0d61cd91315ca2a03fca6095d65ab34a2",
    MENU: "ffd2ba9014ae0ce2d46836f29b32dd060b061d2a",
}


# Stable native slots change painter bookkeeping only. Keep both complete
# producer sets reviewable, including the Foundation parent in comparisons.
SLOT_REVISION = "12aab19862bd05b43cee5c47a05901cfefee37ab"
SLOT_BLOBS = EXTENSION_BLOBS | {VIEW: "7b57f766e754b318b290d9d3b694765de6808eef"}


# On the installed-art path the existing artist exposes the same frozen layers
# to both Decorate and the input-only consumer. Bind both to the slot painter.
PICK_REVISION = "523e1044145e0af25e6b3a7a6ae7d2f2f1b2685d"
RETRO_PROVIDER = RENDERING + "retro_dining.gd"
RETRO_DIR = "game/assets/furniture/retro/"
RETRO_NAMES = ["MintHD"] + [f"{part}{turn}HD" for part in ("Seat", "Back") for turn in range(4)]
RETRO_FILES = {RETRO_DIR + name + ext for name in RETRO_NAMES for ext in (".png", ".res", ".png.import")}
RETRO_MANIFEST = RETRO_DIR + "PROVENANCE.json"
DINING_HIT = GAMEPLAY + "dining_hit.gd"
STOVE = RENDERING + "asset_stove.gd"
PICK_BLOBS = SLOT_BLOBS | {
    DINING_HIT: "4d3af04165abe7cae482aa66c4dbe794d0413a13",
    STOVE: "f716e182668dc728785e23ac82264330f4ef1795",
}


RUG_PREVIEW_REVISION = "6baa4da19dc4fa11e741f57c32d94f0222a651c0"
RUG_PREVIEW_BLOBS = PICK_BLOBS | {VIEW: "0a53118a00522209f140b1d3ff58a35b75af9d82"}
CORNERTREE_REVISION = "0ad2a0dc9088d5de9b46c7bce06fadad5feb903b"
CORNERTREE_BLOBS = RUG_PREVIEW_BLOBS | {VIEW: "b10ab75cbe790995cd49b716c987ec7cfe07a5f9"}
PLANE_REVISION = "0448af7c3eaf4fa59142226cb39bd9043fb28b0d"
PLANE_BLOBS = CORNERTREE_BLOBS | {VIEW: "a96998a5854c00773e2c616ba7b710be5802192a"}
PICK_COHORTS = (PICK_BLOBS, RUG_PREVIEW_BLOBS, CORNERTREE_BLOBS, PLANE_BLOBS)

# Separate exact cabinet-only draft (no R9, stale table hand-place or Sink).
# Changing a producer or one bank invalidates the complete sibling set.
# Retained live rows and hand geometry preserve the cabinet banks. The packs
# and their bindings are unchanged from e9e056c.
WATER_CABINET_REVISION = "a9817f556ab9f24dc2d0a8fc9469cd24ac8519df"
WATER_CABINET_PROVIDER = RENDERING + "asset_plain_water.gd"
WATER_CABINET_PRESET = "game/export_presets.cfg"
WATER_CABINET_BLOBS = PLANE_BLOBS | {
    RENDERING + "asset_frames.gd": "28e214522d338d5206035d4f73c13a9d48482530",
    DINING_HIT: "b766d9c47e351ffa94dbd1f160bdace9e378a943",
    VIEW: "ebcae5f0ecaf19559f5d5a35836e42ec8f659264",
    STOVE: "a3a65a36676191791f7dc7d8bfda0e505f9b7d76",
    ACTOR: "936db4d259b78b7a76827befe2797395de6907ca",
    FURNITURE: "a4eec86e6113f2141015137bf5281464a4821ce9",
    RENDERING + "asset_cafe.gd": "ecad80d5e3af01aae99f3d7f20965c08ebc283d1",
    WATER_CABINET_PROVIDER: "3344e037b2c5b080cd3aae3c257bbbfe5bd89ae3",
    WATER_CABINET_PROVIDER + ".uid": "e361645090e53b43827ac464772c9e1f538d14a9",
    WATER_CABINET_PRESET: "7213c51f0545b4ad718b8cbe20e146c0eb017d2a",
    "game/scripts/rendering/cafe_sink_wash_art.gd": "a63c77ddc96c2daf942034a07e5c5fd04e7a312f",
    RENDERING + "basic_sink.gd": "cd46552b579ee8817eceb9889abc438b166ab095",
    RENDERING + "kitchen_hd.gd": "98e8d5a8b75177860f7c793a0925b21e83144eaa",
    RENDERING + "blink_live.gd": "e11e3c1b62ea6d00a442260bcf069813d3055bcb",
    RENDERING + "blink_rig.gd": "640ca9b5402c9bb6ac6e729e60b4cb23dcc724bf",
    RENDERING + "blink_timing.gd": "84384fab90b2702e9acd85d93e5ca5085ed1c054",
}
WATER_CABINET_PACKS = {
    "game/assets/furniture/plain_water_t0.frames": (
        0, 501248, "fc13085b00631d4ccf097bfb82ebe83115a3f40c6dc7610bed12ac73e04bebf7", "PACK_T0", "T0_DIGEST"),
    "game/assets/furniture/plain_water_t1.frames": (
        1, 550100, "27226148019872d4bb9adcb9c95f69b0a7a77457cb5c6960676634a60c949b8b", "PACK", "DIGEST"),
    "game/assets/furniture/plain_water_t2.frames": (
        2, 74044, "79eb6b300d9b30f3f45b2a168d6fd7fdaa8c620b642f4eace4492fda284747a9", "T2_PACK", "T2_DIGEST"),
    "game/assets/furniture/plain_water_t3.frames": (
        3, 465740, "42234ca08f028435c704c64c74f3af993580ab0bab5e2d87d5b971a6fbefe987", "PACK_T3", "T3_DIGEST"),
}


# Current lightweight cast and Blender bindings. Retain earlier cohorts for
# historical snapshots, but never accept a mixture of their scripts.
LIVE_REVISION = "bdd13da94b5e1e786ee4236902057317f14c0762"
CAST = RENDERING + "live_cast.gd"
RIG = RENDERING + "cast_rig.gd"
MOTION = RENDERING + "cast_motion.gd"
ATLAS = RENDERING + "furniture_static_atlas.gd"
HD = RENDERING + "kitchen_hd.gd"
LIVE_BLOBS = {
    RENDERING + "cafe_car_geometry.gd": "d5bac8a0e4174619901c3a128ff0b665bfb81581",
    RENDERING + "car_frames.gd": "54bc8b0b9419cd3401ce04180c81ce74e7cafd8d",
    # #522 uses the Willow bake, shared berth dimensions and two shelter layers.
    SHELTER: "353afdfc22470efb214aa085e8d6e93d8028cb62",
    RENDERING + "cafe_camera_landmarks.gd": "5dadcbf50ff493f51e83a087c4e757e0b307206b",
    WORLD + "bus_stop_pedestrians.gd": "3ba4f1cc15f86a65f88e37d0f9596a259bcd0ad4",
    TRAFFIC: "1378458554b00b6b0df9f15982e6cb4c92a5990b",
    STAFF_RING: "827bf1061e58f4f66aab75e151dfa8ede96c06dd",
    WATER_CABINET_PRESET: "f87d072d23c0d2993a47e567eab6c0ce48b8e325",
    MENU: "ffd2ba9014ae0ce2d46836f29b32dd060b061d2a",
    START: "0ad55818306648f568b501f67c93009636cff84c",
    DINING_HIT: "7eb735a422b5789ae020ecf3e333850bf2f4ecf5",
    RENDERING + "asset_cafe.gd": "5849fba18dc565ed293fbf7d2f8ae5869270275f",
    RENDERING + "asset_frames.gd": "c6757a76500f5532d5afe0aa4d4bc1bdd93b32aa",
    WATER_CABINET_PROVIDER: "0699a30b2718cb5321c700b50dc94dc577766218",
    RENDERING + "asset_plain_water.gd.uid": "e361645090e53b43827ac464772c9e1f538d14a9",
    STOVE: "90d757f2fc310d46aba3777c710d4cb8958c7c58",
    RENDERING + "basic_sink.gd": "cd46552b579ee8817eceb9889abc438b166ab095",
    SINK: "2dccb4c3cdef3218a80cd388e4423a6aa5c8f9e6",
    MOTION: "b5adc8fc3b5cf8b9dbbc1d883b8ff8d144f4514f",
    RIG: "98ada7ee4305f54780d40cd97d9db5262fbcc844",
    RENDERING + "cleaning_tool_pose.gd": "ab1358e16bfefd0f34004ddc5d0f3e5e6d954d38",
    COOKING: "b2d7fdfcf7da6961872f02ca6d2ad686d78ffd9f",
    DINING: "4fba42665195b9ba3212fbd030b2a86229369ca1",
    ATLAS: "9ab5e4e6a26b42c953fe38fb88b80b4601b97665",
    VIEW: "41075b58a36c99b4d5adaf2736f4b8d3322cc92c",
    FURNITURE: "1e31e9fb648c13717c805edbc00ec15c5b4b0333",
    GROUND: "d89bbc39757b5e13e977b7cbc2ca2efbaa8c5900",
    OPENINGS: "20228e8b85b5d810f52b0d535d4339cc08d3b8da",
    HD: "98e8d5a8b75177860f7c793a0925b21e83144eaa",
    CAST: "c6d0f6145eef3e6ad85e2ca42e335a3c0a318554",
    MOVING: "af13d90be2f61b57ab0f21574f6a3d4ad0c33a86",
    NEIGHBORHOOD: "2aad1b6e146c8a4aea519da64b6679766ee2bf07",
    RENDERING + "record_label.gd": "31bd01451f05cc158699d84485433a87cdc7847e",
    RENDERING + "daybook_layers.gd": "f6785a2396e0e394e69eaf9b50f74e2936b9399e",
}
KITCHEN = "game/assets/furniture/kitchen/"
WATER_LAYERS = ("0full", "1body", "1front", "2body", "2front", "2full", "3full")
WATER_HD = {KITCHEN + "Water" + layer + ext for layer in WATER_LAYERS for ext in (".png", ".png.import", ".res")}
CREW = KITCHEN + "crew/"
SPECIES = ("rabbit", "fox", "bear")
CREW_FILES = {CREW + name + ".glb.bin" for name in SPECIES} | {
    CREW + name for name in ("cloche.glb.bin", "cloche.png.bin", "chair.json", "service.json", "fox-walk.json")
}
WATER_HD_DIGEST = "03712ebdaafa11e8e39a51c8a042271fb5522027922846a81f7e389e1b818c6b"
CREW_DIGEST = "c9b93f8a46be8631da6aa56df43af81ec10ccbeb68ba911dbb3f89c808a93a3e"
RETRO_DIGEST = "2ebaa6d906ab2afb16abe5c0ed1d204302613d493e2fb42ad710756ccbde7547"
# Pre-startup-loader fleet. Current road and coach producers are pinned below.
LIVE_PATH_FINGERPRINT = "df32077d9cb355ff39a5c2d5bfe2522e92e473754a62f7bd9c0cdd661a88c510"


# Optional native startup preparation in the exact runtime precursor on
# #707. Willow geometry stays on the reviewed current cohort; the loader
# are part of this source closure, including when the option is disabled.
BOOT_INPUTS = {
    "game/project.godot": "c61bc243e26f651a7e36b0fed9d22f2ccebd1de7",
    RENDERING + "prepared_traffic_frames.gd": "7be0c81d8f0181fd5dd2564d808468141001dac3",
    RENDERING + "startup_image_job.gd": "bfec74772c4d7c3470155aa894435ec9522c2ed8",
    RENDERING + "startup_image_owner.gd": "63983b588c644bbdd43e04b0f1c1b27389a0ce9b",
    RENDERING + "stove_part_reader.gd": "4712ac2f7410cc7e4799adbb54688b2444e60e88",
}
BOOT_LIVE_BLOBS = LIVE_BLOBS | BOOT_INPUTS | {
    RENDERING + "cafe_background_cache.gd": "eacd2082ae0848c459d53c378503e8fa8459df9d",
    RENDERING + "cafe_shape_2d.gd": "953c5ac23fa0dcada5fdfae09d5525f24cd950d2",
    RENDERING + "willow_road.gd": "47c533118fc47e293c1278f8a8c2798719cc32b0",
    RENDERING + "coach_turn.gd": "3e03ebf3d2ea18ce2202f60290e852f26656c1bd",
    RENDERING + "coach_path.gd": "59011d711388c84b79373d718517306ffada0ff0",
    RENDERING + "asset_cafe.gd": "83d9936c7246a665233220f5f977ca064b21d283",
    STOVE: "21b89f52a7ba7570a45420e53a65b289dfa0e0a7",
}
BOOT_PATH_FINGERPRINT = "b34efac33d83308f6b7c78df2e49f09757e7981ca5076ce95686691f265c948a"
BOOT_SOURCE_TREE = "4f72075a9e414ca30fd7119ef632bff9992f3645"


# #765 adds two settings autoloads. Archive the original optional loader
# separately. The new owner and page expose options, not any cafe geometry.
# The loader tree names d5745c402. The new water-plane uniform clips
# reflection copies in the outdoor shaders. Neither that parameter nor
# the wind/foliage options affect cafe geometry. Camera globals
# carry precision for the outdoor shader. The settings owner
# and levels file configure 3D shadow splits. Verify the full set together.
QUALITY_SOURCE_TREE = "6d34faf55f2834620928d60a02866c01859518e2"
QUALITY_INPUTS = {
    "game/project.godot": "9c0433c2610c3ddf55927f18c60243796ef6a158",
    "game/quality/quality.gd": "f5b9f1ba1385afcce1316e4b0eaf7ed0a86403bb",
    "game/quality/menu.gd": "4c94c08ae9b958f395d9c5f031ecdda057f93c9a",
    "game/quality/page.gd": "879239ca91fece1cb1408744c6f3831750098c47",
    "game/quality/levels.json": "da9bd38307fbcd229cc75fe7d6a954af7a91e0d4",
    "game/scripts/ui/cafe_settings.gd": "0a11f242fb9f37ba362c317f0918e621c5d64ad9",
    WATER_CABINET_PRESET: "8dffdd30279c91daa6c8056148e1c1c3e17e3aa2",
}
QUALITY_LIVE_BLOBS = BOOT_LIVE_BLOBS | QUALITY_INPUTS
BOOT_COHORTS = (BOOT_LIVE_BLOBS, QUALITY_LIVE_BLOBS)


def _live_cohort(root):
    # Look at file presence, not a trusted configuration value. Missing or
    # mixed inputs then fail the full identity checks rather than falling back.
    project = root / "game/project.godot"
    if (any((root / path).is_file() for path in QUALITY_INPUTS if path.startswith("game/quality/"))
            or (project.is_file() and b"res://quality/" in project.read_bytes())):
        return QUALITY_LIVE_BLOBS
    if any((root / path).is_file() for path in BOOT_INPUTS if path.endswith(".gd")):
        return BOOT_LIVE_BLOBS
    if project.is_file() and b"BootArtPreparation=" in project.read_bytes():
        return BOOT_LIVE_BLOBS
    return LIVE_BLOBS


def _check_files(root, files, expected):
    # Include names so exchanged layers or mismatched pick masks also fail.
    digest = sha256()
    for path in sorted(files):
        part = sha256((root / path).read_bytes()).hexdigest()
        digest.update(f"{path}:{part}\n".encode())
    if digest.hexdigest() != expected:
        raise ValueError(f"changed resource group starting at {min(files)}")


def _live(root):
    return any((root / path).is_file() for path in (CAST, RIG, MOTION))


def _water_cabinet_selected(root):
    return any((root / path).is_file() for path in (WATER_CABINET_PROVIDER, *WATER_CABINET_PACKS))


def _water_cabinet_pack(root, path, binding, preset):
    facing, size, expected, path_const, digest_const = WATER_CABINET_PACKS[path]
    data = (root / path).read_bytes()
    uri = path.removeprefix("game/")
    clauses = (f'const {path_const} := "res://{uri}"', f'const {digest_const} := "{expected}"')
    if len(data) != size or sha256(data).hexdigest() != expected or not all(q in binding for q in clauses):
        raise ValueError("unbound cabinet bank or changed artwork")
    include = re.findall(r'(?m)^include_filter="([^"]*)"$', preset)
    if len(include) != 6 or any(paths.split(",").count(uri) != 1 for paths in include):
        raise ValueError("cabinet bank missing or duplicated in an export preset")
    return {"parent": "furniture:beverage", "binding": WATER_CABINET_PROVIDER,
            "facing": facing, "sha256": expected, "coordinate_space": "furniture local"}


def water_cabinet_resources(root):
    """All four records or an explicit error: no mixed/partial pack."""
    live = _live(root)
    cohort = _live_cohort(root) if live else WATER_CABINET_BLOBS
    for path, expected in cohort.items():
        if _blob_id((root / path).read_bytes()) != expected:
            raise ValueError(f"{path}: cabinet producer cohort does not match the review")
    binding = (root / WATER_CABINET_PROVIDER).read_text(encoding="utf-8")
    preset = (root / WATER_CABINET_PRESET).read_text(encoding="utf-8")
    view = (root / VIEW).read_text(encoding="utf-8")
    if ('preload("res://scripts/rendering/asset_plain_water.gd").install()' not in view
            or 'for pair in [[PACK,DIGEST],[PACK_T0,T0_DIGEST],[T2_PACK,T2_DIGEST],[PACK_T3,T3_DIGEST]]' not in binding
            or 'FileAccess.get_sha256(pair[0])!=pair[1]' not in binding):
        raise ValueError("four banks do not share the verified cabinet provider")
    if live:
        _check_files(root, WATER_HD, WATER_HD_DIGEST)
    return {path: _water_cabinet_pack(root, path, binding, preset) for path in WATER_CABINET_PACKS}

# In-world guest cues are full-frame artwork, not baked parts of the actor.
# Keep the original source cohort verifiable for older observations.
CUE_REVISION = "c188ef26a470432986f56fcf9978d073d1ad1f98"
CUE_PRESENTER = RENDERING + "guest_cue_presenter.gd"
CUE_DIRECTORY = "game/assets/ui/guest_cues/"
CUE_PATH_FINGERPRINT = "dcbc2de8c8759987995991c67ef9b8e97df45acc2086e279e8a4ee2db87685b4"
CUE_BLOBS = {
    CUE_PRESENTER: "279fd6979f5b4f2cfae62021a23e466eb509558b",
    CUE_DIRECTORY + "passage_blocked.svg": "3a682f853b78954391ef8a0db621b84f2d70ca20",
    CUE_DIRECTORY + "passage_blocked.svg.import": "0b7656aa672fb4daaab3e6e8f9ab068ae7ae3dca",
    CUE_DIRECTORY + "meal_delay_notice.svg": "083400c2737f36045903561f1273aeb2de6dc834",
    CUE_DIRECTORY + "meal_delay_notice.svg.import": "d7abf1075442fde483f630eafbb1e4f4892d2b6b",
    CUE_DIRECTORY + "meal_abandoned.svg": "3b280de4fddfa73c6caf3a10a74e610135cfb083",
    CUE_DIRECTORY + "meal_abandoned.svg.import": "2bb29b2f2c819cb1cdbe5cadc26b931fa44c7b76",
}


def _extension_sources(root):
    if _live(root) or _water_cabinet_selected(root):
        # Once any sibling is observed, diagnose the exact Water cohort.
        # Do not permit fallback into a legacy source cohort for mixed files.
        try:
            water_cabinet_resources(root)
        except (OSError, ValueError):
            return {}
        return _live_cohort(root) if _live(root) else WATER_CABINET_BLOBS
    try:
        actual = {path: _blob_id((root / path).read_bytes()) for path in EXTENSION_BLOBS}
        if (root / DINING_HIT).is_file():
            for path in (DINING_HIT, STOVE):
                actual[path] = _blob_id((root / path).read_bytes())
            return actual if actual in PICK_COHORTS else {}
        if (root / STOVE).is_file() and _blob_id((root / STOVE).read_bytes()) != REVIEWED_BLOBS[STOVE]:
            return {}
    except OSError:
        return {}
    return actual if actual in (EXTENSION_BLOBS, SLOT_BLOBS) else {}


# Each row names a source producer and a distinguishing dependency or draw
# operation. These anchors are a lower bound on discoverable identity.
PAINTER_ASSETS = {
    VIEW: (
        ("food", "plated_meal", "_plate", ("_plate_rim(", "remaining", "rice_scale")),
        ("drink", "juice", "_cup", ("var level=clampf(float(filled)", "e7bd68")),
        ("container", "service_plate", "_plate_rim", ("outlined_ellipse(",)),
        ("container", "serving_cover", "_covered_plate", ("_plate_rim(", "dome")),
        ("container", "drinking_tumbler", "_cup", ("CUP_RIM_HEIGHT", "outlined_ellipse(")),
        ("tool", "dustpan", "_dustpan", ("if loaded", "mouth")),
        ("tool", "broom", "_draw_floor_tools", ('action=="sweeping"', "var heel=")),
        ("tool", "mop", "_draw_floor_tools", ('action=="mopping"', "ellipse(brush")),
        ("tool", "cleaning_cloth", "_action_prop", ('tool=="cloth"', "var cloth=")),
        ("tool", "order_pad", "_action_prop", ('action=="taking_order"', "rounded_poly(")),
        ("effect", "juice_fill_stream", "_station_payloads", ("_station_drink_fill(", "line(rim-")),
        ("effect", "guest_world_bubble", "_draw_world_bubble", ("bubble(",)),
    ),
    FURNITURE: (
        ("container", "stove_pan", "stove_pan", ("_stove_pan_handle(", "a.poly(body")),
        ("container", "stove_pan_lid", "draw_stove_vessel", ("motion.lid", "outlined_ellipse(lid")),
        ("effect", "stove_steam", "_draw_stove_steam", ("_prepare_stove_steam_meshes(", "art_draw_mesh(")),
        ("effect", "burner_flame", "draw_stove_heat", ("point(0,0,34)", "rounded_poly(")),
    ),
    DINING: (
        ("utensil", "dining_spoon", "draw", ("artist.ellipse(tip",)),
    ),
    ACTOR: (
        ("apparel", "staff_apron", "draw_apparel", ("if staff", "shape(")),
        ("apparel", "chef_toque", "hat", ("if profile", "hat_ear_port(")),
        ("apparel", "shoe", "shoe", ("shoe_outline(",)),
        ("apparel", "torso_shirt", "draw_torso", ("cloth", "shape(")),
    ),
    TABLET: (
        ("tool", "waiter_tablet", "draw_tablet", ("origin",)),
        ("apparel", "tablet_case", "draw_case", ("origin",)),
        ("apparel", "tablet_strap", "draw_strap", ("origin",)),
    ),
    SINK: (
        ("effect", "sink_water_stream", "draw_water", ("outlet",)),
        ("effect", "sink_foam", "draw_foam", ("foam", "artist")),
    ),
    SHELTER: (
        ("building", "bus_stop_shelter", "draw", ("front", "BACK", "FRONT")),
    ),
    START: (
        ("building", "starter_cafe_shell", "structure", ("Walls.installed", "Footprint.WIDTH", "Footprint.DEPTH")),
    ),
    STAFF_RING: (
        ("effect", "staff_ground_ring", "paint", ("artist",)),
    ),
    COIN: (
        ("effect", "leaf_coin", "load_model", ("MODEL_PATH",)),
    ),
    NEIGHBORHOOD: (
        ("vehicle", "road_car", "draw_car", ("Cars.bounds(", "Cars.draw(")),
        ("vehicle", "street_bus", "draw_bus", ("bus_face(",)),
        ("scenery", "bus_stop_bench", "_draw_shelter_back", ("quad_height(a,-13.05,6.3", "ShelterArt.draw(a,false)")),
        ("scenery", "public_kerb", "draw_kerb", ("kerb_planes(",)),
        ("surface", "public_carriageway", "draw_ground", ("Extent.RENDER_STREET_Z_MIN", "ROAD_LEFT", "ROAD_RIGHT")),
        ("surface", "bus_stop_turnout", "draw_ground", ("stop_edges", "stop_paving")),
        ("surface", "cafe_parking_bays", "draw_ground", ("parking_owned", "LOT.")),
        ("surface", "parking_pedestrian_link", "draw_ground", ("PEDESTRIAN_LINK.",)),
        ("surface", "parking_driveway_crossing", "draw_crossing", ("MOUTH.", "parking_owned")),
    ),
    GROUND: (
        ("surface", "public_sidewalk", "draw_pavement", ("PAVEMENT",)),
    ),
}


def _blob_id(raw: bytes) -> str:
    return sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()


def _path_fingerprint(paths: Iterable[str]) -> str:
    scope = {path for path in paths if path.startswith(REVIEWED_DIRS) and path.endswith(".gd")}
    return sha256("\n".join(sorted(scope)).encode()).hexdigest()


def _procedure(text: str, name: str) -> str:
    match = re.search(rf"(?m)^(?:static )?func {re.escape(name)}\(.*?(?=^\S|\Z)", text, re.DOTALL)
    return match[0] if match else ""


def _metadata(symbol, **facts):
    return {"producer": symbol, "reviewed_revision": REVIEWED_REVISION, **facts}


CUE_DIRTY_KEYS = ("dirty_table", "dirty_table_wait")
CUE_DIRTY_PRESENTER = "50c9cdd735cbe6afc15eeecd4949af3ddfdcad7c"
# Separate sibling review. This is an exact producer blob, not a claim that
# the earlier commit that reviewed the three original cues contains these.
CUE_DIRTY_REVISION = "blob:" + CUE_DIRTY_PRESENTER
CUE_DIRTY_BLOBS = CUE_BLOBS | {
    CUE_PRESENTER: CUE_DIRTY_PRESENTER,
    CUE_DIRECTORY + "dirty_table.svg": "8dc9fa084306efb2fe6995310d9a211de8f16651",
    CUE_DIRECTORY + "dirty_table.svg.import": "b6a1d65f78461a677e2653e1b8d2bd34f9bbf2c5",
    CUE_DIRECTORY + "dirty_table_wait.svg": "aa26d2b3dcbd611e052a39c688cb67700a786a10",
    CUE_DIRECTORY + "dirty_table_wait.svg.import": "d701b3532bec882687e590b2a96c6580c17c1cd6",
}


CUE_SMOOTH_ART = {
    CUE_PRESENTER: "67e263894ee57f6edf1b7441df010d90fa6886ef",
    CUE_DIRECTORY + "passage_blocked.svg": "5fc5ea01a670509b51240aaf5d57a2caa1812a93",
    CUE_DIRECTORY + "meal_delay_notice.svg": "d29552f292cc615e38fb762b03e087b45f53ed83",
    CUE_DIRECTORY + "meal_abandoned.svg": "35df0eb2c1256a7edaa1cc7d9880b4e2912b72c9",
    CUE_DIRECTORY + "dirty_table.svg": "b728ab576bf45e8921b2e1a688e604b6fb951363",
    CUE_DIRECTORY + "dirty_table_wait.svg": "cab703bc63fab3c3713cac3aec8efb4278f7bbdf",
 }
CUE_SMOOTH_BLOBS = CUE_DIRTY_BLOBS | CUE_SMOOTH_ART
CUE_SMOOTH_REVISION = "blob:" + CUE_SMOOTH_ART[CUE_PRESENTER]


CUE_PREFILTERED_BLOBS = {
    CUE_DIRECTORY + "prefiltered/passage_blocked.res": "d0b23e1296eb82efbb389aa3bb2dd35b1aab2b0a",
    CUE_DIRECTORY + "prefiltered/meal_delay_notice.res": "ba6fd0a1fb1524eac3818d224b9dccbc08c4b3d0",
    CUE_DIRECTORY + "prefiltered/meal_abandoned.res": "12b998b269414e6539bb261305baafc8d39ead85",
    CUE_DIRECTORY + "prefiltered/dirty_table.res": "d466d31ccbd611238a9a0d93e5e5d7f098c46489",
    CUE_DIRECTORY + "prefiltered/dirty_table_wait.res": "d0cb54f7cfe9a76a5d6430eff8be155a3deeebf0",
}
CUE_PREFILTERED_PRESENTER = "05cbe7f200bcf8d21c6bbeb484a14dc109e9a522"
CUE_PREFILTERED_COHORT = CUE_SMOOTH_BLOBS | CUE_PREFILTERED_BLOBS | {CUE_PRESENTER: CUE_PREFILTERED_PRESENTER}
CUE_PREFILTERED_REVISION = "blob:" + CUE_PREFILTERED_PRESENTER

# Same five semantic cues; only the late dirty state aliases the original
# authored dish. Keep historical cohorts and all stored resources pinned,
# including the earlier clock that is no longer selected at runtime.
# The background hook changes submission only. Ink textures and aliases are unchanged.
CUE_DISH_ALIAS_PRESENTER = "9d6212ae6b3119f761917b6f48a614d132e8748f"
CUE_DISH_ALIAS_COHORT = CUE_PREFILTERED_COHORT | {CUE_PRESENTER: CUE_DISH_ALIAS_PRESENTER}
CUE_DISH_ALIAS_REVISION = "blob:" + CUE_DISH_ALIAS_PRESENTER


# The larger blocked bubble still samples the same five motifs.
CUE_PADDED_PRESENTER = "e16b5b14058f584d5ccf64601f21a51bc117d0c0"
CUE_PADDED_COHORT = CUE_DISH_ALIAS_COHORT | {CUE_PRESENTER: CUE_PADDED_PRESENTER}


# Retain the large blocked bubble, with a separate plate and frown when overdue.
CUE_REACTION_PRESENTER = "f5c22f2c81693ac0c19d9c4731ba2e6b9590c2a1"
CUE_REACTION_COHORT = CUE_PADDED_COHORT | {
    CUE_PRESENTER: CUE_REACTION_PRESENTER,
    CUE_DIRECTORY + "dirty_table_wait.svg": "16893e3478ff00a7c9538cfd3b54ba32de1e7211",
    CUE_DIRECTORY + "prefiltered/dirty_table_wait.res": "4dc493df1e9121aa7e29a00e9b230c84869320be",
}


def cue_sources(root: Path):
    """Select an exact historical or current cue cohort, rejecting mixtures."""
    # One positively identified smooth file is enough to demand every sibling.
    # Unknown edits still fail against an exact legacy/dirty cohort.
    try:
        presenter = (root / CUE_PRESENTER).read_bytes()
    except OSError:
        presenter = b""
    presenter_id = _blob_id(presenter)
    if presenter_id == CUE_REACTION_PRESENTER:
        return CUE_REACTION_COHORT
    if presenter_id == CUE_PADDED_PRESENTER:
        return CUE_PADDED_COHORT
    if presenter_id == CUE_DISH_ALIAS_PRESENTER:
        return CUE_DISH_ALIAS_COHORT
    if (presenter_id == CUE_PREFILTERED_PRESENTER
            or any((root / path).is_file() for path in CUE_PREFILTERED_BLOBS)):
        return CUE_PREFILTERED_COHORT
    for path, expected in CUE_SMOOTH_ART.items():
        try:
            if _blob_id((root / path).read_bytes()) == expected:
                return CUE_SMOOTH_BLOBS
        except OSError:
            continue
    if any((root / path).is_file() for path in CUE_DIRTY_BLOBS.keys() - CUE_BLOBS.keys()):
        return CUE_DIRTY_BLOBS
    try:
        raw = (root / CUE_PRESENTER).read_bytes()
    except OSError:
        return CUE_BLOBS
    if any(f'"{key}"'.encode() in raw for key in CUE_DIRTY_KEYS):
        return CUE_DIRTY_BLOBS
    return CUE_BLOBS


def discover(root: Path, tracked_paths: Iterable[str] | None = None):
    """Return (asset rows, omissions to review) for procedural geometry."""
    extended = _extension_sources(root)
    live = _live(root)
    reviewed = REVIEWED_BLOBS | extended
    if live:
        for retired in (ACTOR, TABLET):
            reviewed.pop(retired)
    cue_blobs = cue_sources(root)
    water = extended in (WATER_CABINET_BLOBS, LIVE_BLOBS, *BOOT_COHORTS)
    cues = live or any((root / path).is_file() for path in cue_blobs)
    cue_verified = cues
    dish_alias = cue_blobs in (CUE_DISH_ALIAS_COHORT, CUE_PADDED_COHORT)
    prefiltered = cue_blobs in (CUE_PREFILTERED_COHORT, CUE_REACTION_COHORT) or dish_alias
    dirty_present = prefiltered or cue_blobs is CUE_DIRTY_BLOBS or cue_blobs is CUE_SMOOTH_BLOBS
    retro = (root / RETRO_PROVIDER).is_file()
    if retro or live:
        reviewed.update({RETRO_PROVIDER: "b5fb61c1ed20febab6fb5f70892fe416718544d6",
                         RETRO_MANIFEST: ("11c54b3fc96e0b8f42b6e87730a86b53a3b1bf5e" if live else
                                          "05e62acabae5d1dc132783c1bbec2210b7d46d1e")})
    if cues:
        reviewed.update(cue_blobs)
    records = {}
    issues = []
    texts = {}

    if not water and (live or _water_cabinet_selected(root)):
        try:
            water_cabinet_resources(root)
        except (OSError, ValueError) as error:
            issues.append(f"{WATER_CABINET_PROVIDER}: cabinet-only source review refused: {error}")

    def register(category, identity, path, symbol, **facts):
        key = (category, identity)
        if key in records:
            issues.append(f"{path}: duplicate procedural identity {category}:{identity}")
            return
        if path in extended:
            facts["reviewed_revision"] = (LIVE_REVISION if live else
                                          PLANE_REVISION if extended == PLANE_BLOBS and path == VIEW else
                                          CORNERTREE_REVISION if extended == CORNERTREE_BLOBS and path == VIEW else
                                          RUG_PREVIEW_REVISION if extended == RUG_PREVIEW_BLOBS and path == VIEW else
                                          WATER_CABINET_REVISION if water else
                                          PICK_REVISION if extended in PICK_COHORTS else
                                          SLOT_REVISION if extended == SLOT_BLOBS else EXTENSION_REVISION)
        if extended in BOOT_COHORTS and path in extended:
            facts["loader_source_tree"] = QUALITY_SOURCE_TREE if extended is QUALITY_LIVE_BLOBS else BOOT_SOURCE_TREE
        records[key] = (category, identity, path, _metadata(symbol, **facts))

    for path, expected in reviewed.items():
        try:
            raw = (root / path).read_bytes()
            if path not in CUE_PREFILTERED_BLOBS:
                texts[path] = raw.decode("utf-8").replace("\r\n", "\n")
        except (OSError, UnicodeError):
            issues.append(f"{path}: reviewed procedural source is missing or unreadable")
            if path in cue_blobs:
                cue_verified = False
            continue
        if _blob_id(raw) != expected:
            if path in cue_blobs:
                cue_verified = False
            issues.append(f"{path}: producer changed since inventory review, new or removed assets may be unaccounted for")

    if tracked_paths is not None:
        tracked_paths = set(tracked_paths)
        if live:
            cohort = _live_cohort(root)
            fingerprint = BOOT_PATH_FINGERPRINT if cohort in BOOT_COHORTS else LIVE_PATH_FINGERPRINT
            if _path_fingerprint(tracked_paths) != fingerprint:
                issues.append("game/scripts: source paths changed, review for undiscovered producers")
            for path in sorted((cohort.keys() | CREW_FILES | WATER_HD) - tracked_paths):
                issues.append(f"{path}: live dependency is not tracked")
        # #539 9049a6a1 delegates replacement to the catalog and model.place.
        # Only this reviewed policy blob adds no independent geometry producer.
        policy = GAMEPLAY + "cafe_progression.gd"
        if policy in tracked_paths:
            try:
                policy_id = _blob_id((root / policy).read_bytes())
            except OSError:
                policy_id = None
            if policy_id == "309ef53e8be386226fe01466f29f5fc6a44c9f23":
                tracked_paths.remove(policy)
            elif live:
                issues.append(f"{policy}: source paths changed or policy altered")
        if extended:
            if MENU not in tracked_paths:
                issues.append(f"{MENU}: reviewed extension source is not tracked")
            tracked_paths.discard(MENU)
        if water or extended in PICK_COHORTS:
            if DINING_HIT not in tracked_paths:
                issues.append(f"{DINING_HIT}: reviewed geometry consumer is not tracked")
            tracked_paths.discard(DINING_HIT)
        if water:
            bound = {WATER_CABINET_PROVIDER, WATER_CABINET_PROVIDER + ".uid", *WATER_CABINET_PACKS}
            for path in sorted(bound - tracked_paths):
                issues.append(f"{path}: reviewed cabinet dependency is not tracked")
            tracked_paths.discard(WATER_CABINET_PROVIDER)
        if water and not live:
            for name in ("basic_sink", "kitchen_hd", "blink_live", "blink_rig", "blink_timing"):
                script = RENDERING + name + ".gd"
                if script not in tracked_paths:
                    issues.append(f"{script}: reviewed kitchen producer is not tracked")
                tracked_paths.discard(script)
        if cues:
            for path in sorted(cue_blobs.keys() - tracked_paths):
                cue_verified = False
                issues.append(f"{path}: reviewed guest cue is not tracked")
        if retro or live:
            for path in sorted(({RETRO_PROVIDER, RETRO_MANIFEST} | RETRO_FILES) - tracked_paths):
                issues.append(f"{path}: reviewed Retro dependency is not tracked")
            tracked_paths.discard(RETRO_PROVIDER)
        fingerprint = CUE_PATH_FINGERPRINT if cues else REVIEWED_PATH_FINGERPRINT
        if not live and _path_fingerprint(tracked_paths) != fingerprint:
            issues.append("game/scripts: rendering, world or gameplay source paths changed, review for undiscovered producers")

    if extended is LIVE_BLOBS or extended in BOOT_COHORTS:
        try:
            _check_files(root, RETRO_FILES, RETRO_DIGEST)
        except (OSError, ValueError) as error:
            issues.append(f"Retro dining resources: {error}")
        _live_assets(root, texts, issues, register, tracked_paths)
    for path, entries in PAINTER_ASSETS.items():
        if path not in texts:
            continue
        for category, identity, symbol, tokens in entries:
            if live and (path == DINING or symbol in {"_covered_plate", "_dustpan", "_draw_floor_tools", "_action_prop"}):
                continue
            if identity == "street_bus" and extended in BOOT_COHORTS:
                tokens = ("CoachTurn.paint(", "Cars.exposure(", "Cars.draw_hub(")
            if live and identity == "bus_stop_bench":
                tokens = ("ShelterArt.draw(a,false)", "for b in STOP_BENCHES", "quad_height(a,b.position.x,b.position.y")
            if live and identity == "bus_stop_turnout":
                tokens = ("STOP_CURB-.05,STOP_APPROACH.x,ROAD_LEFT+.25", "stop_paving")
            procedure = _procedure(texts[path], symbol)
            if procedure and all(token in procedure for token in tokens):
                facts = _shirt_variants(texts, issues) if (category, identity) == ("apparel", "torso_shirt") else {}
                register(category, identity, path, symbol, **facts)
            else:
                issues.append(f"{path}::{symbol}: procedure for {category}:{identity} changed or is missing")

    _add_variants(texts, issues, register, dirty_verified=cue_verified and dirty_present,
                  cue_verified=cue_verified, smooth_cues=cue_blobs is CUE_SMOOTH_BLOBS,
                  prefiltered_cues=prefiltered, dish_alias=dish_alias, live=live,
                  padded=cue_blobs in (CUE_PADDED_COHORT, CUE_REACTION_COHORT))
    return tuple(records[key] for key in sorted(records)), tuple(issues)


def _live_assets(root, texts, issues, register, tracked_paths):
    # An action name alone does not establish a visible prop. Follow the
    # scene's dispatch into the rig and require both selection and creation.
    try:
        _check_files(root, CREW_FILES, CREW_DIGEST)
    except (OSError, ValueError) as error:
        issues.append(f"Blender crew resources: {error}")
        return
    if RIG not in texts or (tracked_paths is not None and not CREW_FILES <= tracked_paths):
        return
    view, rig, cast = texts[VIEW], texts[RIG], texts[CAST]
    if "entrance_mat(" in view or "entrance_mat(" in texts[OPENINGS] or "DiningPose.draw(" in cast:
        issues.append("Retired mat or spoon binding reintroduced")
    if not ('live_cast.gd").new()' in _procedure(view, "_ready")
            and "cast_3d.draw(" in _procedure(view, "_submit_person")
            and "Rig.build_models()" in _procedure(cast, "_init")
            and 'CREW+SPECIES[kind]+".glb.bin"' in _procedure(rig, "load_model")
            and "load_model(kind)" in _procedure(rig, "build_models")):
        issues.append("Live character model binding missing")
        return
    if 'preload("res://assets/effects/CupRecall.png")' in _procedure(view, "_recall_cup"):
        register("effect", "cup_recall", VIEW, "_recall_cup")
    if '_draw_world_bubble(anchor,"passage_blocked" if obstructed else "!")' not in _procedure(view, "_submit_person"):
        issues.append("Missing blocked worker cue")
    bind = _procedure(rig, "bind_actor")
    if 'part.name=="Hat" and role!="chef"' in bind and '"chef","cashier":return 0' in _procedure(rig, "species"):
        register("apparel", "chef_toque", RIG, "bind_actor", model=CREW + "rabbit.glb.bin", mesh="Hat")
    else:
        issues.append("Missing chef hat binding")
    if 'part.name=="Uniform"' in bind:
        register("apparel", "uniform", RIG, "bind_actor", mesh="Uniform")
    draw = _procedure(cast, "draw")
    if not ("CastMotion.animate(" in draw and "instance.prop(" in draw and "_make_prop(kind)" in _procedure(rig, "prop")):
        issues.append("Live prop dispatch missing")
        return
    motion = _procedure(texts[MOTION], "animate")
    build = _procedure(rig, "_make_prop")
    for key, action, selection, mesh in (
        ("mop", '"mopping"', 'else "mop"', '"broom","mop":'),
        ("broom", '"sweeping"', '"kind":"broom"', '"broom","mop":'),
        ("order_pad", '"taking_order"', '"kind":"pad"', '"pad":'),
        ("cleaning_cloth", '"wiping"', '"kind":"cloth"', '"cloth":'),
    ):
        if action in motion and selection in motion and mesh in build:
            register("tool", key, RIG, "_make_prop", instance_source=MOTION)
        else:
            issues.append(f"{RIG}: missing action or procedure for tool:{key}")
    if ('"covered_plate"' in motion and "dish.mesh=covered_meal()" in build
            and 'CREW+"cloche.glb.bin"' in _procedure(rig, "covered_meal")
            and 'CREW+"cloche.png.bin"' in _procedure(rig, "plate_view")
            and "plate_view().draw_hd(" in _procedure(view, "_covered_plate")
            and "artist._covered_plate(plate_at)" in _procedure(texts[STOVE], "draw_item")):
        register("container", "serving_cover", RIG, "covered_meal", instance_source=STOVE)
    else:
        issues.append("Missing stove or handheld cloche binding")


def _add_variants(texts, issues, register, *, dirty_verified=False, cue_verified=False,
                  smooth_cues=False, prefiltered_cues=False, dish_alias=False, live=False, padded=False):
    if CUE_PRESENTER in texts:
        source = texts[CUE_PRESENTER]
        painter = _procedure(source, "bubble")
        street = _procedure(source, "_draw_street_people")
        cue_keys = ("meal_delay_notice", "meal_abandoned", "passage_blocked")
        if dirty_verified:
            cue_keys += CUE_DIRTY_KEYS
        for cue in cue_keys:
            if cue == "passage_blocked" and ("game.model.blocked_queue_head()" not in street
                                             or '_draw_world_bubble(anchor, "passage_blocked")' not in street):
                issues.append(f"{CUE_PRESENTER}: missing blocked guest binding")
                continue
            motif = "dirty_table" if dish_alias and cue == "dirty_table_wait" else cue
            texture = CUE_DIRECTORY + motif + ".svg"
            asset_path = f"prefiltered/{motif}.res" if prefiltered_cues else f"{motif}.svg"
            binding = f'"{cue}": preload("res://assets/ui/guest_cues/{asset_path}")'
            if binding not in source or "art_draw_texture_rect_region(cue," not in painter or texture not in texts:
                issues.append(f"{CUE_PRESENTER}: missing world bubble for {cue}")
                continue
            if not cue_verified:
                continue
            revision = ("blob:" + (CUE_PADDED_PRESENTER if dish_alias else CUE_REACTION_PRESENTER) if padded else
                         CUE_DISH_ALIAS_REVISION if dish_alias else
                         CUE_PREFILTERED_REVISION if prefiltered_cues else
                        CUE_SMOOTH_REVISION if smooth_cues else
                        CUE_DIRTY_REVISION if cue in CUE_DIRTY_KEYS else CUE_REVISION)
            sampled = {"runtime_texture": CUE_DIRECTORY + asset_path} if prefiltered_cues else {}
            register("effect", cue, CUE_PRESENTER, "bubble", texture=texture, reviewed_revision=revision, **sampled)

    if GREENERY in texts:
        producer = _procedure(texts[GREENERY], "_init")
        kinds = re.findall(r"(?m)^\t+pockets\.append\(([a-z_]+)\)$", producer)
        callers = _procedure(texts.get(NEIGHBORHOOD, ""), "draw_props")
        world = texts.get(NEIGHBORHOOD, "")
        # Modulo rotation, buffer strip and explicit garden placements are
        # independent. A declared pocket alone is not evidence of a caller.
        indices = set()
        regular = re.search(r"draw_pocket\(a,POCKETS\[i\],i%(\d+)\)", callers)
        for name in ("POCKETS", "BUFFER_PLANTING"):
            points = re.search(rf"(?m)^const {name}=\[(.*?)\]$", world)
            if not points or f"for i in range({name}.size()):" not in callers:
                continue
            count = points[1].count("Vector2(")
            if name == "POCKETS" and regular and int(regular[1]):
                indices.update(range(min(count, int(regular[1]))))
            if name == "BUFFER_PLANTING" and "draw_pocket(a,BUFFER_PLANTING[i],i)" in callers:
                indices.update(range(count))
        garden = re.search(r"(?ms)^const GARDEN_POCKETS=\[(.*?)^\]", world)
        if garden and "for plant in GARDEN_POCKETS:greenery.draw_pocket(a,plant[0],plant[1],plant[2])" in callers:
            indices.update(map(int, re.findall(r"\[Vector2\([^)]+\),(\d+),", garden[1])))
        painter = _procedure(texts[GREENERY], "draw_pocket")
        if "draw_layers(a,pockets[index]" not in painter or "posmod(variant,pockets.size())" not in painter:
            indices.clear()
        if not kinds or len(set(kinds)) != len(kinds) or indices != set(range(len(kinds))):
            issues.append(f"{GREENERY}: expected pocket indices 0..{len(kinds)-1}, observed {sorted(indices)}")
        for index, kind in enumerate(kinds):
            if index in indices:
                register("scenery", f"planting_{kind}", GREENERY, "_init",
                         variant_index=index, instance_source=NEIGHBORHOOD)

    if not live and OPENINGS in texts and VIEW in texts:
        mat = _procedure(texts[OPENINGS], "entrance_mat")
        if ("OpeningArt.entrance_mat(self,opening)" in _procedure(texts[VIEW], "_draw")
                and "is_storefront_door(opening)" in mat and "quad(view," in mat):
            register("surface", "entrance_mat", OPENINGS, "entrance_mat", instance_source=VIEW)
        else:
            issues.append(f"{OPENINGS}: storefront mat painter or world binding missing")

    if FLOOR in texts:
        producer = _procedure(texts[FLOOR], "_build")
        production_types = re.findall(r"(?m)^\t+(?:var types=|if natural_scatter.*:types=)([^\n]+)$", producer)
        labels = sorted({kind for assignment in production_types for kind in re.findall(r'"([a-z_]+)"', assignment)})
        painter = _procedure(texts.get(FLOOR_ART, ""), "_draw_dry_piece")
        if labels and 'piece.kind' in painter:
            for label in labels:
                branch = f'"{label}":'
                # The expected crumb branch is the existing documented fallback.
                known = branch in painter or label == "crumbs" and "_:" in painter
                if known:
                    register("debris", label, FLOOR, "_build", painter=FLOOR_ART)
                else:
                    issues.append(f"{FLOOR_ART}: {label} has no reviewed matching painter")
        else:
            issues.append(f"{FLOOR}: debris generation or painter dispatch did not match")
        if 'entry.get("floor_spill",false)' in producer and "spill_outline" in _procedure(texts.get(FLOOR_ART, ""), "draw"):
            register("effect", "floor_spill", FLOOR, "_build", painter=FLOOR_ART)
        else:
            issues.append(f"{FLOOR}: floor spill producer or painter did not match")

    # The pan-food draw helper exists in source, but the current stove
    # painter hides it while the pot is covered. The plated meal is the
    # active food family. Flag a change to this rendering boundary.
    covered_path = _procedure(texts.get(VIEW, ""), "_stove_food")
    if COOKING in texts and "pass" not in covered_path:
        issues.append(f"{VIEW}::_stove_food: review whether the dormant pan food is now a world asset")

    if TRAFFIC in texts and NEIGHBORHOOD in texts:
        road = _procedure(texts[TRAFFIC], "draw")
        parking = _procedure(texts[NEIGHBORHOOD], "draw_oriented_car")
        if "draw_car(" not in road or "draw_car(" not in parking:
            issues.append(f"{NEIGHBORHOOD}: existing road and parking vehicle representations may have split")

def _shirt_variants(texts, issues):
    source = texts.get(MOVING, "")
    if not source:
        return {}
    shirts = re.search(r"(?m)^const SHIRTS\s*=\s*\[([^\n]+)\]$", source)
    palette = re.findall(r'"([0-9a-fA-F]{6})"', shirts[1]) if shirts else []
    init = _procedure(source, "_init")
    if not palette or len(set(palette)) != len(palette) or "for shirt in SHIRTS:" not in init:
        issues.append(f"{MOVING}: atlas shirt palette declaration or painter binding changed")
        return {}
    return {"atlas_color_variants": palette, "variant_source": MOVING}
