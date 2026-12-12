"""Derive the renderer handoff from the existing Geometry QA inventory and blits."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

from .master import STANDARD
from .offline import validate_turns


def coverage(report):
    manifest = report["offline_assets"]
    reference = Path(__file__).with_name("master_geometry.json")
    revision = report["revision"]
    if (not revision or report["inventory_issues"] or manifest["source_revision"] != revision
            or manifest["reference_sha256"] != sha256(reference.read_bytes()).hexdigest()):
        raise ValueError("Incomplete inventory or stale asset contract")

    rows = {}
    families = defaultdict(list)
    for asset in report["inventory"]:
        key, category = asset["id"], asset["category"]
        if (not asset["registered"] or not key.startswith(category + ":")
                or not asset["source"] or key in rows):
            raise ValueError(f"Invalid production identity {key}")
        families[category].append(key)
        row = dict(source=asset["source"], geometry={k: v for k, v in asset["geometry"].items()
                                                   if v is not None})
        if category in ("generator", "system"):
            row.update(resource="N/A", reason="Producer or projection, not a drawable instance")
        else:
            row.update(resource="UNKNOWN", checks=dict.fromkeys(STANDARD["handoff"]["required"], "UNKNOWN"))
        rows[key] = row

    products = manifest["products"]
    if not products or set(products) != set(families["furniture"]):
        raise ValueError("Incomplete placement inventory")
    requests = {}
    for key, layer in manifest["layers"].items():
        identity = layer["asset"]
        if identity not in families["atlas-part"] or key not in layer["requests"]:
            raise ValueError(f"Unbound crop {key}")
        for request in layer["requests"]:
            name, turn = request.rsplit("/", 1)
            if ("atlas-part:" + name != identity or turn not in ("0", "1", "2", "3")
                    or request in requests):
                raise ValueError(f"Ambiguous blit {request}")
            requests[request] = key
        rows[identity].setdefault("crops", []).append(key)
    for identity in families["atlas-part"]:
        name = identity.split(":")[1]
        if any(f"{name}/{turn}" not in requests for turn in range(4)):
            raise ValueError(f"Missing directional crop {name}")
        rows[identity]["checks"].update(crop_pivot="PASS", blit_directions="PASS")

    for key, turns in products.items():
        validate_turns(turns)
        rows[key]["checks"]["placement_turns"] = "PASS"
        commands = []
        for parts in turns:
            frame = []
            for part in parts:
                # Keep live slots at their actual positions. An empty sequence is
                # procedural or unobserved, never evidence of an empty object.
                sequence = []
                for name in part["sequence"]:
                    request = f"{name}/{part['turn']}"
                    if request in requests:
                        sequence.append({"crop": requests[request]})
                    elif name in STANDARD["handoff"]["dynamic_slots"]:
                        sequence.append({"slot": name})
                    else:
                        raise ValueError(f"Unresolved drawing command {request}")
                frame.append(sequence or None)
            commands.append(frame)
        rows[key]["part_commands"] = commands

    return dict(source_revision=revision, reference_sha256=manifest["reference_sha256"],
                contract=STANDARD["handoff"], families=dict(families), assets=rows,
                requests=requests, ready=False)

def check_premultiplied(rgba):
    """Validate a declared premultiplied RGBA8 page, including unused texels.

    Linear sampling can reach outside a crop. A transparent white border
    contributes light even though every corresponding A8 sample is zero.
    """
    if not rgba or len(rgba) % 4:
        raise ValueError("Malformed RGBA8 page")
    # Slice once per channel, avoiding per-pixel tuples or color conversion.
    alpha = rgba[3::4]
    for channel in range(3):
        for index, (color, opacity) in enumerate(zip(rgba[channel::4], alpha)):
            if color > opacity:
                raise ValueError(f"RGB exceeds premultiplied alpha at texel {index}")


def check_packed(calibration, stream, actor_pages, cells, static_pages, layers, items, products, *,
                 premultiplied):
    """Check #557 decoded RGBA pages against independent, pre-pack A8 bytes.

    Pages are Pillow images. Importing the inventory and running CI require
    neither Pillow nor Godot. A pivot can lie outside a trimmed crop.
    """
    import math
    from .offline import occupied

    if type(premultiplied) is not bool:
        raise ValueError("Declare the alpha convention for this batch")
    if premultiplied:
        for page in (*actor_pages, *static_pages):
            if page.mode != "RGBA":
                raise ValueError("Expected RGBA8 page")
            check_premultiplied(page.tobytes())
    spans = []
    used = defaultdict(list)

    def verify(pages, reference, record):
        index, rect = reference
        offset, w, h = record["mask"]
        if (type(index) is not int or not 0 <= index < len(pages)
                or any(type(i) is not int for i in (offset, w, h))
                or offset < 0 or min(w, h) < 1 or list(map(int, rect)) != rect
                or rect[2:] != [w, h]):
            raise ValueError("Invalid page reference")
        page = pages[index]
        x, y = map(int, rect[:2])
        box = (x-2, y-2, x+w+2, y+h+2)
        if page.mode != "RGBA" or min(x, y, page.width-x-w, page.height-y-h) < 2:
            raise ValueError("Missing RGBA gutter")
        for l, t, r, b in used[id(page)]:
            if box[0] < r and box[1] < b and l < box[2] and t < box[3]:
                raise ValueError("Overlapping packed allocations")
        used[id(page)].append(box)
        channel = page.crop(box).getchannel("A")
        ink = channel.getbbox()
        if ink and min(ink[0], ink[1], w+4-ink[2], h+4-ink[3]) < 2:
            raise ValueError("Alpha in transparent gutter")
        end = offset+w*h
        if stream[offset:end] != channel.crop((2, 2, w+2, h+2)).tobytes():
            raise ValueError("Source alpha mismatch")
        spans.append((offset, end))

    actors = calibration["actors"]
    if not actors or actors.keys() != cells.keys() or not layers:
        raise ValueError("Missing actor or layer data")
    for name, (index, rect, pivot) in cells.items():
        record = actors[name]
        if (rect[:2] != record["xy"] or pivot != record["pivot"]
                or len(pivot) != 2 or not all(map(math.isfinite, pivot))):
            raise ValueError(f"Actor placement mismatch {name}")
        verify(actor_pages, (index, rect), record)
    for record, layer in zip(calibration["layers"], layers, strict=True):
        depth, tie, position, ref = layer
        if (not math.isfinite(depth) or not math.isclose(depth, record["depth"], rel_tol=0, abs_tol=1e-6)
                or tie != record["tie"] or position != record["screen"]):
            raise ValueError("Layer transform or order key mismatch")
        verify(static_pages, ref, record)
    cursor = 0
    for start, end in sorted(spans):
        if start != cursor:
            raise ValueError("Gap or alias in A8 records")
        cursor = end
    if cursor != len(stream):
        raise ValueError("Unclaimed A8 bytes")

    seen = set()
    for item, record in zip(items, calibration["items"], strict=True):
        if (item["id"] in seen or any(item[k] != record[k] for k in ("id", "kind", "rot"))
                or type(item["rot"]) is not int or item["rot"] not in range(4)):
            raise ValueError("Stale item identity or rotation")
        seen.add(item["id"])
        local = occupied(products["furniture:"+item["kind"]][item["rot"]])
        if sorted([item["x"]+x, item["z"]+z] for x, z in local) != sorted(record["footprint"]):
            raise ValueError("World footprint mismatch")
    return dict(actors=len(cells), layers=len(layers), items=len(items), source_a8_bytes=cursor,
                displayed_owner="UNKNOWN", joint_seams="UNKNOWN")


def terrain_joins(pages, tiles):
    """Compare pixels duplicated by the two-texel terrain sampling border.

    Use #557 world pixel offsets with page-local inner crops. Sparse unpainted
    areas are valid. A missing neighbor provides no evidence of agreement.
    """
    from math import isfinite

    chunks = []
    for origin, (index, region) in tiles:
        if (type(index) is not int or not 0 <= index < len(pages)
                or any(type(n) not in (int, float) or not isfinite(n) or int(n) != n
                       for n in (*origin, *region))):
            raise ValueError("Invalid terrain placement")
        u, v = map(int, origin)
        x, y, w, h = map(int, region)
        page = pages[index]
        if (page.mode != "RGBA" or min(w, h) < 1
                or min(x, y, page.width-x-w, page.height-y-h) < 2):
            raise ValueError("Missing terrain border")
        chunks.append((u-2, v-2, u+w+2, v+h+2, page.crop((x-2, y-2, x+w+2, y+h+2))))

    pairs = texels = 0
    for i, (l, t, r, b, image) in enumerate(chunks):
        for j in range(i):
            x, y, right, bottom, neighbor = chunks[j]
            left, top = max(l, x), max(t, y)
            end, base = min(r, right), min(b, bottom)
            if left >= end or top >= base:
                continue
            if end-left > 4 and base-top > 4:
                raise ValueError(f"Overlapping terrain interiors {j}/{i}")
            a = image.crop((left-l, top-t, end-l, base-t)).tobytes()
            other = neighbor.crop((left-x, top-y, end-x, base-y)).tobytes()
            if a != other:
                offset = next(k for k, pair in enumerate(zip(a, other)) if pair[0] != pair[1])
                row, col = divmod(offset//4, end-left)
                raise ValueError(f"Terrain seam {j}/{i} at {(left+col, top+row)} channel {offset%4}")
            pairs += 1
            texels += (end-left)*(base-top)
    return dict(source_joins="PASS" if pairs else "UNKNOWN", pairs=pairs, texels=texels,
                displayed_seams="UNKNOWN")


def opaque_radius(alpha, pivot, texels_per_unit):
    """Lower bound on a fully opaque bilinear disk around a crop-local point.

    Distances run to texel centers. A nonopaque tap can contribute up to
    one texel away on both axes. Treat the exterior as transparent, even
    for clamped crops. A zero bound does not prove an actual gap.
    """
    from math import hypot, isfinite, sqrt

    x, y = pivot
    if (alpha.mode != "L" or not all(map(isfinite, (x, y, texels_per_unit)))
            or texels_per_unit <= 0):
        raise ValueError("Expected finite A8 coordinates and positive density")
    w, h = alpha.size
    limit = min(x, y, w-x, h-y)
    if limit <= 0:
        return 0.0
    for i, value in enumerate(alpha.tobytes()):
        if value != 255:
            row, col = divmod(i, w)
            limit = min(limit, hypot(col+.5-x, row+.5-y))
    return max(0.0, limit-sqrt(2))/texels_per_unit


def displayed_coverage(black, white, threshold):
    """Bound coverage from identical source-over draws on black and white.

    Both measurements must be RGB8 values in the actual blend space with
    matching transforms, filtration and foreground. Half-code rounding at
    each readback allows one code of error in their difference. Intersect
    the three bounds instead of voting across inconsistent channels.
    This is a pixel observation, never a release or ownership decision.
    """
    if (len(black) != 3 or len(white) != 3 or not 0 <= threshold <= 1
            or any(type(v) is not int or not 0 <= v <= 255 for v in (*black, *white))):
        raise ValueError("Expected two RGB8 samples and a normalized threshold")
    codes = [255-(w-b) for b, w in zip(black, white)]
    low, high = max(0, max(codes)-1), min(255, min(codes)+1)
    if low > high:
        raise ValueError("Incompatible source-over samples")
    if low > threshold*255:
        return "HIT"
    if high <= threshold*255:
        return "CLEAR"
    return "UNKNOWN"
