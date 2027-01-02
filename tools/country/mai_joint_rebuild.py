#!/usr/bin/env python3
"""Offline review checkout only. Rebuild exact native Maiqiu bank, never push."""
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import struct
import zlib

BASE = "aafa68981f3477ea0dcb31714bd932a5a1669150"
OLD_PATH = "game/terrain/places/maiqiu_batch2_paving.bin"
BANK = (10848445, "347dac9b25ee943c6baf05d0838147fa75fcee7c",
        "86f5d13aa1215959f3b02aeb5e199185c2771eedb7574e94dd6125fc39b90d6a")
MANIFEST = ("c3e28235c5f359d3f231f4b3c308d1615194b6e7",
            "88e5fe5e0919c55f797432735021c84104090193837934e83bf33cada10759a5")
PRIOR = ("cb578f97663bc03c23e69be70937e03d5e57c031",
         "6022ac58d45dca282544e4789643aea6724d4a6b11db0de1e5a21ee0bcf02697")

def digests(path):
    n = path.stat().st_size
    git = hashlib.sha1(f"blob {n}\0".encode())
    sha = hashlib.sha256()
    with path.open("rb") as f:
        while chunk := f.read(1 << 20):
            git.update(chunk)
            sha.update(chunk)
    return n, git.hexdigest(), sha.hexdigest()

def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("--godot", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[2]
    game = repo / "game"
    out = args.out.resolve()
    godot = args.godot.resolve()
    if out.exists():
        raise SystemExit("HOLD: output path must be new")
    version = subprocess.check_output([str(godot), "--version"], text=True).strip()
    if not version.startswith("4.6.3.stable.official.7d41c59c4"):
        raise SystemExit("HOLD: exact Godot 4.6.3 official toolchain required: " + version)
    prior = game / "terrain/places/mai_joint_prior_paving.bin"
    temporary = not prior.exists()
    try:
        if temporary:
            with prior.open("xb") as f:
                subprocess.run(["git", "-C", str(repo), "show", f"{BASE}:{OLD_PATH}"],
                               stdout=f, check=True)
        if digests(prior)[1:] != PRIOR:
            raise SystemExit("HOLD: wrong aafa prior pavement bank")
        cmd = [str(godot), "--headless", "--path", str(game), "--script",
               "res://terrain/places/mai_joint_bake.gd", "--", str(out)]
        subprocess.run(cmd, check=True)
        if digests(out / "mai_joint_snapshot.bin") != BANK:
            raise SystemExit("HOLD: independently rebuilt bank differs")
        if digests(out / "mai_joint_snapshot.json")[1:] != MANIFEST:
            raise SystemExit("HOLD: independently rebuilt manifest differs")
        checked = 0
        audit = json.loads((Path(__file__).parent / "mai_joint_expected_ordinals.json").read_text("utf-8"))
        for page, rows in audit["pages"].items():
            for label, expected in rows.items():
                b = (out / "qa-ordinals" / f"{page}-{label}.i32.deflate").read_bytes()
                count = struct.unpack("<I", b[:4])[0]
                raw = zlib.decompress(b[4:])
                if len(raw) != count * 4 or count != expected["count"] or hashlib.sha256(raw).hexdigest() != expected["sha256"]:
                    raise SystemExit(f"HOLD: original ID stream differs: {page} {label}")
                checked += 1
        print(f"MAI JOINT REBUILD EXACT bank + manifest + {checked} original ID streams")
    finally:
        if temporary and prior.exists():
            prior.unlink()
if __name__ == "__main__":
    main()
