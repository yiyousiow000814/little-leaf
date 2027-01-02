"""Run from repo root with PR 740 map directory and optional JSON report path."""

from pathlib import Path
import json
import struct
import sys
import zlib
import numpy as np
from facades5 import load


PLACES = {
    "旧城区": "oldcity", "海边小镇": "coast", "长桥镇": "viaduct", "枫林城": "maple",
    "云端城市": "cloud", "樱花小镇": "cherry", "沙漠绿洲": "oasis", "小叶镇": "leaf",
}


def read_block(stream):
    size, packed = struct.unpack("<II", stream.read(8))
    data = zlib.decompress(stream.read(packed))
    assert len(data) == size
    return data


def audit_town(folder, slug):
    path = Path("game/town") / slug
    data = json.loads((path / "houses.json").read_bytes())
    anchors = data["anchors"]
    designs = load(folder)
    bad = []
    for k, house in designs.items():
        target = house["位置"]["一楼地板海拔"]
        actual = anchors.get(str(k), ["", -1])[1]
        if abs(actual - target) > .001:
            bad.append([k, actual, target])

    seen = set()
    count = 0
    gallery, freight = [], []
    for i, groups in enumerate(data["streams"]):
        with (path / f"houses{i:02d}.bin").open("rb") as stream:
            for _, owner in groups:
                verts = np.frombuffer(read_block(stream), dtype="<f4").reshape(-1, 3, 3)
                normals, colors, indices = (read_block(stream) for _ in range(3))
                assert len(normals) == verts.nbytes and not indices
                assert len(colors) == len(verts) * 48
                assert np.isfinite(verts).all()
                count += len(verts)
                seen.add(owner)
                if slug == "leaf" and owner == 13308:
                    gallery.append(verts)
                if slug == "leaf" and owner == 1929:
                    freight.append(verts)
            assert not stream.read()
    assert count == data["faces"]
    report = dict(designs=len(designs), missing=sorted(set(designs) - seen),
                  bad_levels=bad, triangles=count)
    if slug == "leaf":
        # Conservatively include bounding boxes of triangles across three tracks,
        # using the highest local rail level rounded up to the nearest 0.1 m.
        verts = np.concatenate(gallery)
        clearances = []
        for x in [9325.53, 9341.27, 9352.2]:
            mask = (verts[:, :, 0].min(axis=1) < x + 1.8) & (verts[:, :, 0].max(axis=1) > x - 1.8)
            clearances.append(round(float(verts[mask, :, 1].min() - 64.4), 3))
        # The station hall occupies the middle of the freight footprint.
        y = np.concatenate(freight)[:, :, 2]
        overlaps = int(np.sum((y > 7100.9) & (y < 7116.9)))
        report.update(clearances_m=clearances, track_max_m=64.4, track_radius_m=1.8,
                      hall_overlap_vertices=overlaps)
        assert min(clearances) > 5 and not overlaps
    if report["missing"] or bad:
        raise ValueError(report)
    return report


if __name__ == "__main__":
    results = {}
    for town, slug in PLACES.items():
        results[town] = audit_town(Path(sys.argv[1]) / town, slug)
        print(town, results[town])
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf8")
