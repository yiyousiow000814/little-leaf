"""Validate both sets of Godot walks included in this folder."""
import csv
import gzip
import json
from math import dist
from pathlib import Path

here = Path(__file__).parent


def read(file):
    with file.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def inspect(folder):
    routes = json.loads((folder / 'routes.json').read_bytes())
    done = set()
    with gzip.open(folder / 'paths.jsonl.gz', 'rt', encoding='utf8') as f:
        for line, request, row in zip(f, routes, read(folder / 'walk.csv'), strict=True):
            area, ident, visits, _, seq = json.loads(line)
            key = area, str(ident)
            assert key == (row['area'], row['id']) == (request['slug'], str(request['id'])), key
            assert key not in done and row['result'] == 'pass' and row['stage'] == 'return', key
            assert 0 < len(visits) == int(row['reached']) == int(request['storeys']) == int(row['storeys']), key
            assert sorted(set(visits)) == visits and 0 <= visits[0] <= visits[-1] < len(seq), key
            assert dist(seq[0], seq[-1]) <= .0101, key
            for a, b in zip(seq, seq[1:]):
                assert dist(a[::2], b[::2]) <= .053 and abs(a[1] - b[1]) <= .29701, key
            done.add(key)
    return done


if __name__ == '__main__':
    keys = lambda rows: {(r['area'], r['id']) for r in rows}
    table = read(here / 'walk-lamps.csv')
    earlier = read(here.parent.parent / 'round26/route/walk-lamps.csv')
    restored = inspect(here / 'restored')
    live = inspect(here / 'live')
    assert len(table) == len(keys(table)) == 6978
    assert keys(table) - keys(earlier) == restored and len(restored) == 317
    assert len(live) == 102 and live <= keys(table)
    assert keys(r for r in table if r['lamp'] and float(r['nearest_m']) <= float(r['screen_m'])) <= live
    print('Archived routes', len(table), 'restored', len(restored), 'replayed', len(live))
