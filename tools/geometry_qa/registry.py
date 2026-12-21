"""Discover geometry identities from production declarations and asset paths."""
from __future__ import annotations

from dataclasses import dataclass, field
from hashlib import sha256
import json
from pathlib import Path
import re

from . import production_inventory


MODEL = "game/scripts/core/cafe_model.gd"
DINING = "game/scripts/gameplay/cafe_dining_sets.gd"
WALLS = "game/scripts/gameplay/cafe_walls.gd"
OPENINGS = "game/scripts/gameplay/cafe_wall_openings.gd"
CHARACTER = "game/scripts/rendering/directional_character_art.gd"
EXTERIOR = "game/scripts/world/exterior_environment.gd"
ATLAS = "game/data/prebaked_atlas_manifest.json"
FURNITURE_ATLAS = "game/scripts/rendering/furniture_static_atlas.gd"

UNMEASURED_FIELDS = (
    "coordinate_space", "units", "dimensions", "pivot", "footprint", "visual_bounds",
    "collision", "navigation", "occlusion", "support", "attachments", "contacts",
    "transforms", "articulation", "parent",
)


@dataclass(frozen=True)
class Asset:
    id: str
    category: str
    source: str
    properties: dict = field(default_factory=dict)
    registered: bool = True

    def record(self):
        return {
            "id": self.id,
            "category": self.category,
            "source": self.source,
            "registered": self.registered,
            "geometry": dict.fromkeys(UNMEASURED_FIELDS) | self.properties,
        }


def _declaration(source, name, opening):
    """Extract a balanced list or dictionary without evaluating GDScript."""
    start = re.search(
        rf"(?m)^(?:const|var)\s+{name}\b[^=\n]*=\s*{re.escape(opening)}",
        source,
    )
    if start is None:
        raise ValueError(f"{name}: declaration missing or changed form")
    stack = ["]" if opening == "[" else "}"]
    index = start.end()
    token = re.compile(r'"(?:\\.|[^"\\])*"|\#[^\n]*|[\[\]{}()]')
    pairs = {"[": "]", "{": "}", "(": ")"}
    for match in token.finditer(source, index):
        value = match[0]
        if value in pairs:
            stack.append(pairs[value])
        elif value in pairs.values():
            if value != stack.pop():
                break
            if not stack:
                return source[index:match.start()]
    raise ValueError(f"{name}: unbalanced declaration")


def _quoted_keys(source, name):
    body = _declaration(source, name, "{")
    return re.findall(r'"([^"\n]+)"\s*:', body)


def _strings(source, name):
    return json.loads("[" + _declaration(source, name, "[") + "]")


def _members(source, name, field_name):
    body = _declaration(source, name, "[")
    records = re.findall(r"(?m)^\s*\{", body)
    values = re.findall(rf'"{field_name}"\s*:\s*"([^"\n]+)"', body)
    if len(records) != len(values):
        raise ValueError(f"{name}: each record must declare {field_name}")
    return values


def _atlas_parts(source):
    parts = _strings(source, "PARTS")
    one_orientation = set(_strings(source, "SINGLE_VARIANT_PARTS"))
    rect_fields = r"\s*,\s*".join([r"(-?\d+)"] * 4)
    pattern = re.compile(r'"([^"\n]+)"\s*:\s*Rect2\(\s*' + rect_fields + r"\s*\)")
    ranges = _declaration(source, "PART_BOUNDS", "{")
    matches = pattern.findall(ranges)
    rectangles = {key: [int(x), int(y), int(w), int(h)] for key, x, y, w, h in matches}
    if not parts or len(parts) != len(set(parts)):
        raise ValueError("Furniture atlas part list is empty or contains duplicates")
    unsupported = pattern.sub("", ranges).replace(",", "").strip()
    if set(parts) != rectangles.keys() or len(matches) != len(rectangles) or unsupported:
        raise ValueError("Furniture atlas parts and literal crop bounds disagree")
    if not one_orientation.issubset(parts):
        raise ValueError("Furniture atlas has an undeclared one-orientation part")
    reserved = set()
    for names in re.findall(r'if part in \[([^\]]+)\]:continue\b', source):
        reserved.update(re.findall(r'"([^"]+)"', names))
    for key in parts:
        bounds = rectangles[key]
        if min(bounds[2:]) <= 0:
            raise ValueError(f"{key}: non-positive crop bounds")
        yield key, {
            "units": "px",
            "coordinate_space": "furniture-art-local",
            "visual_bounds": {"representation": "declared atlas crop", "rect": bounds},
            "transforms": {"baked_quarter_turns": [0] if key in one_orientation else [0, 1, 2, 3]},
            "parent": "atlas:furniture",
            "reserved_only": key in reserved,
        }


def discover(root: Path, tracked_paths):
    """Return registered identities and any unresolved inventory source failures."""
    assets = {}
    issues = []
    sources = {}

    def add(category, keys, path, properties=None, *, registered=True):
        for key in keys:
            identifier = f"{category}:{key}"
            if identifier in assets:
                issues.append(f"{path}: duplicate inventory identity {identifier}")
                continue
            assets[identifier] = Asset(identifier, category, path, properties or {}, registered)

    declarations = (
        (MODEL, "furniture", _members, ("catalog", "kind")),
        (MODEL, "floor", _strings, ("FLOOR_STYLES",)),
        (MODEL, "role", _quoted_keys, ("STAFF_CAPS",)),
        (DINING, "dining", _quoted_keys, ("PRODUCTS",)),
        (WALLS, "wall-height", _strings, ("HEIGHTS",)),
        (WALLS, "wall-material", _strings, ("MATERIALS",)),
        (OPENINGS, "opening", _quoted_keys, ("WIDTHS",)),
        (EXTERIOR, "tree", _members, ("TREES", "id")),
    )
    for path, category, extract, arguments in declarations:
        try:
            if path not in sources:
                sources[path] = (root / path).read_text(encoding="utf-8")
            keys = extract(sources[path], *arguments)
            if not keys:
                raise ValueError(f"{arguments[0]}: no geometry identities extracted")
            add(category, keys, path)
        except (OSError, ValueError) as error:
            issues.append(f"{path}: {error}")

    character = production_inventory.RIG if production_inventory._live(root) else CHARACTER
    try:
        source = (root / character).read_text(encoding="utf-8")
        if character == production_inventory.RIG:
            species = _strings(source, "SPECIES")
            if tuple(species) != production_inventory.SPECIES:
                raise ValueError("cast species or their role order changed")
            for index, name in enumerate(species):
                model = production_inventory.CREW + name + ".glb.bin"
                if not (root / model).is_file():
                    issues.append(f"{model}: missing species model")
                    continue
                add("species", [str(index)], character, {"name": name, "model": model})
        else:
            colors = _strings(source, "FUR")
            if not colors or len(colors) != len(_strings(source, "CLOTH")):
                raise ValueError("character palettes disagree about species inventory")
            add("species", map(str, range(len(colors))), CHARACTER)
    except (OSError, ValueError) as error:
        issues.append(f"{character}: {error}")

    try:
        manifest = json.loads((root / ATLAS).read_text(encoding="utf-8"))
        for name, atlas in manifest["atlases"].items():
            width, height = atlas["width"], atlas["height"]
            if type(width) is not int or type(height) is not int or min(width, height) <= 0:
                raise ValueError(f"{name}: atlas dimensions must be positive integers")
            add("atlas", [name], ATLAS, {"dimensions": [width, height], "units": "px"})
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        issues.append(f"{ATLAS}: {error}")

    # Catalog entries above are identities. These jobs are source discovery
    # candidates for procedural families and source-backed art with no catalog.
    tracked_paths = set(tracked_paths)
    if FURNITURE_ATLAS in tracked_paths:
        try:
            source = (root / FURNITURE_ATLAS).read_text(encoding="utf-8")
            for key, properties in _atlas_parts(source):
                properties["producer_sha256"] = sha256(source.encode()).hexdigest()
                add("atlas-part", [key], FURNITURE_ATLAS, properties)
        except (OSError, ValueError) as error:
            issues.append(f"{FURNITURE_ATLAS}: {error}")
    if MODEL in tracked_paths:
        procedural, omissions = production_inventory.discover(root, tracked_paths)
        issues.extend(omissions)
        for category, key, path, properties in procedural:
            add(category, [key], path, properties)
    projection = "game/scripts/rendering/illustrated_cafe.gd"
    if projection in tracked_paths:
        add("system", ["projection"], projection)
    from . import asset_sources

    if MODEL in tracked_paths and character == production_inventory.RIG:
        for path in sorted(asset_sources.live_resources() - tracked_paths):
            issues.append(f"{path}: missing tracked live resource")

    def candidate_source(category, key, path, extract):
        try:
            facts = extract(root, path)
        except (OSError, ValueError, KeyError, IndexError, TypeError) as error:
            issues.append(f"{path}: {error}")
            add(category, [key], path, registered=False)
        else:
            add(category, [key], path, facts)

    for path in sorted(tracked_paths):
        candidate = Path(path)
        if path.startswith(("game/scripts/rendering/", "game/scripts/world/")) and candidate.suffix == ".gd":
            candidate_source("generator", path.removeprefix("game/scripts/"), path, asset_sources.generator)
        parts = candidate.parts
        if parts[:2] == ("game", "assets") and len(parts) >= 4:
            if parts[2] not in {"audio", "branding", "cache", "fonts", "ui"} and (path.startswith(asset_sources.KITCHEN + "crew/") or candidate.suffix.lower() in {
                ".svg", ".png", ".webp", ".jpg", ".jpeg", ".glb", ".gltf", ".tscn", ".tres", ".res", ".frames",
            }):
                candidate_source("resource", path.removeprefix("game/assets/"), path, asset_sources.resource)
    return tuple(sorted(assets.values(), key=lambda asset: asset.id)), tuple(issues)
