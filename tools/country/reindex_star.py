"""Refresh only the Star house cells after tools/town/star.py. Dry run by default.

Run with --write after baking the exteriors. A second dry run must be identical.
Keep path IDs stable for every other layer, including the railway junction patches.
"""
import argparse
from collections import Counter
import json
import struct
import zlib

import places

HOUSE = 'town/star/houses'
RECORD = struct.Struct('<4i')


def rebuild(index, atlas):
    paths, towns = json.loads(zlib.decompress(index[8:]))
    old, rest = [], []
    for row in towns['star'][4]:
        (old if row[6] == 0 else rest).append(row)
    start, end = old[0][7], rest[0][7]
    # All Star houses occupy one run. Reject a future format change rather
    # than reinterpreting tree packets, junction overlays or neighbouring cells.
    next_at = start
    for row in old:
        assert row[7] == next_at
        refs_at = row[7] + row[8]
        next_at = refs_at + row[9] * RECORD.size
        for slot, *_ in RECORD.iter_unpack(atlas[refs_at:next_at]):
            assert paths[slot][0].startswith(HOUSE)
    assert next_at == end

    star = places.ROOT / 'town/star'
    files, cells, count, hulls, skipped = places.index(star / 'earth.json', houses_only=True)
    assert not skipped and count == hulls == len(places.read_json(star / 'houses.json')['anchors'])
    slots = {name: i for i, (name, _) in enumerate(paths) if name.startswith(HOUSE)}
    assert slots.keys() <= files.keys(), 'retired a house volume, use the full places.py rebake'
    for name, length in files.items():
        if name not in slots:
            slots[name] = len(paths)
            paths.append([name, length])
        paths[slots[name]][1] = length

    replacement = bytearray()
    rows = []
    faces = Counter()
    for kind, bounds, records, lod in cells:
        assert kind == 0 and lod
        offset = start + len(replacement)
        replacement.extend(lod)
        for name, pos, mat, n in records:
            replacement.extend(RECORD.pack(slots[name], pos, mat, n))
            faces[mat] += n
        rows.append(bounds + [kind, offset, len(lod), len(records), sum(r[3] for r in records)])
    print('triangles per material', dict(sorted(faces.items())))

    delta = len(replacement) - (end - start)
    result = atlas[:start] + bytes(replacement) + atlas[end:]
    towns['star'][2:] = [count, hulls, rest]
    for *_, region in towns.values():
        for row in region:
            assert not start <= row[7] < end
            if row[7] >= end:
                row[7] += delta
    towns['star'][4] = rows + rest
    return places.encode([paths, towns]), result


def verify(before, after):
    old_index, old_data = before
    new_index, new_data = after
    paths, towns = json.loads(zlib.decompress(old_index[8:]))
    updated, current = json.loads(zlib.decompress(new_index[8:]))
    assert list(towns) == list(current)
    for i, entry in enumerate(paths):
        if not entry[0].startswith(HOUSE):
            assert entry == updated[i]
    for slug, district in towns.items():
        region = current[slug]
        assert district[:4] == region[:4]
        for old, new in zip(district[4], region[4], strict=True):
            if slug == 'star' and old[6] == 0:
                assert new[6] == 0
                continue
            assert old[:7] == new[:7] and old[8:] == new[8:]
            if old[6] == 3:
                size = 8 + struct.unpack_from('<I', old_data, old[7] + 4)[0]
            else:
                size = old[8] + old[9] * RECORD.size
            assert old_data[old[7]:old[7]+size] == new_data[new[7]:new[7]+size]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    targets = [places.OUT / name for name in ('index.bin', 'atlas.bin')]
    original = [file.read_bytes() for file in targets]
    rebuilt = rebuild(*original)
    verify(original, rebuilt)
    print('Other districts, street overlays and trees match.')
    for path, old, new in zip(targets, original, rebuilt):
        state = 'unchanged'
        if old != new:
            state = 'would update'
            if args.write:
                path.write_bytes(new)
                state = 'updated'
        print(path.name, state, len(old), '->', len(new))
