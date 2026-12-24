"""Independent pixel-space predicates for fixed furniture atlas regions."""
from itertools import combinations
from hashlib import sha256
import json
import math

from .registry import FURNITURE_ATLAS
from .report import RuleResult, Status

REFERENCE = "docs/development/geometry-qa.md#packed-furniture-regions"
OBSERVER = "tests/geometry_qa/capture_furniture_regions.gd"
# Empty legacy slots remain packed for layout stability. Oak uses standalone frames.
HIDDEN = {"stove_controls/1", "stove_controls/2", "table_body/0"} | {
    f"{kind}/{turn}" for kind in ("counter", "bookshelf", "reserved_floor") for turn in range(4)
}


def cases(asset):
    p = asset.properties
    if (asset.registered and asset.category == "atlas-part" and asset.source == FURNITURE_ATLAS
            and p.get("parent") == "atlas:furniture" and p.get("coordinate_space") == "furniture-art-local"
            and p.get("visual_bounds", {}).get("representation") == "declared atlas crop"):
        return tuple(f"{asset.id.split(':', 1)[1]}/{turn}" for turn in p["transforms"]["baked_quarter_turns"])
    return ()


def capture(project, output, observe):
    """Inject isolated production faults only in native.py's temporary project."""
    target = project / FURNITURE_ATLAS.removeprefix("game/")
    original = target.read_bytes()
    anchor = b"\tregions=layout.regions"
    if original.count(anchor) != 1:
        raise ValueError("Atlas initialization changed")
    receipts = {"control": observe("control")}
    inset = receipts["control"]["cells"]["bench_back/0"][1][0]
    if type(inset) is not int or inset <= 0:
        raise ValueError("Expected a guarded bench crop")
    mutations = {
        "alias": 'regions["bench_back/0"]=regions["bench_back/1"]',
        "trim": f'regions["bench_back/0"]=regions["bench_back/0"].grow_side(SIDE_LEFT,-{inset})',
    }
    target_rect = b"Rect2(p+art_rect.position,art_rect.size)"
    if original.count(target_rect) != 1:
        raise ValueError("Furniture draw adapter changed")
    try:
        for name, statement in mutations.items():
            target.write_bytes(original.replace(anchor, anchor + b"\n\t" + statement.encode()))
            receipts[name] = observe(name)
        for name, replacement in (
            ("pivot", b"Rect2(p+art_rect.position+Vector2.RIGHT,art_rect.size)"),
            ("dimensions", b"Rect2(p+art_rect.position,art_rect.size+Vector2.DOWN)"),
        ):
            target.write_bytes(original.replace(target_rect, replacement))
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


def check_source_order(cells, expected, page_width):
    """Verify the current furniture shelf policy independently of the observed turn map."""
    remaining = {}
    bottom = 0
    for key in sorted(expected, key=lambda k: (-expected[k][1], -expected[k][0], k)):
        w, h = expected[key]
        # Earlier shelves are tall enough. Least spare width wins, then earliest shelf.
        fits = ((space, top) for top, space in remaining.items() if space >= w)
        free, y = min(fits, default=(page_width, bottom))
        if cells[key][0][:2] != [page_width - free, y]:
            raise ValueError(f"Unexpected packed source for {key}")
        if y == bottom:
            bottom += h
        remaining[y] = free - w


def draw_cases(key, asset):
    """Exercise every requested orientation even when only one image is baked."""
    if len(cases(asset)) == 1:
        return [f"{key.rsplit('/', 1)[0]}/{i}" for i in range(4)]
    return [key]


def compare_draws(receipts, owners):
    requests = {turn: key for key, asset in owners.items() for turn in draw_cases(key, asset)}
    result = {}
    for name, data in receipts.items():
        if set(data["draws"]) != set(requests):
            raise ValueError(f"{name}: incomplete draw orientations")
        if name in ("pivot", "dimensions") and data["cells"] != receipts["control"]["cells"]:
            raise ValueError(f"{name}: draw mutation changed packing")
        for turn, key in requests.items():
            source = data["cells"][key][0]
            calls = data["draws"][turn]
            if len(calls) != 2:
                raise ValueError(f"{name}: expected two draw calls for {turn}")
            for target, region, transpose, clip in calls:
                if (region != source or transpose is not False or clip is not True or len(target) != 4
                        or any(type(x) not in (float, int) or not math.isfinite(x) for x in target)):
                    raise ValueError(f"{name}: wrong draw mapping for {turn}")
            if name != "control":
                originals = receipts["control"]["draws"][turn]
                for call, original in zip(calls, originals, strict=True):
                    expected = original[0].copy()
                    if name == "pivot":
                        expected[0] += 1
                    if name == "dimensions":
                        expected[3] += 1
                    if call[0] != expected:
                        raise ValueError(f"{name}: draw fault not isolated for {turn}")
        if name not in ("alias", "trim"):
            result[name] = {}
            for key, asset in owners.items():
                x, y, w, h = asset.properties["visual_bounds"]["rect"]
                actual = [call[0] for turn in draw_cases(key, asset) for call in data["draws"][turn]]
                expected = [[x, y, w, h], [x-17.25, y+41.5, w, h]] * (len(actual)//2)
                for rule, axis in (("GEO05", slice(0, 2)), ("GEO06", slice(2, 4))):
                    result[name][key, rule] = ([a[axis] for a in actual], [b[axis] for b in expected])
    for name, rule in (("pivot", "GEO05"), ("dimensions", "GEO06")):
        failed = {pair for pair, (actual, expected) in result[name].items() if actual != expected}
        if failed != {(key, rule) for key in owners}:
            raise ValueError(f"{name}: expected only {rule} faults for every crop")
    return result["control"]


def results(root, path, revision, assets, faults):
    receipts = json.loads(path.read_text(encoding="utf-8"))
    manifest = json.loads((root / "game/data/prebaked_atlas_manifest.json").read_text(encoding="utf-8"))
    page = manifest["atlases"]["furniture"]
    size = [page["width"], page["height"]]
    digest = sha256((root / "game/assets/cache/furniture-atlas.png").read_bytes()).hexdigest()
    if digest != page["png_sha256"] or set(receipts) != {"control", "alias", "trim", "pivot", "dimensions"}:
        raise ValueError("Unbound furniture atlas or missing fault capture")
    for data in receipts.values():
        if (data["source_revision"] != revision or data["sha256"] != digest
                or data["size"] != size or data["layout"] != size):
            raise ValueError("Furniture capture revision, PNG or page mismatch")
    owners = {key: asset for asset in assets for key in cases(asset)}
    expected = {k: [4*v for v in a.properties["visual_bounds"]["rect"][2:]] for k, a in owners.items()}
    cells = receipts["control"]["cells"]
    peers = check_cells(cells, expected, size)
    check_source_order(cells, expected, size[0])
    a, b = "bench_back/0", "bench_back/1"
    alias = receipts["alias"]["cells"]
    trim = receipts["trim"]["cells"]
    (x, y, w, h), (left, top, width, height) = cells[a]
    if (alias != {**cells, a: cells[b]} or left <= 0 or
            trim != {**cells, a: [[x+left, y, w-left, h], [0, top, width, height]]}):
        raise ValueError("Atlas fault did not isolate the expected region")
    bad = check_cells(alias, expected, size)
    if bad[a] != [b] or bad[b] != [a] or guarded(a, *trim[a]):
        raise ValueError("Atlas fault escaped detection")
    draws = compare_draws(receipts, owners)
    for (key, rule), (measured, reference) in draws.items():
        yield RuleResult(owners[key].id, key, rule, Status.PASS if measured == reference else Status.FAIL,
                         measured, reference, revision, path.name, case=key, qualification_ref=REFERENCE)
    for name in ("alias", "trim", "pivot", "dimensions"):
        faults.append(dict(id="furniture-" + name, status="PASS", scope="atlas-part", evidence=path.name))
    for key, asset in owners.items():
        for rule, passed, target in (
            ("GEO18", not peers[key], {"intersections": []}),
            ("GEO14", guarded(key, *cells[key]), {"empty": True} if key in HIDDEN else {"min_guard_px": 1}),
        ):
            yield RuleResult(asset.id, key, rule, Status.PASS if passed else Status.FAIL,
                             {"region": cells[key][0], "alpha": cells[key][1], "intersections": peers[key]},
                             target, revision, path.name, case=key, qualification_ref=REFERENCE)
