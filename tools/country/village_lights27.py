"""Locate the 83 existing street lights in seven wheat villages, #740 6559126a.

Run after the lamp survey: python tools/country/village_lights27.py <Round27>.
The original mesh stream is not rewritten. Supply village27.json to the shared
world-lamp move baker. Props contains the pole, foot, cap and all four ribs.
PorchLight contains the glass, separately from other lit village props.
"""
import argparse
import json
from pathlib import Path

import numpy as np

from places import ROOT, read, read_json, sources

# tools/wheat/bake.py. Frame.rod emits two side + one cap triangle per side.
PARTS = {
    "Props": [(24, "425956"), (21, "475356"), (21, "40514a"), (84, "374844")],
    "PorchLight": [(21, "ffd682")],
}


def starts_for(key, colors):
    colors = np.rint(colors.reshape(-1, 3, 4)[:, 0, :3] * 255).astype(np.uint8)
    recipe = np.array([tuple(bytes.fromhex(color)) for count, color in PARTS[key]
                       for _ in range(count)], dtype=np.uint8)
    match = (colors == recipe[0]).all(axis=1)
    heads = np.flatnonzero(match & ~np.r_[False, match[:-1]])
    if key == 'PorchLight':
        ends = np.flatnonzero(match & ~np.r_[match[1:], False]) + 1
        heads = [i for start, end in zip(heads, ends) for i in range(start, end, len(recipe))]
    return [int(i) for i in heads if np.array_equal(colors[i:i+len(recipe)], recipe)]


def find(path, moves):
    records = read_json(path)
    slug = path.parent.name
    lamps = {int(v[10]): np.array(v[:3]) for v in moves.values() if v[6] == slug}
    assert len(lamps)
    layer, binary, blocks, header = next(sources(path, records))
    source = binary.relative_to(ROOT).as_posix()
    assert layer == "village"
    out = []
    with binary.open('rb') as fp:
        for _ in range(header):
            read(fp, False)
        for key, total in blocks:
            if key not in PARTS:
                for _ in range(3):
                    read(fp, False)
                continue
            offset = fp.tell()
            vertices = read(fp).reshape(-1, 3, 3)
            read(fp, False)
            colors = read(fp)
            assert total == len(vertices)
            starts = starts_for(key, colors)
            count = sum(n for n, _ in PARTS[key])
            # Centre of the cap on the first rod, not the asymmetric AABB
            # of the seven-sided glass. Coordinates round to < 1 mm in XZ.
            centres = np.array([vertices[i+2, 2] for i in starts])
            print(slug, key, len(starts), records["fixtures"]["lamp"])
            assert len(starts) == records["fixtures"]["lamp"]
            top = 3.24 if key == "Props" else 3.659
            for ident, base in lamps.items():
                matches = np.flatnonzero(np.linalg.norm(centres[:, [0, 2]] - base[[0, 2]], axis=1) < .002)
                assert len(matches) == 1, (source, key, ident)
                index = matches[0]
                start = starts[index]
                actual, = (h - 3.31 for x, h, z in records['lights'] if (x, z) == (base[0], base[2]))
                assert abs(centres[index, 1] - top - actual) < .001, (source, ident, key, centres[index], base)
                out.append([source, offset, total, start, count, ident])
    assert len(out) == len(PARTS)*len(lamps)
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    root = parser.parse_args().root
    moves = read_json(root / "Lamps/moved.json")
    rows = []
    for p in sorted((ROOT / 'wheat').rglob('village.json')):
        rows.extend(find(p, moves))
    assert not any(v[6] == "shell" for v in moves.values())
    assert len(rows) == 166 and {11846, 13014} <= {r[5] for r in rows}
    (root / 'village27.json').write_text(json.dumps(sorted(rows)), encoding='utf8')


if __name__ == "__main__":
    main()
