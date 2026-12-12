"""Independent pixel-space predicates for fixed furniture atlas regions."""
from itertools import combinations
from hashlib import sha256
import json

from .registry import FURNITURE_ATLAS
from .report import RuleResult, Status

REFERENCE = "docs/development/geometry-qa.md#packed-furniture-regions"
OBSERVER = "tests/geometry_qa/capture_furniture_regions.gd"
HIDDEN = {"stove_controls/1", "stove_controls/2"}


def cases(asset):
    p = asset.properties
    if (asset.registered and asset.category == "atlas-part" and asset.source == FURNITURE_ATLAS
            and p.get("parent") == "atlas:furniture" and p.get("coordinate_space") == "furniture-art-local"
            and p.get("visual_bounds", {}).get("representation") == "declared atlas crop"):
        return tuple(f"{asset.id.split(':', 1)[1]}/{turn}" for turn in p["transforms"]["baked_quarter_turns"])
    return ()


def capture(project, output, observe):
    """Inject two isolated production faults only in native.py's temporary project."""
    target = project / FURNITURE_ATLAS.removeprefix("game/")
    original = target.read_bytes()
    anchor = b"\tregions=layout.regions"
    if original.count(anchor) != 1:
        raise ValueError("Atlas initialization changed")
    receipts = {"control": observe("control")}
    inset = receipts["control"]["cells"]["counter/0"][1][0]
    if type(inset) is not int or inset <= 0:
        raise ValueError("Expected a guarded counter crop")
    mutations = {
        "alias": 'regions["counter/0"]=regions["counter/1"]',
        "trim": f'regions["counter/0"]=regions["counter/0"].grow_side(SIDE_LEFT,-{inset})',
    }
    try:
        for name, statement in mutations.items():
            target.write_bytes(original.replace(anchor, anchor + b"\n\t" + statement.encode()))
            receipts[name] = observe(name)
    finally:
        target.write_bytes(original)
    (output / "furniture-regions.json").write_text(json.dumps(receipts) + "\n", encoding="utf-8")


def intersects(a, b):
    return all(max(a[i], b[i]) < min(a[i] + a[i+2], b[i] + b[i+2]) for i in (0, 1))


def guarded(key, rect, occupied):
    if key in HIDDEN:
        return occupied == [0, 0, 0, 0]
    x, y, w, h = occupied
    return min(x, y, w, h) > 0 and x+w < rect[2] and y+h < rect[3]


def check_cells(cells, expected, size):
    if not expected or set(cells) != set(expected):
        raise ValueError("Incomplete or unexpected atlas variants")
    for key, (rect, occupied) in cells.items():
        for values in (rect, occupied):
            if (len(values) != 4 or any(type(v) not in (int, float) or not 0 <= v <= max(size)
                                        or int(v) != v for v in values)):
                raise ValueError(f"Invalid pixel rectangle {key}")
        if rect[2:] != expected[key] or any(rect[i]+rect[i+2] > size[i] for i in (0, 1)):
            raise ValueError(f"Crop dimensions or containment changed for {key}")
    peers = {key: [] for key in cells}
    for a, b in combinations(sorted(cells), 2):
        if intersects(cells[a][0], cells[b][0]):
            peers[a].append(b)
            peers[b].append(a)
    return peers


def results(root, path, revision, assets, faults):
    receipts = json.loads(path.read_text(encoding="utf-8"))
    manifest = json.loads((root / "game/data/prebaked_atlas_manifest.json").read_text(encoding="utf-8"))
    page = manifest["atlases"]["furniture"]
    size = [page["width"], page["height"]]
    digest = sha256((root / "game/assets/cache/furniture-atlas.png").read_bytes()).hexdigest()
    if digest != page["png_sha256"] or set(receipts) != {"control", "alias", "trim"}:
        raise ValueError("Unbound furniture atlas or missing fault capture")
    for data in receipts.values():
        if (data["source_revision"] != revision or data["sha256"] != digest
                or data["size"] != size or data["layout"] != size):
            raise ValueError("Furniture capture revision, PNG or page mismatch")
    owners = {key: asset for asset in assets for key in cases(asset)}
    expected = {k: [4*v for v in a.properties["visual_bounds"]["rect"][2:]] for k, a in owners.items()}
    cells = receipts["control"]["cells"]
    peers = check_cells(cells, expected, size)
    a, b = "counter/0", "counter/1"
    alias = receipts["alias"]["cells"]
    trim = receipts["trim"]["cells"]
    (x, y, w, h), (left, top, width, height) = cells[a]
    if (alias != {**cells, a: cells[b]} or left <= 0 or
            trim != {**cells, a: [[x+left, y, w-left, h], [0, top, width, height]]}):
        raise ValueError("Atlas fault did not isolate the expected region")
    bad = check_cells(alias, expected, size)
    if bad[a] != [b] or bad[b] != [a] or guarded(a, *trim[a]):
        raise ValueError("Atlas fault escaped detection")
    for name in ("alias", "trim"):
        faults.append(dict(id="furniture-" + name, status="PASS", scope="atlas-part", evidence=path.name))
    for key, asset in owners.items():
        for rule, passed, target in (
            ("GEO18", not peers[key], {"intersections": []}),
            ("GEO14", guarded(key, *cells[key]), {"empty": True} if key in HIDDEN else {"min_guard_px": 1}),
        ):
            yield RuleResult(asset.id, key, rule, Status.PASS if passed else Status.FAIL,
                             {"region": cells[key][0], "alpha": cells[key][1], "intersections": peers[key]},
                             target, revision, path.name, case=key, qualification_ref=REFERENCE)
