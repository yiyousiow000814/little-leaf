"""Verify the baked Xingchuan coverage against PR #740, not just nonzero files."""
from pathlib import Path
import sys,json,struct,zlib
from collections import Counter

def get(path):
    return json.loads(path.read_bytes())


def validate(base):
    root=Path(__file__).resolve().parents[2]/'game'/'town'
    folder=root/'star'
    anchors=get(folder/'houses.json')['anchors']
    district=base/'星川'/'地图'
    source=get(district/'房子.geojson')['features']
    mapped={r['properties']['id'] for r in source if r['properties'].get('place')=='星川'}
    actual=set(map(int,anchors))
    for split in [6971,18258]:
        assert {10*split+1,10*split+2}<=actual
        actual-={10*split+1,10*split+2}
        actual.add(split)
    assert {13307,1330702,13404,13405,13406}<=actual
    actual-={1330702,13404,13405,13406}
    assert actual==mapped, (mapped-actual,actual-mapped)
    fit=get(root/'furnish'/'star.json')
    models=get(root/'furnish'/'catalog.json')
    refs=Counter()
    drapes=0
    with (root/'furnish'/'star.bin').open('rb') as fp:
        for offset,length,total in fit.values():
            fp.seek(offset)
            data=zlib.decompress(fp.read(length))
            assert len(data)==total
            rows,panels=json.loads(data)
            refs.update(p[0] for p in rows)
            drapes+=len(panels)
    assert not refs.keys()-models.keys()
    assert get(root/'furnish'/'regions.json')['star']==sorted({face for key in refs for face in models[key][6]})
    with (root/'interior_data'/'star.bin').open('rb') as fp:
        entries=json.loads(fp.read(struct.unpack('<I',fp.read(4))[0]))
        start=fp.tell()
        assert {e[0] for e in entries}==fit.keys()
        for e in entries:
            assert e[1:4]==anchors[e[0]][:3],e[0]
            fp.seek(start+e[8])
            data=zlib.decompress(fp.read(e[9]))
            assert len(data)==e[10]
            head=struct.unpack_from('<I',data)[0]
            groups=json.loads(data[4:4+head])[0]
            assert head+4+sum(groups)*80==len(data)
    decks=get(folder/'ornaments.json')
    assert len(get(folder/'plaza.json'))==15 and len(get(folder/'marks.json')['icons'])>=50
    assert get(folder/'streets.json')['path_stairs']['version']==2
    print('city ids',len(mapped),'anchors',len(anchors),'interior plans',len(entries))
    print('floors, rooms, openings, steps:',[sum(e[k] for e in entries) for k in range(11,15)])
    print('furniture',sum(refs.values()),'models',len(refs),'drapes',drapes)
    print('street sets',sum(decks['scenery'].values()),'posts',decks['posts'])


if __name__=='__main__':
    validate(Path(sys.argv[1]))
