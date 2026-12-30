"""Pack the original Xingchuan art and mill a 20 mm white backing per silhouette."""

import argparse
import io
import json
import subprocess
from collections import Counter
from pathlib import Path

import numpy as np
import shapely as sh
from PIL import Image


def relief(png, item):
    # Trace native alpha before Godot selects any mip level. The botanical
    # outlines form a single sheet per character, including Encore's cutout.
    with Image.open(io.BytesIO(png)) as im:
        rgba = np.asarray(im)
        alpha = rgba[:, :, 3]
        # Opaque printing includes a narrow edge of the original white stock.
        assert rgba[alpha < 107, :3].min() >= 245
    h, w = alpha.shape
    ys, xs = np.nonzero(np.diff(np.pad(alpha >= 107, ((0, 0), (1, 1))), axis=1))
    mask = sh.union_all(sh.box(xs[::2], ys[::2], xs[1::2], ys[::2] + 1))
    # Narrow white bleed outside the ink keeps the front fully supported.
    shape = sh.simplify(sh.buffer(mask, 2.0, quad_segs=3), 1.3)
    assert shape.geom_type == "Polygon" and shape.contains(mask)
    sx = item["宽"] / w
    sy = (item["顶"] - item["底"]) / h
    shape = sh.transform(shape, lambda xy: (xy - [w / 2, h / 2]) * [sx, -sy])
    shape = sh.orient_polygons(shape)
    triangles = sh.get_parts(sh.constrained_delaunay_triangles(shape))
    assert abs(sh.area(triangles).sum() - shape.area) < 1e-6
    # Godot uses clockwise front faces. Print is a separate front-only
    # material. All exposed edges and the reverse use solid white stock.
    faces = []
    front, rear = 0.0, -0.02
    for tri in sh.orient_polygons(triangles):
        a, b, c = list(tri.exterior.coords)[:3]
        faces.append(((*a, front), (*c, front), (*b, front)))
        faces.append(((*a, rear), (*b, rear), (*c, rear)))
    for ring in (shape.exterior, *shape.interiors):
        for a, b in zip(ring.coords[:-1], ring.coords[1:], strict=True):
            faces.append(((*a, front), (*b, front), (*b, rear)))
            faces.append(((*b, rear), (*a, rear), (*a, front)))
    vertices = np.asarray(faces, dtype="<f4")
    length = np.linalg.norm(
        np.cross(vertices[:, 2] - vertices[:, 0], vertices[:, 1] - vertices[:, 0]),
        axis=1,
    )
    assert length.min() > 0.0
    # Every edge, including the cutout, must have exactly one opposing edge.
    edges = Counter(
        (tuple(a), tuple(b))
        for triangle in vertices
        for a, b in zip(triangle, np.roll(triangle, 1, axis=0), strict=True)
    )
    assert all(n == 1 and edges[(b, a)] == 1 for (a, b), n in edges.items())
    return vertices.tobytes()


def pack(load, out):
    items = json.loads(load("四等星_位置.json"))["东西"]
    # The later ruling in 地图回答.md keeps the 4109 rear entrance clear.
    items[0]["直径"] = 3.7
    assets = {}
    bank = io.BytesIO()
    for item in items:
        if "图" not in item:
            continue
        name = item["图"]
        if name not in assets:
            png = load("贴图/" + name)
            assets[name] = [bank.tell(), len(png)]
            bank.write(png)
        item["image"] = assets[name]
    assert len(assets) == 13
    for item in items:
        if "图" in item and "位置" in item:
            start, size = item["image"]
            data = relief(bank.getvalue()[start : start + size], item)
            item["backing"] = [bank.tell(), len(data)]
            bank.write(data)
    (out / "plaza.bin").write_bytes(bank.getvalue())
    (out / "plaza.json").write_text(
        json.dumps(items, ensure_ascii=False, separators=(",", ":")), encoding="utf8"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", default="b081c648")
    parser.add_argument("--out", type=Path, default=Path("game/town/star"))
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    source = args.revision + ":docs/design/world/codex/星川/四等星和屏幕/"
    pack(
        lambda name: subprocess.check_output(
            ["git", "-c", "gc.auto=0", "show", source + name]
        ),
        args.out,
    )
