"""Build a partial offline handoff only from source-bound Geometry QA observations."""
import json
from hashlib import sha256
from pathlib import Path

from .furniture_regions import cases, draw_cases, guarded
from .master import STANDARD


def occupied(parts):
    cells = set()
    for part in parts:
        x, z, w, d = part["bounds"]
        if (any(type(i) is not int for i in [x, z, w, d, *part["anchor"]])
                or min(w, d) < 1 or max(w, d) > 1024 or not part["art"]
                or not isinstance(part["turn"], int) or part["turn"] not in range(4)):
            raise ValueError("Invalid placement descriptor")
        area = {(a, b) for a in range(x, x+w) for b in range(z, z+d)}
        if tuple(part["anchor"]) not in area or cells & area:
            raise ValueError("Overlapping parts or anchor outside footprint")
        cells.update(area)
    if (0, 0) not in cells:
        raise ValueError("Missing saved anchor")
    return cells


def validate_turns(turns):
    if len(turns) != 4:
        raise ValueError("Missing placement turn")
    expected = occupied(turns[0])
    for parts in turns:
        if occupied(parts) != expected:
            raise ValueError("Placement does not rotate about saved anchor")
        expected = {(-z, x) for x, z in expected}


def build(assets, capture):
    # Called after furniture_regions.results binds page bytes and exercises draw mutations.
    data = capture["control"]
    placements = data["placements"]
    if set(placements) != {a.id for a in assets if a.category == "furniture"}:
        raise ValueError("Catalog/placement inventory mismatch")
    for turns in placements.values():
        validate_turns(turns)
    if any(r["placements"] != placements for r in capture.values()):
        raise ValueError("Packing fault changed product geometry")
    layers = {}
    for asset in assets:
        for key in cases(asset):
            rect, alpha = data["cells"][key]
            left, top, width, height = alpha
            x, y, w, h = asset.properties["visual_bounds"]["rect"]
            if not guarded(key, rect, alpha) or rect[2:] != [4*w, 4*h]:
                raise ValueError(f"Unsafe crop {key}")
            requests = draw_cases(key, asset)
            for turn in requests:
                if data["draws"][turn][0][0] != [x, y, w, h]:
                    raise ValueError(f"Invalid blit {turn}")
            layers[key] = dict(asset=asset.id, requests=requests, region_px=rect,
                               pivot_px=[-4*x, -4*y], empty=width == 0,
                               margins_ltrb_px=None if not width else
                               [left, top, rect[2]-left-width, rect[3]-top-height])
    return dict(version=STANDARD["version"], source_revision=data["source_revision"],
                reference_sha256=sha256(Path(__file__).with_name("master_geometry.json").read_bytes()).hexdigest(),
                page="atlas:furniture", png_sha256=data["sha256"], size_px=data["size"],
                texels_per_unit=4, products=placements, layers=layers, ready=False,
                unresolved=["layer composition and equal-depth order", "displayed A8 and release",
                            "sampling and device coverage", "walkability and volume", "animated contacts"])


def export_masks(report, root, output):
    """Optional numeric export from original RGBA. Pillow is only used to decode PNG."""
    from PIL import Image

    manifest = report["offline_assets"]
    png = root / "game/assets/cache/furniture-atlas.png"
    if (manifest["source_revision"] != report["revision"]
            or sha256(png.read_bytes()).hexdigest() != manifest["png_sha256"]):
        raise ValueError("Revision or page mismatch")
    with Image.open(png) as page:
        if page.mode != "RGBA" or list(page.size) != manifest["size_px"]:
            raise ValueError("Expected the original RGBA page")
        alpha = page.getchannel("A")
        records = {}
        buffer = bytearray()
        for key, layer in sorted(manifest["layers"].items()):
            rect = layer["region_px"]
            x, y, w, h = map(int, rect)
            if ([x, y, w, h] != rect or min(x, y) < 0 or min(w, h) <= 0
                    or x+w > page.width or y+h > page.height):
                raise ValueError(f"Invalid mask bounds {key}")
            channel = alpha.crop((x, y, x+w, y+h))
            bounds = channel.getbbox()
            if (bounds is None) != layer["empty"] or (bounds and
                    [bounds[0], bounds[1], w-bounds[2], h-bounds[3]] != layer["margins_ltrb_px"]):
                raise ValueError(f"Alpha boundary mismatch {key}")
            data = channel.tobytes()
            records[key] = dict(offset=len(buffer), length=len(data), sha256=sha256(data).hexdigest())
            buffer.extend(data)
    output.mkdir(parents=True, exist_ok=True)
    (output / "furniture.a8").write_bytes(buffer)
    index = dict(source_revision=manifest["source_revision"], png_sha256=manifest["png_sha256"],
                 sha256=sha256(buffer).hexdigest(), regions=records)
    (output / "furniture-a8.json").write_text(json.dumps(index, indent=2)+"\n", encoding="utf8")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Export source A8 from a verified Geometry QA report")
    parser.add_argument("report", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--scene", type=Path, help="Optional native layer directory (NumPy and Pillow)")
    args = parser.parse_args()
    report = json.loads(args.report.read_text(encoding="utf8"))
    export_masks(report, Path(__file__).resolve().parents[2], args.output)
    if args.scene:
        from .scene_layers import export_scene
        export_scene(args.scene, report, args.output)
