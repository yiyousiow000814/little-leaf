"""Append #740's three-city table after the original 61 surveyed signals."""
import csv
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import signal_moves as old

REV = "f8a58fa9"
ROOT = Path("docs/design/godot3d/homes/signal8/width")
PLACES = old.pl / "signal_moves.json"
DISTRICTS = {"小叶镇": "leaf", "枫林城": "maple", "灯河港": "fogport"}


def fetch(rel):
    return subprocess.check_output(
        ["git", "-c", "gc.auto=0", "show", REV + ":docs/design/world/codex/" + rel]
    )


def design():
    table = json.loads(fetch("共用/红绿灯/三处用哪一款.json"))["红绿灯"]
    assert len(table) == 87 and not any(r["新加"] for r in table)
    mapped = set()
    for city in DISTRICTS:
        for rec in json.loads(fetch(city + "/地图/小物件.geojson"))["features"]:
            prop = rec["properties"]
            if prop["kind"] in ("signal", "walksig"):
                mapped.add((city, *rec["geometry"]["coordinates"], prop["rot_y"], prop["style"]))
    assert mapped == {(r["地方"], *r["点"], r["朝"], r["款"]) for r in table}
    return dict(enumerate(table, 62))


OFFSETS = json.loads((old.pl/"signal_offsets.json").read_bytes())


def delta(path, off, count):
    """Resolve a known packet variant only. Reject any unmeasured size."""
    change = OFFSETS.get(path, {}).get(str(off))
    if not change or count == change[0]:
        return count, 0
    assert count == change[1], (path, off, count)
    return change[0], change[2]


def find_cuts(site, rows):
    op = {(i, j): p for i, row in site.items() for j, p in enumerate(row["换掉"])}
    assert len(op) == 141
    ph = old.phases(op, site, rows, DISTRICTS.values())
    found = old.rods(rows, op, ph, DISTRICTS.values())
    # The atlas splits these two heads at adjacent cell boundaries.
    # Retain neighbouring signs and every triangle outside each old post.
    for key, pieces in {
        (68, 1): [(1998697, 0, 54), (2114347, 302, 4)],
        (132, 0): [(2876809, 0, 26), (2799671, 0, 58)],
    }.items():
        slug = DISTRICTS[site[key[0]]["地方"]]
        path = f"town/{slug}/town_traffic00.bin"
        found[key] = []
        for off, first, n in pieces:
            batch = rows[slug, path, off, 0]
            first += delta(path, off, len(batch))[1]
            found[key].append([path, off, len(batch), first, n, batch[first:first+n]])
    cuts = old.validate_cuts(op, ph, found, 54*84 + 87*58)
    for path, batches in cuts.items():
        for off, batch in batches.items():
            batch[0], shift = delta(path, off, batch[0])
            for span in batch[1]:
                span[0] -= shift
                assert 0 <= span[0] <= batch[0] - span[1]
    return cuts, ph


def surfaces(out, rows):
    layers = {}
    for slug in DISTRICTS.values():
        src = old.game / "town" / slug / "streets.json"
        for ix, stream in enumerate(json.loads(src.read_bytes())["streams"]):
            path = src.with_name(f"streets{ix:02}.bin")
            with path.open("rb") as fp:
                for key, _ in stream:
                    layers[slug, path.relative_to(old.game).as_posix(), fp.tell()] = key
                    for _ in range(4):
                        fp.read(4)
                        fp.seek(int.from_bytes(fp.read(4), "little"), 1)
                assert fp.tell() == path.stat().st_size
    # Station Street uses authored paving instead of district triangles.
    for src in sorted(out.glob("paving_*.bin")) + sorted(out.glob("joint_*.bin")):
        v = np.fromfile(src, "<f4").reshape(-1, 3, 6)
        k = ("leaf", src.name, 0)
        layers[k] = "Sidewalk"
        rows[(*k, 0)] = v[:, :, :3]
    assert any(k[1]=="paving_W1.bin" for k in layers)
    return layers


def build(out):
    site = design()
    rows = old.read(out)
    cuts, phases = find_cuts(site, rows)
    layers = surfaces(out, rows)
    targets = {i: r["点"] for i, r in site.items()}
    with (ROOT / "suggest.csv").open(encoding="utf-8-sig") as fp:
        for row in csv.DictReader(fp):
            i = int(row["id"])
            assert targets[i] == [float(row["old_x"]), float(row["old_z"])]
            targets[i] = [float(row["x"]), float(row["z"])]
    result = old.heights(rows, targets, layers)
    doc = json.loads(PLACES.read_bytes())
    assert len(doc["sites"]) in [61,148]
    doc["sites"] = doc["sites"][:61]
    doc["cuts"].update(cuts)
    with (ROOT / "phase.csv").open("w", encoding="utf-8-sig", newline="") as fp:
        writer = csv.writer(fp, lineterminator="\n")
        writer.writerow(["id", "idx", "x", "z", "lens_x", "lens_y", "lens_z", "color", "type"])
        for key, r in sorted(phases.items()):
            writer.writerow([*key, *r])
    for i, row in site.items():
        x,z = targets[i]
        pavement = [y for y, layer in result[i] if layer == "Sidewalk"]
        assert pavement, (i, result[i])
        doc["sites"].append([x,max(pavement),z,row["朝"],row["款"]])
    body = (json.dumps(doc, ensure_ascii=False, separators=(",", ":"))+"\n").encode()
    if PLACES.read_bytes()!=body:
        temp = PLACES.with_suffix(".tmp")
        temp.write_bytes(body)
        temp.replace(PLACES)
    print("signals", len(doc["sites"]), "removed", len(phases),
          "batches",sum(len(d) for d in cuts.values()))


if __name__ == "__main__":
    build(Path(sys.argv[1]))
