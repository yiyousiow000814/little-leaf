"""Check the compiled village and preserve the b45da5c road survey."""
from collections import Counter
from pathlib import Path
import csv
import hashlib
import json
import struct
import zlib

root = Path(__file__).resolve().parents[2]
data = root / "game/shell"
plans = Path(__file__).parent / "plans"


def road_digest(directory, planar=False):
    info = json.loads((directory / "island.json").read_bytes())
    digest = hashlib.sha256()
    with (directory / "island.bin").open("rb") as stream:
        def chunk():
            size, packed = struct.unpack("<II", stream.read(8))
            block = zlib.decompress(stream.read(packed))
            assert len(block) == size
            return block

        for _ in range(3):  # height, land cover and collision
            chunk()
        for name, _ in info["groups"]:
            points = chunk()
            chunk()
            chunk()
            if name.startswith(("Lane_", "Trim_", "Walk_", "Drive", "Verge_")):
                digest.update(name.split("_")[0].encode())
                if planar:
                    points = b"".join(struct.pack("<ff", x, z) for x, _, z in struct.iter_unpack("<fff", points))
                digest.update(points)
    for key in ("cars", "parked", "pads", "back_edges"):
        if planar and key == "cars":
            continue
        digest.update(json.dumps(info[key], sort_keys=True).encode())
    for row in info["positions"]:
        if row[0] in ("grate", "tactile", "lamp"):
            # Five lamp bases now rest at deck height. Compare their XY only.
            digest.update(json.dumps(row[:3] if row[0] == "lamp" else row).encode())
    return digest.hexdigest()


def check():
    info = json.loads((data / "island.json").read_bytes())
    with (plans / "grove.csv").open(encoding="utf8") as fp:
        palms = list(csv.DictReader(fp))
    assert len(palms) == len(info["grove"]) == 685
    for row, (_, x, _, y, _, width, height) in zip(palms, info["grove"]):
        assert (x, y, width * 8) == tuple(map(float, row.values()))
        assert 5 <= height * 8 <= 11
    counts = Counter(row[0] for row in info["positions"])
    for key, count in dict(bayg=6, bayh=2, solcan=6, cport_w=4, palm=96, tactile=14, grate=8).items():
        assert counts[key] == count, (key, counts[key])
    plaza = json.loads((plans / "square.json").read_bytes())
    assert [[x, y] for x, _, y in info["chimes"]] == plaza["poles"]
    fronts = json.loads((plans / "fronts.json").read_bytes())
    assert len(fronts) == len({row[0] for row in fronts}) == 65
    assert {row[0] for row in fronts if row[-1] == "sample"} == {12102, 12157, 12109}
    # Keep the original b45da5c plan independently of driveway grades and parked poses.
    assert road_digest(data, planar=True) == "46e74a4df125b5d5c04f914318f7ed2c8e7234844a1650646528e5a1944ab2db", "Lane or driveway plan changed"
    assert road_digest(data) == "e592d1365bd3be14ea41cc943ee3385bc53bc9c92e3f350c8d01d7ef2b866634", "Check parking grades and poses"
    print("Shell Island survey passed")


if __name__ == "__main__":
    check()
