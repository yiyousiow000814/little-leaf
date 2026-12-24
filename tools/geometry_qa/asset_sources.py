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

from . import production_inventory as inventory
from .production_inventory import COIN, SHELTER, WATER_CABINET_PACKS, water_cabinet_resources
from .production_inventory import RETRO_FILES, RETRO_MANIFEST, RETRO_PROVIDER
from .visibility import _png_chunks


# Each entry point is checked in its own script. A moved or missing
# implementation must be reconciled before registration.
_ROLES = {
    "street plates": "willow_road.draw",
    "steering exposures": "coach_turn.paint coach_path.ARRIVAL",
    "retained drawing assets": "retro_dining.layer asset_plain_water.install atlas_sprite.bind_region asset_frames.load_pack asset_exterior.select asset_terrain.select asset_steam.install asset_cafe.create",
    "main-thread prepared atlas installation": "prepared_traffic_frames.install_traffic",
    "startup job ownership": "startup_image_owner._init",
    "CPU-only loading and crop geometry": "startup_image_job._prepare_traffic stove_part_reader.next",
    "camera": """cafe_camera_bounds.play_rect cafe_camera_gestures.handle_input
        cafe_camera_landmarks.inspection_bounds cafe_render_visibility.visible""",
    "interaction": """gameplay/dining_hit.pick cafe_character_pick_geometry.request_query cafe_placement_feedback.draw_cell
        cafe_tile_paint_preview.draw cafe_workface_guidance.blocked_station illustrated_wall_queries.walls_at""",
    "retained drawing": """cafe_background_cache._new_item cafe_background_native.release
        cafe_canvas_draw.draw_polygon cafe_native_draw_node.submit_shape cafe_render_idle.needs_redraw
        cafe_shape_2d._draw cafe_shell_draw_cache.draw retained_canvas_geometry.begin_frame
        retained_canvas_stream.command illustrated_cafe.art_draw_polygon""",
    "tessellation": """cafe_ellipse_geometry.get_mesh cafe_polygon_triangulation.indices
        ordered_pocket_triangles.append_triangles retained_aa_strokes.add_line scalable_body_geometry.build""",
    "atlas": """cafe_prebaked_atlas.try_load
        furniture_atlas_painter._draw furniture_static_atlas.bounds moving_art_atlas.add_part moving_art_painter._draw""",
    "pose and contact": """character_arm_occlusion.rounded cleaning_tool_pose.table_pose
        cooking_tool_pose.stroke dining_pose.grip stance_geometry.leg_pose illustrated_motion.project
        shared_work_stance.solve table_work_contact.contact""",
    "station and furnishing": """asset_stove.draw_item cafe_checkout_art.height cafe_sink_wash_art.drop_geometry
        dining_style_art.face illustrated_furniture._cached_part kitchen_worktop_geometry.sink_outline
        lamp_art.draw_lamp record_label.draw basic_sink.draw kitchen_hd.bind""",
    "live character rigs and service": """live_cast.draw cast_rig.setup cast_motion.animate drink_timing.fill""",
    "actor and effect": """daybook_layers.prepare cafe_coin_mesh_renderer.load_model cafe_staff_portrait._draw guest_cue_presenter.bubble
        staff_ground_ring._ground_transform floor_mess_art.draw cafe_floor_geometry._build""",
    "built environment": """bus_stop_shelter_art.draw cafe_car_geometry.draw car_frames.region illustrated_ground.draw_pavement
        illustrated_openings.world illustrated_walls.depth_entries world/exterior_environment.draw_ground""",
    "terrain": """environment_greenery.crown exterior_grass_art.blade exterior_tree_art.draw_tree
        world/exterior_world_extent.CAMERA_WORLD_BOUNDS""",
    "routes": """world/ambient_road_traffic.advance world/bus_stop_pedestrians.route_sample
        world/cafe_outside_queue.target world/cafe_parking.car_route world/street_pedestrians.advance""",
}

_ENTRIES = {
    (stem if "/" in stem else "rendering/" + stem) + ".gd": (role, symbol)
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
CARS = "game/assets/exterior/blossom/"
ROAD = "game/assets/exterior/willow_road/"
ROAD_PLATES = {
    ROAD + "Willow.png": ("bus_stop_turnout", [3660, 1440]),
    ROAD + "Approach.png": ("bus_stop_turnout", [3660, 1440]),
    ROAD + "Lane.png": ("public_carriageway", [2560, 1440]),
    ROAD + "Driveway.png": ("cafe_parking_bays", [3200, 2120]),
}
CAR_MODELS = ("Honey", "Mist", "Heather", "Brioche", "Cherry", "Harvest", "Mochi",
              "Juniper", "Buttercab", "Tide",
              "Rosemary", "Petal", "Lagoon", "Plum", "Alpine",
              "Basil", "Pearl", "Dusk", "Postbox", "Gelato",
              "Florist", "Dairy", "Timber", "Toolbox", "Parcel",
              "Sorbet", "Fawn", "Lychee", "Comet", "Gull",
              "Stream", "Auburn", "Woody", "Campfire", "Sunday",
              "River", "Checkers", "Scout", "Sunbeam", "Harbor",
              "Ember", "Clover", "Hook", "Quarry", "Mixer",
              "Bales", "Soda", "Melon", "Citrus", "Nectar",
              "Marina", "Pretzel", "Roast", "Matcha", "Library")
CAR_IMAGES = {CARS + name + suffix for name in CAR_MODELS for suffix in (".png", "Turn.png", "ExitTurn.png")}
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


def _glb(data):
    if len(data) < 28 or unpack_from("<4sII", data) != (b"glTF", 2, len(data)) or data[16:20] != b"JSON":
        raise ValueError("expected glTF 2 binary")
    end = 20 + unpack_from("<I", data, 12)[0]
    if end + 8 > len(data) or unpack_from("<I4s", data, end) != (len(data) - end - 8, b"BIN\0"):
        raise ValueError("invalid glTF buffer")
    return json.loads(data[20:end]), end + 8


def _coin(root):
    data = (root / MODEL).read_bytes()
    doc, start = _glb(data)
    if doc.get("skins") or doc.get("animations") or any("skin" in n for n in doc["nodes"]):
        raise ValueError("review articulated coin geometry")
    mesh, = doc["meshes"]
    parts = [p["extras"]["surface_name"] for p in mesh["primitives"]]
    if not parts or not all(isinstance(p, str) and p for p in parts) or len(set(parts)) != len(parts):
        raise ValueError("missing or duplicate coin surfaces")
    image, = doc["images"]
    view = doc["bufferViews"][image["bufferView"]]
    offset = start + view.get("byteOffset", 0)
    stop = offset + view["byteLength"]
    if view["buffer"] != 0 or not start <= offset < stop <= len(data):
        raise ValueError("invalid coin texture range")
    if data[offset:stop] != (root / IMAGE).read_bytes():
        raise ValueError("extracted texture differs from embedded coin texture")
    return parts


KITCHEN = "game/assets/furniture/kitchen/"
SINK_PACK = "game/assets/furniture/basic_sink.frames"


def _crew(root, path, data):
    name = Path(path).name
    script = inventory.CAST
    parent = "generator:rendering/live_cast.gd"
    token = f'CREW+"{name}"'
    facts = {"coordinate_space": "rig local"}
    if name in ("cook.json", "stove_detail.bin"):
        script = inventory.COOKING if name == "cook.json" else STOVE_ART
        token = '"res://' + path.removeprefix("game/") + '"'
        parent = "furniture:stove"
        if name == "stove_detail.bin":
            facts["coordinate_space"] = "furniture local"
    elif name.startswith("cloche."):
        script, parent = inventory.RIG, "container:serving_cover"
        if name.endswith(".glb.bin"):
            doc, _ = _glb(data)
            if not any(node.get("name") == "CoveredDish" and "mesh" in node for node in doc["nodes"]):
                raise ValueError("missing dish mesh")
        else:
            facts.update(_png(data))
    elif name.endswith(".glb.bin"):
        script = inventory.RIG
        token = 'CREW+SPECIES[kind]+".glb.bin"'
        species = name.split(".")[0]
        parent = "species:" + str(inventory.SPECIES.index(species))
        doc, _ = _glb(data)
        joints = {doc["nodes"][index]["name"] for index in doc["skins"][0]["joints"]}
        meshes = {node["name"] for node in doc["nodes"] if "mesh" in node and node.get("skin") == 0}
        required = {"Root", "Body", "Head", "Paw.L", "Paw.R", "Fore.L", "Fore.R", "Foot.L", "Foot.R"}
        if not required <= joints or not {"Uniform", "Expression"} <= meshes or (species == "rabbit" and "Hat" not in meshes):
            raise ValueError("incomplete cast skeleton or skinned meshes")
        facts.update(joints=sorted(joints), meshes=sorted(meshes))
    if token not in (root / script).read_text(encoding="utf-8"):
        raise ValueError(f"unbound crew resource {name}")
    return {**facts, "binding": script, "parent": parent}


# Authored names, facing count and logical pivot, before the chair rest offset.
_OAK = {
    "Deck": ("record_player", 4, 43, 62),
    "Table": ("table_body", 1, 40, 50), "Plant": ("plant", 1, 26, 81),
    "Lamp": ("lamp", 1, 20, 90), "Seat": ("chair_seat", 4, 24, 31),
    "Back": ("chair_back", 4, 24, 47), "Shelf": ("bookshelf", 4, 40, 84),
}
_FOLDERS = {"Shelf": "bookcase", "Deck": "vinyl"}
VINYL = "game/assets/furniture/vinyl/"
LABEL_SCRIPT = inventory.RENDERING + "record_label.gd"
LABELS = {VINYL + f"Label{n:02}.png" for n in range(36)}
FRAMES = inventory.RENDERING + "asset_frames.gd"
RECALL = "game/assets/effects/CupRecall.png"


def _oak(root, path, hashes):
    match = re.fullmatch(r"game/assets/furniture/(bookcase|oak|vinyl)/([A-Za-z]+)([0-3])\.(png|res)", path)
    if not match or match[2] not in _OAK:
        raise ValueError("unknown furniture layer")
    part, count, x, y = _OAK[match[2]]
    binding = (root / FRAMES).read_text(encoding="utf-8")
    if (match[1] != _FOLDERS.get(match[2], "oak") or int(match[3]) >= count
            or (part == "record_player" and '"record_player":"vinyl"' not in binding)
            or f'"{part}":["{match[2]}",Vector2({x},{y})]' not in binding
            or 'cell.hd_mask = load(key+".res")' not in binding or 'load(key+".png")' not in binding
            or 'cell.region.size/16.0' not in binding):
        raise ValueError("unbound furniture layer")
    png = path[:-4] + ".png"
    for peer in (png, png + ".import", path[:-4] + ".res"):
        if hashes.get(peer) != sha256((root / peer).read_bytes()).hexdigest():
            raise ValueError("changed furniture bitmap, import or pick mask")
    parent = "furniture:record_player" if part == "record_player" else "atlas-part:" + part
    facts = {"parent": parent, "binding": FRAMES, "density": 16,
             "facing": int(match[3]), "pivot": [x, y], "coordinate_space": "texture"}
    if path != png:
        facts["mask_for"] = png
    return facts


def _baked_resource(root, path):
    hashes = json.loads(Path(__file__).with_name("kitchen_assets.json").read_text())
    data = (root / path).read_bytes()
    digest = sha256(data).hexdigest()
    if hashes.get(path) != digest:
        raise ValueError("unreviewed baked asset")
    if path.startswith(inventory.CREW):
        return {"sha256": digest, **_crew(root, path, data)}
    name = Path(path).name
    station = ("sink" if path == SINK_PACK or name.startswith("Sink") else
               "stove" if name.startswith("t") else "beverage")
    facts = {"parent": "furniture:" + station, "sha256": digest}
    if path == SINK_PACK:
        script = "game/scripts/rendering/basic_sink.gd"
        if digest not in (root / script).read_text(encoding="utf-8"):
            raise ValueError("unbound sink frames")
        return {**facts, "coordinate_space": "furniture local", "binding": script}
    if path == RECALL:
        source = (root / inventory.VIEW).read_text(encoding="utf-8")
        if ('preload("res://assets/effects/CupRecall.png")' not in inventory._procedure(source, "_recall_cup")
                or _png(data)["dimensions"] != [8 * 256, 6 * 320]):
            raise ValueError("unbound 48-frame cup recall")
        facts.update(parent="effect:cup_recall", binding=inventory.VIEW)
    elif path in LABELS:
        script = (root / LABEL_SCRIPT).read_text(encoding="utf-8")
        if ("const COUNT := 36" not in script or "vinyl/Label%02d.png" not in script
                or "Rect2(0,0,256,128)" not in script or _png(data)["dimensions"] != [256, 128]):
            raise ValueError("unbound turntable label")
        facts.update(parent="furniture:record_player", binding=LABEL_SCRIPT, density=16,
                     coordinate_space="texture", frame=int(name[5:7]))
    elif not path.startswith(KITCHEN):
        facts.update(_oak(root, path, hashes))
    if path.endswith(".res"):
        return {**facts, "mask_for": path[:-4] + ".png", "coordinate_space": "texture"}
    settings = (root / (path + ".import")).read_bytes()
    if (hashes.get(path + ".import") != sha256(settings).hexdigest()
            or not {b"mipmaps/generate=true", b"compress/mode=0"} <= set(settings.splitlines())):
        raise ValueError("unreviewed baked texture filtering")
    return {**facts, **_png(data)}


REGISTER = "game/assets/furniture/daybook.frames"
DAYBOOK = "game/assets/effects/daybook/daybook-"
BOOK_LAYERS = inventory.RENDERING + "daybook_layers.gd"
BOOK_ART = inventory.RENDERING + "cafe_checkout_art.gd"
BOOK_PACKS = {REGISTER, DAYBOOK + "exchange.frames"} | {DAYBOOK + f"entry-t{i}.frames" for i in range(4)}
SAVING_PACK = "game/assets/effects/goldleaf.frames"
SAVING_LAYER = "game/scripts/ui/cafe_saving.gd"


def live_resources():
    # Also catch a complete deletion: a walk over the remaining files cannot.
    furniture = set()
    for name, (_, count, _, _) in _OAK.items():
        folder = _FOLDERS.get(name, "oak")
        for turn in range(count):
            for suffix in (".png", ".png.import", ".res"):
                furniture.add(f"game/assets/furniture/{folder}/{name}{turn}{suffix}")
    furniture.update(LABELS | {path + ".import" for path in LABELS})
    return furniture | set(ROAD_PLATES) | CAR_IMAGES | {p + ".import" for p in CAR_IMAGES} | BOOK_PACKS | {RECALL, RECALL + ".import",
                                     SAVING_PACK, inventory.CREW + "cook.json", inventory.CREW + "stove_detail.bin"}


def _daybook(root, path):
    script = BOOK_ART if path == REGISTER else BOOK_LAYERS
    source = (root / script).read_text(encoding="utf-8")
    digest = sha256((root / path).read_bytes()).hexdigest()
    if path == REGISTER:
        bound = ('REGISTER_FILE="res://assets/furniture/daybook.frames"' in source
                 and f'REGISTER_SHA="{digest}"' in source and 'source.directions.size()!=4' in source)
    else:
        bound = ('FX := "res://assets/effects/daybook/daybook-"' in source
                 and "FileAccess.get_sha256(path) != digest" in source)
        if path.endswith("exchange.frames"):
            bound &= f'EXCHANGE_SHA := "{digest}"' in source and '_append(FX + "exchange.frames", EXCHANGE_SHA' in source
        else:
            entries = re.findall(r'"([0-9a-f]{64})"', source.split("ENTRY_SHA := [")[-1].split("]")[0])
            facing = int(Path(path).stem[-1])
            bound &= (len(entries) == 4 and entries[facing] == digest
                      and '_append(FX + "entry-t%d.frames" % facing, ENTRY_SHA[facing]' in source)
    if not bound:
        raise ValueError("unbound or displaced Daybook frames")
    return {"binding": script, "parent": "furniture:register", "sha256": digest, "coordinate_space": "furniture local"}


def resource(root, path):
    if path == SAVING_PACK:
        source = (root / SAVING_LAYER).read_text(encoding="utf-8")
        digest = sha256((root / path).read_bytes()).hexdigest()
        if (digest != "2a2d20f268e0dc88ce2b08d8e23dc0398c7f53760af5003deeb969bc4f058261"
                or f'const PATH := "res://{path.removeprefix("game/")}"' not in source
                or "FileAccess.open(PATH, FileAccess.READ)" not in source
                or "const COUNT := 312" not in source):
            raise ValueError("unbound or changed saving frames")
        # Each texture stacks premultiplied color above its coverage mask.
        return {"binding": SAVING_LAYER, "sha256": digest, "coordinate_space": "texture",
                "dimensions": [840, 1320], "units": "px", "frames": 312}
    if path in BOOK_PACKS:
        return _daybook(root, path)
    if path in (SINK_PACK, RECALL) or path.startswith(
            (KITCHEN, VINYL, "game/assets/furniture/oak/", "game/assets/furniture/bookcase/")):
        return _baked_resource(root, path)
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
    if path in ROAD_PLATES:
        parent, dimensions = ROAD_PLATES[path]
        image = (root / path).read_bytes()
        metadata = json.loads((root / ROAD / "PROVENANCE.json").read_text(encoding="utf-8"))
        owner = inventory.RENDERING + "willow_road.gd"
        binding = (root / owner).read_text(encoding="utf-8")
        uri = path.removeprefix("game/")
        if (f'preload("res://{uri}")' not in binding
                or metadata["exports"][Path(path).name] != sha256(image).hexdigest()
                or _png(image)["dimensions"] != dimensions):
            raise ValueError("unbound or changed street plate")
        return {"parent": "surface:" + parent, "binding": owner, **_png(image)}
    if path in CAR_IMAGES:
        owner = inventory.RENDERING + "cafe_car_geometry.gd"
        binding = (root / owner).read_text(encoding="utf-8")
        image = (root / path).read_bytes()
        metadata = json.loads((root / CARS / "PROVENANCE.json").read_text(encoding="utf-8"))
        turning = path.endswith("Turn.png")
        uri = path.removeprefix("game/").replace("ExitTurn.png", ".png").replace("Turn.png", ".png")
        if (f':"res://{uri}"' not in binding or "load(FLEET.get(" not in binding
                or (turning and 'get_basename()+("ExitTurn.png" if departing else "Turn.png")' not in binding)
                or metadata["exports"][Path(path).name] != sha256(image).hexdigest()
                or _png(image)["dimensions"] != ([4020, 1440] if turning else [1104, 960])):
            raise ValueError("unbound or changed street car bake")
        return {"parent": "vehicle:road_car", "binding": owner, **_png(image)}
    if path.startswith(STOP) and re.fullmatch(r"(Coach|Woodland|Marmalade|Lagoon)(In|Out)(0[0-9]|1[0-4])\.png", Path(path).name):
        image = (root / path).read_bytes()
        metadata = json.loads((root / STOP / "PROVENANCE.json").read_text(encoding="utf-8"))
        owner = "game/scripts/rendering/coach_turn.gd"
        binding = (root / owner).read_text(encoding="utf-8")
        if ('base.resource_path.get_basename()+("In" if approaching else "Out")' not in binding
                or metadata["exports"][Path(path).name] != sha256(image).hexdigest()
                or _png(image)["dimensions"] != [2880, 384]):
            raise ValueError("unbound or changed steering bake")
        return {"parent": "vehicle:street_bus", "binding": owner, "density": 1.2,
                "pivot": [245, 268], "cell": [480, 384], **_png(image)}
    if path in {STOP + name + ".png" for name in ("Coach", "Woodland", "Marmalade", "Lagoon")}:
        binding = (root / inventory.NEIGHBORHOOD).read_text(encoding="utf-8")
        image = (root / path).read_bytes()
        metadata = json.loads((root / STOP / "PROVENANCE.json").read_text(encoding="utf-8"))
        uri = path.removeprefix("game/")
        if (f'preload("res://{uri}")' not in binding
                or metadata["exports"][Path(path).name] != sha256(image).hexdigest()
                or _png(image)["dimensions"] != [1440, 1344]):
            raise ValueError("unbound or changed bus bake")
        return {"parent": "vehicle:street_bus", "binding": inventory.NEIGHBORHOOD,
                "density": 4, "pivot": [180, 240], **_png(image)}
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
