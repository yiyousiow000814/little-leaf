"""Identify reviewed script responsibilities and resolve authored resource links.

Generators are dependencies, not new instances of the things they draw.
Do not infer acceptance, dimensions or coverage from a filename.
"""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import re
from struct import unpack_from

from .production_inventory import COIN, SHELTER, WATER_CABINET_PACKS, water_cabinet_resources
from .production_inventory import RETRO_FILES, RETRO_MANIFEST, RETRO_PROVIDER
from .visibility import _png_chunks


# Each entry point is checked in its own script. A moved or missing
# implementation must be reconciled before registration.
_ROLES = {
    "retained drawing assets": "retro_dining.layer asset_plain_water.install atlas_sprite.bind_region asset_frames.load_pack asset_exterior.select asset_terrain.select asset_steam.install asset_cafe.create",
    "camera": """cafe_camera_bounds.play_rect cafe_camera_gestures.handle_input
        cafe_camera_landmarks.inspection_bounds cafe_render_visibility.visible""",
    "interaction": """dining_hit.pick cafe_character_pick_geometry.request_query cafe_placement_feedback.draw_cell
        cafe_tile_paint_preview.draw cafe_workface_guidance.blocked_station illustrated_wall_queries.walls_at""",
    "retained drawing": """cafe_background_cache._new_item cafe_background_native.release
        cafe_canvas_draw.draw_polygon cafe_native_draw_node.submit_shape cafe_render_idle.needs_redraw
        cafe_shape_2d._draw cafe_shell_draw_cache.draw retained_canvas_geometry.begin_frame
        retained_canvas_stream.command illustrated_cafe.art_draw_polygon""",
    "tessellation": """cafe_ellipse_geometry.get_mesh cafe_polygon_triangulation.indices
        ordered_pocket_triangles.append_triangles retained_aa_strokes.add_line scalable_body_geometry.build""",
    "atlas": """cafe_prebaked_atlas.try_load character_head_atlas.key character_head_painter._draw
        furniture_atlas_painter._draw furniture_static_atlas.bounds moving_art_atlas.add_part moving_art_painter._draw""",
    "pose and contact": """character_arm_occlusion.torso_points cleaning_tool_pose.table_pose
        cooking_tool_pose.stroke dining_pose.grip directional_character_art.leg_pose illustrated_motion.project
        shared_work_stance.solve table_work_contact.contact waiter_tablet_art.update""",
    "station and furnishing": """asset_stove.draw_item cafe_checkout_art.height cafe_sink_wash_art.drop_geometry
        dining_style_art.face illustrated_furniture._cached_part kitchen_worktop_geometry.sink_outline
        lamp_art.draw_lamp basic_sink.draw kitchen_hd.bind""",
    "live drink service": """blink_live.draw blink_rig.setup blink_timing.fill""",
    "actor and effect": """cafe_coin_mesh_renderer.load_model cafe_staff_portrait._draw guest_cue_presenter.bubble
        staff_ground_ring._ground_transform floor_mess_art.draw cafe_floor_geometry._build""",
    "built environment": """bus_stop_shelter_art.draw cafe_car_geometry.draw illustrated_ground.draw_pavement
        illustrated_openings.world illustrated_walls.depth_entries world/exterior_environment.draw_ground""",
    "terrain": """environment_greenery.crown exterior_grass_art.blade exterior_tree_art.draw_tree
        world/exterior_world_extent.CAMERA_WORLD_BOUNDS""",
    "routes": """world/ambient_road_traffic.advance world/bus_stop_pedestrians.route_sample
        world/cafe_outside_queue.target world/cafe_parking.car_route world/street_pedestrians.advance""",
}

_ENTRIES = {
    ("world/" if stem.startswith("world/") else "rendering/") + Path(stem).name + ".gd": (role, symbol)
    for role, entries in _ROLES.items()
    for entry in entries.split()
    for stem, symbol in [entry.split(".")]
}


def generator(root, path):
    name = path.removeprefix("game/scripts/")
    if name not in _ENTRIES:
        raise ValueError("unreviewed geometry generator")
    role, symbol = _ENTRIES[name]
    text = (root / path).read_text(encoding="utf-8")
    pattern = rf"(?m)^(?:static )?func {symbol}\(" if symbol.islower() else rf"(?m)^const {symbol}\s*="
    if len(re.findall(pattern, text)) != 1:
        raise ValueError(f"missing or ambiguous generator entry {symbol}")
    return {"responsibility": role, "producer": symbol}


STOP = "game/assets/exterior/bus_stop_c/"
STOVE = "game/assets/furniture/stove_b.frames"
STOVE_ART = "game/scripts/rendering/asset_stove.gd"
MODEL = "game/assets/effects/leaf_coin_3d.glb"
IMAGE = MODEL[:-4] + "_Original_LittleLeaf_Coin.png"


def _png(data):
    chunks = list(_png_chunks(data))
    if chunks[0][0] != b"IHDR" or len(chunks[0][1]) != 13 or not any(k == b"IDAT" for k, _ in chunks):
        raise ValueError("missing PNG header or payload")
    size = list(unpack_from(">II", chunks[0][1]))
    if not min(size):
        raise ValueError("empty PNG")
    return {"dimensions": size, "units": "px", "coordinate_space": "texture"}


def _coin(root):
    data = (root / MODEL).read_bytes()
    if len(data) < 28 or unpack_from("<4sII", data) != (b"glTF", 2, len(data)) or data[16:20] != b"JSON":
        raise ValueError("expected glTF 2 binary")
    end = 20 + unpack_from("<I", data, 12)[0]
    if end + 8 > len(data) or unpack_from("<I4s", data, end) != (len(data) - end - 8, b"BIN\0"):
        raise ValueError("invalid coin buffer")
    doc = json.loads(data[20:end])
    if doc.get("skins") or doc.get("animations") or any("skin" in n for n in doc["nodes"]):
        raise ValueError("review articulated coin geometry")
    mesh, = doc["meshes"]
    parts = [p["extras"]["surface_name"] for p in mesh["primitives"]]
    if not parts or not all(isinstance(p, str) and p for p in parts) or len(set(parts)) != len(parts):
        raise ValueError("missing or duplicate coin surfaces")
    image, = doc["images"]
    view = doc["bufferViews"][image["bufferView"]]
    start = end + 8 + view.get("byteOffset", 0)
    stop = start + view["byteLength"]
    if view["buffer"] != 0 or not end + 8 <= start < stop <= len(data):
        raise ValueError("invalid coin texture range")
    if data[start:stop] != (root / IMAGE).read_bytes():
        raise ValueError("extracted texture differs from embedded coin texture")
    return parts


KITCHEN = "game/assets/furniture/kitchen/"
SINK_PACK = "game/assets/furniture/basic_sink.frames"


def _kitchen_resource(root, path):
    hashes = json.loads(Path(__file__).with_name("kitchen_assets.json").read_text())
    data = (root / path).read_bytes()
    digest = sha256(data).hexdigest()
    if hashes.get(path) != digest:
        raise ValueError("unreviewed kitchen asset")
    name = Path(path).name
    station = ("sink" if path == SINK_PACK or name.startswith("Sink") else
               "stove" if name.startswith("t") else "beverage")
    facts = {"parent": "furniture:" + station, "sha256": digest}
    if path == SINK_PACK:
        script = "game/scripts/rendering/basic_sink.gd"
        if digest not in (root / script).read_text(encoding="utf-8"):
            raise ValueError("unbound sink frames")
        return {**facts, "coordinate_space": "furniture local", "binding": script}
    if path.startswith(KITCHEN + "crew/"):
        return {**facts, "coordinate_space": "rig local", "binding": "game/scripts/rendering/blink_live.gd"}
    if path.endswith(".res"):
        return {**facts, "mask_for": path[:-4] + ".png", "coordinate_space": "texture"}
    settings = (root / (path + ".import")).read_bytes()
    if (hashes.get(path + ".import") != sha256(settings).hexdigest()
            or not {b"mipmaps/generate=true", b"compress/mode=0"} <= set(settings.splitlines())):
        raise ValueError("unreviewed kitchen filtering")
    return {**facts, **_png(data)}


def resource(root, path):
    if path == SINK_PACK or path.startswith(KITCHEN):
        return _kitchen_resource(root, path)
    if path in RETRO_FILES:
        name = Path(path).name
        meta = json.loads((root / RETRO_MANIFEST).read_text(encoding="utf-8"))
        binding = (root / RETRO_PROVIDER).read_text(encoding="utf-8")
        data = (root / path).read_bytes()
        digest = sha256(data).hexdigest()
        uri = path.removeprefix("game/")
        if digest != meta["exports"][name] or f'preload("res://{uri}")' not in binding:
            raise ValueError("unbound Retro texture or pick mask")
        table = name.startswith("Mint")
        facts = {"parent": "dining:table_set_retro", "binding": RETRO_PROVIDER, "sha256": digest,
                 "coordinate_space": "texture", "density": meta["density"],
                 "pivot": meta["table_pivot" if table else "chair_pivot"]}
        if path.endswith(".res"):
            return {**facts, "mask_for": path[:-4] + ".png"}
        image = _png(data)
        settings = (root / (path + ".import")).read_text(encoding="utf-8").splitlines()
        if (image["dimensions"] != [1280 if table else 768, 1024]
                or not {"mipmaps/generate=true", "compress/mode=0"} <= set(settings)):
            raise ValueError("unexpected Retro dimensions or filtering")
        return {**facts, **image}
    if path in WATER_CABINET_PACKS:
        return water_cabinet_resources(root)[path]
    if path == STOVE:
        digest = sha256((root / path).read_bytes()).hexdigest()
        metadata = json.loads((root / path).with_name("PROVENANCE.json").read_text(encoding="utf-8"))
        binding = (root / STOVE_ART).read_text(encoding="utf-8")
        main = (root / "game/scripts/main.gd").read_text(encoding="utf-8")
        if (metadata["file"] != Path(path).name or metadata["sha256"] != digest
                or f'const SHA256 = "{digest}"' not in binding
                or 'const PACK = "res://assets/furniture/stove_b.frames"' not in binding
                or 'frames.load_pack(bytes_to_var(FileAccess.get_file_as_bytes(PACK)))' not in binding
                or 'preload("res://scripts/rendering/asset_stove.gd").install(illustration)' not in main):
            raise ValueError("unbound stove frames or changed artwork")
        return {"parent": "furniture:stove", "binding": STOVE_ART,
                "sha256": digest, "coordinate_space": "furniture local"}
    if path in (MODEL, IMAGE):
        if '"res://assets/effects/leaf_coin_3d.glb"' not in (root / COIN).read_text(encoding="utf-8"):
            raise ValueError("unbound coin model")
        parts = _coin(root)
        if path == IMAGE:
            return {"parent": "resource:" + MODEL.removeprefix("game/assets/"), **_png((root / path).read_bytes())}
        return {"parent": "effect:leaf_coin", "surfaces": parts, "coordinate_space": "mesh local"}
    if path not in {STOP + name for name in ("C-back.png", "C-front.png", "C-whole.png", "common-back.tres")}:
        raise ValueError("unreviewed geometry resource")
    owner = STOP + "common-back.tres" if path.endswith("C-whole.png") else SHELTER
    binding = (root / owner).read_text(encoding="utf-8")
    uri = "res://" + path.removeprefix("game/")
    if owner == SHELTER:
        slot = {"C-front.png": "FRONT", "C-back.png": "BACK", "common-back.tres": "BACK_MATERIAL"}[Path(path).name]
        if not re.search(rf'(?m)^const {slot}\s*=\s*preload\("{re.escape(uri)}"\)\s*$', binding):
            raise ValueError(f"missing {slot} binding from {owner}")
    elif f'path="{uri}"' not in binding:
        raise ValueError(f"missing binding from {owner}")
    facts = {"parent": "building:bus_stop_shelter", "binding": owner}
    if path.endswith(".png"):
        facts.update(_png((root / path).read_bytes()))
    else:
        material = (root / path).read_text(encoding="utf-8")
        for slot, name in (("whole", "C-whole.png"), ("front", "C-front.png")):
            link = re.search(rf'path="res://assets/exterior/bus_stop_c/{re.escape(name)}" id="([^"]+)"', material)
            if not link or f'shader_parameter/{slot}_texture = ExtResource("{link[1]}")' not in material:
                raise ValueError(f"missing shelter {slot} sampler")
        facts["samplers"] = ["whole", "front"]
    return facts
