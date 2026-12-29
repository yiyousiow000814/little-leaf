"""Refresh just Xingchuan after changing its houses*.bin and interior_data.

python tools/country/star_entries.py MAP_ROOT ENTRY_CLIP_LIBRARY ENTRY_PROBE_LIBRARY [--write]
python tools/country/entry.py --verify
godot --headless --path game --script ../tools/country/star_entries.gd

Uses the existing entry_clip.cpp and entry_probe.cpp shared libraries. The
default mode runs the entire bake under a disposable path and verifies it
against the checked-in overlays. Includes only the street lips under flagged
entries. No changes to the road layout or to elevations of the houses.
"""
import argparse
from collections import Counter
import ctypes
import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory

import entry
import entry_audit
import entry_finish
import star_sills


def check_other_banks():
    # These banks also hold offsets. If another pass ever edits a house
    # stream, rebuilding the door bank alone is insufficient.
    for stem in ('corridors', 'passage', 'yard_fix', 'library'):
        path = entry.out.parent / (stem + '.bin')
        with path.open('rb') as fp:
            _, records = json.loads(fp.read(struct.unpack('<I', fp.read(4))[0]))
        for name in records:
            if name.startswith('town/star/houses'):
                raise ValueError(('rebuild dependency', stem, name))


def bake(root, clip, probe, work):
    check_other_banks()
    doors, missing = entry.extract(root, 'star')
    # 1330702 is the station's upper lobby. Its connection is verified by
    # tower_lift_check.gd, not an invented door at street level.
    if set(entry.interiors('star')) - doors.keys() != {'1330702'} or missing != {'no_gate': 1}:
        raise ValueError(('unexpected entrances', missing))
    raw, fixed = work / 'raw', work / 'fixed'
    raw.mkdir()
    row = entry.bake_region('star', doors, clip, raw)
    (raw / 'ledger.json').write_bytes(json.dumps([row]).encode())
    before = entry_audit.region('star', probe, root, raw)
    (work / 'star.json').write_bytes(json.dumps(before).encode())
    entry_finish.fix(raw, fixed, work, clip)
    after = entry_audit.region('star', probe, root, fixed)
    blocked = [r for r in after if r[5][2] or r[6][2]]
    if blocked:
        raise ValueError(('entrance conflicts', len(blocked), blocked[:3]))
    types = Counter()
    for _, _, gate, style, moving, *_ in after:
        if not style:
            raise ValueError(('no matching design', gate))
        if ' / ' in style:
            # The inner glass panels of roller-shutter shops slide apart.
            expected = 0 if style.endswith('往里开') else 3
            if not moving or gate[8] != expected:
                raise ValueError(('missing panel or wrong motion', gate, style))
            types[expected] += 1
    print('Ordinary doors:', types[0], 'inward,', types[3], 'paired sliders')
    return fixed


def publish(folder, write):
    old, _ = entry_audit.decode(entry.out / 'star.bin')
    new, door_packets = entry_audit.decode(folder / 'star.bin', True)
    if Counter(tuple(x[:8]) for x in old) != Counter(tuple(x[:8]) for x in new):
        raise ValueError('survey changed, inspect street gates before replacing')
    ledger = entry.out / 'ledger.json'
    rows = json.loads(ledger.read_bytes())
    record, = json.loads((folder / 'ledger.json').read_bytes())
    prior, = [row for row in rows if row[0] == 'star']
    rows[rows.index(prior)] = record
    blob = (folder / 'star.bin').read_bytes()
    sills = star_sills.build(new, door_packets)
    if write:
        star_sills.TARGET.write_bytes(sills)
        (entry.out / 'star.bin').write_bytes(blob)
        ledger.write_bytes((json.dumps(rows, indent=1) + '\n').encode())
        print('Updated', record)
    elif (prior != record or blob != (entry.out / 'star.bin').read_bytes()
          or sills != star_sills.TARGET.read_bytes()):
        raise SystemExit('Different from checked-in entrance data. Use --write after review.')
    else:
        print('Reproduced', record)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('clip', type=Path)
    parser.add_argument('probe', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    with TemporaryDirectory(prefix='star-doors-') as temp:
        folder = bake(args.root, ctypes.CDLL(str(args.clip.resolve())),
                      ctypes.CDLL(str(args.probe.resolve())), Path(temp))
        publish(folder, args.write)
