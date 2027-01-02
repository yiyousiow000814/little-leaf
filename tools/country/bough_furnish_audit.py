"""Check that every story row has a surveyed place and every baked surface is loadable."""
from collections import Counter
import csv
import json
import zlib

import numpy as np
import shapely as sh

from bough_furnish_marks import DOCS, OBJECTS, OUT, homes


def main():
    records = json.loads((OUT/'furnish_marks.json').read_bytes())
    bank = (OUT/'furnish_marks.bin').read_bytes()
    with (DOCS/'marks.csv').open(encoding='utf8') as book:
        notes = iter(csv.DictReader(book))
        layers = Counter()
        details = Counter()
        beyond = set()
        cursor = 0
        peak = (0, '')
        for group, house in homes():
            identifier = str(house['编号'])
            if house['编号'] not in OBJECTS:
                assert identifier not in records
                continue
            note = next(notes)
            assert (group, identifier, OBJECTS[house['编号']]) == (note['group'], note['house'], note['item'])
            details[group] += 1
            assert len(records[identifier]) == 1
            subtotal = 0
            for key, offset, size, expected, count in records[identifier]:
                assert key=='extra' and offset == cursor and count > 0
                cursor += size
                raw = zlib.decompress(bank[offset:cursor])
                assert len(raw) == expected == 120 * count
                values = np.frombuffer(raw, '<f4')
                assert np.isfinite(values).all()
                xyz = values[:9*count].reshape(-1,3)
                normals = values[9*count:18*count].reshape(-1,3)
                assert np.allclose(np.linalg.norm(normals,axis=1),1.,atol=1.e-4)
                assert np.all((values[18*count:]>=0.) & (values[18*count:]<=1.))
                indoor = np.zeros(len(xyz),dtype=bool)
                for level in house['里面']:
                    contour = sh.Polygon(level['里面的边']).buffer(.258)
                    indoor |= ((xyz[:,1] > level['底']-.035) &
                               (xyz[:,1] < level['底']+level['层高']+.11) &
                               sh.contains_xy(contour, xyz[:,0], xyz[:,2]))
                if not indoor.all():
                    beyond.add(identifier)
                layers[key] += count
                subtotal += count
            peak = max(peak, (subtotal, identifier))
        assert next(notes,None) is None and cursor == len(bank)
    assert not beyond, beyond
    assert len(records)==len(OBJECTS)==sum(details.values())==12
    print('ELDER_MARKS_SOURCE PASS',layers,details,'peak',peak,'outdoors',sorted(beyond))


if __name__ == '__main__':
    main()
