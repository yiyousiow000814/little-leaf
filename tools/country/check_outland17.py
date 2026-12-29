"""Compare the packed outland room and door data to the pre-cleanup snapshot."""
from pathlib import Path
from collections import Counter
import json
import struct
import subprocess
import zlib

BASE = 'a2690357'
ROOT = Path(__file__).resolve().parents[2]
SHELLS = 'game/terrain/outland/'
ROOMS = 'game/town/interior_data/outland.bin'


def read(file, old):
    if old:
        return subprocess.check_output(['git','-c','gc.auto=0','show',f'{BASE}:{file}'],cwd=ROOT)
    return (ROOT/file).read_bytes()


def unpack(data):
    end = 4 + int.from_bytes(data[:4], 'little')
    return json.loads(data[4:end]), memoryview(data)[end:]


def rooms(old):
    index, packed = unpack(read(ROOMS,old))
    for row in index:
        loc, size, length = row[8:11]
        blocks = zlib.decompress(packed[loc:loc+size])
        assert len(blocks) == length
        (counts, contacts, lights, hinges), mesh = unpack(blocks)
        assert sum(counts)*80 == len(mesh)
        objects = []
        for n in counts:
            objects.append([bytes(mesh[a:a+80]) for a in range(0, n*80, 80)])
            mesh = mesh[n*80:]
        shapes = [i if len(i)==5 else (i[0], objects[i[0]][i[1]]) for i in contacts]
        yield row[0], (row[:8]+row[11:], shapes, lights, hinges, objects)


def shell(old):
    data = json.loads(read(SHELLS+'index.json',old))
    packed = read(SHELLS+'shells.bin',old)
    rebates = json.loads(read(SHELLS+'rebates.json',old))
    contacts, hinges = {}, {}
    for house,(address,_,_) in data['streams'].items():
        hinges[house] = [g[:7]+[v[:3] for v in g[7]] for g in data['doors'][house]]
        if str(address) not in rebates:
            continue
        size, length = struct.unpack_from('<II', packed, address)
        vertices = zlib.decompress(packed[address+8:address+8+length])
        count, *records = rebates[str(address)]
        assert size == len(vertices) == 12 * count
        contacts[house] = [
            vertices[j*12:(j+108)*12] if isinstance(j,int) else
            [vertices[k*12:(k+36)*12] for k in j] for j in records
        ]
    assert len(contacts)==len(rebates)==447
    return data['anchors'], hinges, contacts


def main():
    for key in ['outland.json','outland.bin']:
        f = 'game/town/furnish/'+key
        assert read(f,True)==read(f,False)
    old, new = dict(rooms(True)), dict(rooms(False))
    assert old.keys()==new.keys() and len(old)==546
    changed = removed = 0
    for k, (meta, bodies, lights, doors, objects) in new.items():
        assert (meta,bodies,lights,doors) == old[k][:4], k
        for i, rows in enumerate(objects):
            before = old[k][4][i]
            assert not Counter(rows)-Counter(before), (k,i)
            removed += len(before)-len(rows)
        changed += int(objects!=old[k][4])
    anchors,hinges,contacts = shell(False)
    assert shell(True) == (anchors,hinges,contacts)
    assert len(anchors)==546 and sum(map(len,hinges.values()))==496
    print('Houses',len(old),'changed interiors',changed,'removed primitives',removed)
    print('Static contacts',sum(len(r[1]) for r in new.values()),
          'lights',sum(len(r[2]) for r in new.values()),'interior doors',sum(len(r[3]) for r in new.values()))
    print('Rebated shells',len(contacts),'exterior doors',sum(map(len,hinges.values())))


if __name__ == '__main__':
    main()
