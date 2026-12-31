"""Pack surveyed GLBs and the authored material recipes from #740."""
import json
import struct
import sys
import zlib
from pathlib import Path

from petal_assets import load, OUT, STYLES


def build(source):
    added = {}
    data = bytearray()
    for model in sorted((source/"模型").glob("*.glb")):
        style = model.stem
        if style in STYLES or style.startswith("小村子_路口和村口_"):
            continue
        info = added[style] = {}
        for lod, path in [("near", model), ("far", model.parent/"远"/model.name)]:
            lights, parts = load(path.read_bytes(), info)
            assert info.setdefault("lights", lights) == lights and lights
            info[lod] = []
            for material, fields, faces in parts:
                info[lod].append([material, len(fields[0]), len(faces)])
                for a in fields+[faces]:
                    data.extend(a.tobytes())
    header = json.dumps(added, ensure_ascii=False, separators=(",",":")).encode()
    (OUT/"districts.bin").write_bytes(struct.pack("<II", len(header), len(data))+header+zlib.compress(data, 7))
    print(len(added), "additional models")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
