"""Bake only the current B19 district and village slots, preserving all other data.

The final release includes the unchanged, already authorized v2 geometry and
direct v3 and v4 geometry. The separate original Oasis and B20 alias banks are retained.
Run with the pinned #740 and #765 objects, or supply the verified source folder.
"""
import hashlib
import json
import struct
import subprocess
import sys
import zlib
from pathlib import Path
from petal_assets import B19, B19_V4, OUT, QA, ROOT, SOURCE, load

CLAY = '0fe5057ae3fbee35075bb8181c4c55dbbcbe3e85'
BASE = 'c98d22acf4e4e2d0f930e11da10cc5da47119a3f'
BASES = {
    'districts.bin': ('bfb9215297c7fe2aba52782a9d0c005d2df332cb46d4f26797aee2b7633b8c15', 36),
    'village.bin': ('237ba6c7c0d0e77699be8246d3791f5acfa7bc3900b79a5359199e638d9fc6ec', 2),
}


def update(bank, selected, expected):
    sha, count = expected
    assert len(selected) == count
    original = subprocess.check_output(['git', 'show', f'{BASE}:game/terrain/petals/{bank}'], cwd=ROOT)
    assert hashlib.sha256(original).hexdigest() == sha
    n, length = struct.unpack_from('<II', original)
    manifest = json.loads(original[8:8+n])
    raw = zlib.decompress(original[8+n:])
    assert len(raw) == length
    result = bytearray()
    held = None
    hold_style = {"village.bin":"小村子_路口和村口_高", "districts.bin":"白鹤城_大街_低"}[bank]
    cursor = 0
    for style, item in manifest.items():
        old_length = sum(48*v+12*t for lod in ('near','far') for _,v,t in item[lod])
        original_chunk = raw[cursor:cursor+old_length]
        cursor += old_length
        if style == hold_style:
            # The unresolved IDs retain their exact shipped geometry and emitter.
            held = (item, original_chunk)
        if style not in selected:
            result.extend(original_chunk)
            continue
        row = selected[style]
        revision = B19_V4 if style == '小叶镇_墙上' else B19
        if style.startswith('红岩村_'):
            revision = CLAY
        assert row['source_revision'] == revision
        changed = {}
        for lod, folder in [('near', '模型/'), ('far', '模型/远/')]:
            path = folder + style + '.glb'
            if len(sys.argv) > 1:
                glb = (Path(sys.argv[1])/path).read_bytes()
            else:
                glb = subprocess.check_output(['git','show',f'{revision}:{SOURCE}{path}'],cwd=ROOT)
            assert hashlib.sha256(glb).hexdigest() == row[lod+'_sha256']
            lights, parts = load(glb, changed)
            assert item['lights'] == lights == row['lights'] and changed['lift'] == item['lift'] == row['lift']
            assert changed.setdefault('lights', lights) == lights
            assert [p[0] for p in parts] == row[lod+'_materials']
            changed[lod] = []
            for mat, fields, faces in parts:
                changed[lod].append([mat, len(fields[0]), len(faces)])
                for array in fields + [faces]:
                    result.extend(array.tobytes())
            assert sum(r[2] for r in changed[lod]) == row[lod+'_triangles']
        manifest[style] = changed
    assert cursor == length and selected.keys() <= manifest.keys()
    preserved = len(manifest)-len(selected)
    assert held is not None
    manifest["b19_hold:"+hold_style] = held[0]
    result.extend(held[1])
    meta = json.dumps(manifest,ensure_ascii=False,separators=(',',':')).encode()
    payload = struct.pack('<II', len(meta), len(result)) + meta + zlib.compress(result,7)
    target = OUT/bank
    temp = target.with_suffix('.tmp')
    temp.write_bytes(payload)
    temp.replace(target)
    print(bank, 'updated B19 pairs:',len(selected),'preserved:',preserved,'held alias:',int(held is not None))


def main():
    rows = json.loads((QA/'b19_district_source.json').read_bytes())
    assert len(rows) == 38
    assert len({r['style'] for r in rows}) == 38
    assert not any(r['style'].startswith('沙漠绿洲') for r in rows)
    for bank, expected in BASES.items():
        update(bank, {r['style']:r for r in rows if r['bank']==bank}, expected)


if __name__ == '__main__':
    main()
