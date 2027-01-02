"""Check #740's approved branch meshes without running the generator."""
from array import array
import csv
import hashlib
import json
from pathlib import Path
import math
import subprocess
import sys
import zlib

REV = "6914b995"
SRC = "docs/design/world/codex/精灵森林/古树/近看/elder_near/"
DEST = Path("game/town/elder_near")
QA = Path(__file__).resolve().parent
rows = subprocess.check_output([
    "git", "-c", "gc.auto=0", "ls-tree", "-rz", REV, SRC
]).decode().split("\0")
sha = []
total = 0
meshes = set()
for row in filter(None, rows):
    info, path = row.split("\t")
    mode, kind, blob = info.split()
    f = DEST / path.removeprefix(SRC)
    raw = f.read_bytes()
    assert mode == "100644" and kind == "blob"
    oid = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    assert oid == blob, f
    sha.append(hashlib.sha256(raw).hexdigest() + "  " + f.as_posix())
    total += len(raw)
    if f.suffix == ".res":
        meshes.add(f.stem)
assert sha == (QA / "source.sha256").read_text(encoding="utf-8").splitlines()
print(f"git-identical: {len(sha)} files, {total} bytes")
blocks = json.loads((DEST / "near.json").read_bytes())["块"]
assert len(blocks) == len(set(b["名"] for b in blocks)) == 231
kit = {f"tuft_{kind}{i}" for kind in ("hi", "lo", "card", "bush") for i in range(4)}
assert meshes == kit | {s for b in blocks for s in b["网格"] if s}
print(f"{len(meshes) - len(kit)} LOD meshes, {len(kit)} leaf templates")
leaf = (DEST / "leaves.bin").read_bytes()
ranges = []
pages = []
for b in blocks:
    assert len(b["网格"]) == len(b["三角"]) == 3
    row = [b["名"], *b["原点"], *b["三角"]]
    for tier in ("簇", "丛"):
        count = 0
        for key, (start, size, n) in b.get(tier, {}).items():
            assert key[0] in "0123" and key[1] in "01"
            data = zlib.decompress(leaf[start:start + size])
            assert len(data) == n * 48
            values = array("f")
            values.frombytes(data)
            if sys.byteorder == "big":
                values.byteswap()
            assert all(map(math.isfinite, values))
            ranges.append((start, start + size))
            count += n
        row.append(count)
    pages.append(row)
ranges.sort()
assert ranges[0][0] == 0 and ranges[-1][1] == len(leaf)
assert all(a[1] == b[0] for a, b in zip(ranges, ranges[1:]))
print("near, mid, far (static triangles), clusters, bushes:", *map(sum, list(zip(*pages))[4:]))
with (QA / "ledger.csv").open("w", encoding="utf-8", newline="") as file:
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(["id", "east", "altitude", "north", "near", "mid", "far", "clusters", "bushes"])
    writer.writerows(pages)
