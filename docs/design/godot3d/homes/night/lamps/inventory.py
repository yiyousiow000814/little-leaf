"""Read-only inventory of approved #740 lamp assets (does not install new styles)."""

import csv
import hashlib
import json
import struct
import subprocess
from pathlib import Path

BASE = "docs/design/world/codex/共用/路灯/款式/模型/"
REV = "f8a58fa9"


def git(*args, payload=None):
    return subprocess.check_output(
        ["git", "-c", "gc.auto=0", "-c", "core.quotePath=false", *args], input=payload
    )


def verify(blob):
    assert struct.unpack_from("<4sII", blob) == (b"glTF", 2, len(blob))
    count = struct.unpack_from("<I", blob, 12)[0]
    scene = json.loads(blob[20 : 20 + count])
    lights = [
        node["extras"] for node in scene["nodes"] if node["name"].startswith("light_")
    ]
    assert lights and all(light["r"] > 0 and light["e"] > 0 for light in lights)
    triangles = sum(
        scene["accessors"][p["indices"]]["count"] // 3
        for mesh in scene["meshes"]
        for p in mesh["primitives"]
    )
    assert triangles > 0
    assert all("name" in m for m in scene["materials"])
    return lights, triangles, hashlib.sha256(blob).hexdigest()


def main():
    names = git("ls-tree", "-r", "--name-only", REV, "--", BASE).decode().splitlines()
    assert len(names) == 126
    blobs = git(
        "cat-file", "--batch", payload="".join(f"{REV}:{n}\n" for n in names).encode()
    )
    i = 0
    inventory = {}
    for name in names:
        j = blobs.index(b"\n", i)
        size = int(blobs[i:j].split()[-1])
        inventory[name[len(BASE) :]] = verify(blobs[j + 1 : j + 1 + size])
        i = j + 2 + size
    styles = sorted(name for name in inventory if "/" not in name)
    cities = {s.split("_")[0] for s in styles}
    assert len(cities) == 21
    for place in cities:
        variants = [s for s in styles if s.startswith(place + "_")]
        assert len(variants) == 3
        assert sorted(
            s[-5] for s in variants if s.endswith(("_低.glb", "_高.glb"))
        ) == ["低", "高"]
    out = Path(__file__).with_name("inventory.csv")
    with out.open("w", encoding="utf8", newline="") as f:
        write = csv.writer(f, lineterminator="\n").writerow
        write(
            [
                "style",
                "near_triangles",
                "far_triangles",
                "lights_y",
                "power_near",
                "power_far",
                "sha256_near",
                "sha256_far",
            ]
        )
        for style in styles:
            a, b = inventory[style], inventory["远/" + style]
            if a[0] != b[0]:
                assert style in {"白鹤城_大街_低.glb", "白鹤城_大街_高.glb"}
                assert len(a[0]) == len(b[0]) == 1
                assert dict(a[0][0], e=b[0][0]["e"]) == b[0][0]
                print(style, "power mismatch", a[0][0]["e"], b[0][0]["e"])
            power = ["/".join(str(e["e"]) for e in lod[0]) for lod in (a, b)]
            write(
                [
                    style[:-4],
                    a[1],
                    b[1],
                    "/".join(str(round(e["p"][1], 5)) for e in a[0]),
                    *power,
                    a[2],
                    b[2],
                ]
            )
    print(len(cities), "families", len(styles), "styles", len(names), "GLBs")


if __name__ == "__main__":
    main()
