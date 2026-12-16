"""Compile Foundation exports to an offline inspection manifest.

Only explicit crop and slot commands are accepted. Never infer a missing
table, a special station layer or an interaction mask from a product name.
"""
import argparse
import hashlib
import io
import json

from PIL import Image
import re
from pathlib import Path

from stage import PIN, SOURCE, git


def check(test, message):
    if not test:
        raise ValueError(message)


def compile_report(report):
    source = report["asset_handoff"]
    offline = report["offline_assets"]
    revision = report["revision"]
    check(re.fullmatch("[0-9a-f]{40}", revision), "Invalid source ID")
    check(source["source_revision"] == offline["source_revision"] == revision, "Mixed reports")
    check(git("rev-parse", revision+":game").decode().strip() == PIN, "Foreign game")
    check(offline["reference_sha256"] == source["reference_sha256"], "Reference mismatch")
    master = git("show", SOURCE+":tools/geometry_qa/master_geometry.json")
    check(hashlib.sha256(master).hexdigest() == offline["reference_sha256"], "Unbound geometry")
    image = git("show", SOURCE+":game/assets/cache/furniture-atlas.png")
    check(hashlib.sha256(image).hexdigest() == offline["png_sha256"], "Stale atlas")
    width, height = offline["size_px"]
    alpha = Image.open(io.BytesIO(image)).getchannel("A")
    check(alpha.size == (width, height), "Wrong dimensions")
    density = offline["texels_per_unit"]
    check(density > 0, "Missing density")
    output = {}
    unknown = []
    slots = []
    crops = {}
    for product, rotations in offline["products"].items():
        commands = source["assets"][product]["part_commands"]
        check(len(rotations) == len(commands) == 4, "Incomplete turns")
        for turn, (parts, sequences) in enumerate(zip(rotations, commands, strict=True)):
            for index, (part, seq) in enumerate(zip(parts, sequences, strict=True)):
                key = f"{product}/{turn}/{index}"
                if seq is None:
                    unknown.append(key)
                    continue
                check(seq and len(seq) == len(part["sequence"]), f"Partial layer order {key}")
                resolved = []
                for name, ref in zip(part["sequence"], seq, strict=True):
                    if set(ref) == {"slot"}:
                        check(ref["slot"] == name, f"Slot order {key}")
                        slots.append([key, len(resolved), name])
                    else:
                        check(set(ref) == {"crop"}, f"Unknown command {key}")
                        crop = ref["crop"]
                        check(crop == name+"/"+str(part["turn"]), f"Layer order {key}")
                        layer = offline["layers"][crop]
                        x, y, w, h = layer["region_px"]
                        check(min(x, y) >= 0 and min(w, h) > 0 and x+w <= width and y+h <= height, crop)
                        check(len(layer["pivot_px"]) == 2 and all(int(n) == n for n in (x, y, w, h)), crop)
                        empty = alpha.crop((x, y, x+w, y+h)).getbbox() is None
                        check(empty == layer["empty"], "Coverage flag "+crop)
                        crops[crop] = {"empty": empty, "rect": layer["region_px"], "pivot": layer["pivot_px"]}
                    resolved.append(ref)
                output[key] = {"anchor": part["anchor"], "bounds": part["bounds"], "sequence": resolved}
    return {"source": revision, "game": PIN, "page": offline["png_sha256"],
            "texels_per_unit": density, "crops": crops, "parts": output,
            "unobserved": unknown, "dynamic": slots, "release": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    compiled = compile_report(json.loads(args.report.read_text(encoding="utf-8")))
    with args.manifest.open("x", encoding="utf-8") as out:
        json.dump(compiled, out, indent=2)
    print({k: len(compiled[k]) for k in ("crops", "parts", "unobserved", "dynamic")})
