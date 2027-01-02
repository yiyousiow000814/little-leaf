"""Rebake #740 4e1b9fef's revised room layouts without rewriting district banks."""
import json
import struct
import subprocess
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/town'))
from interior_bake import Home
from furnish import items

SOURCES = {
    'snow/4644': '雪山村庄/房子设计/房子/雪檐巷.json',
    'onsen/16681': '雾泉乡/房子设计/公共房子.json',
    'cloud/4829': '云端城市/房子设计/房子/中环.json',
}


def build():
    data = bytearray()
    directory = {}
    catalog = json.loads((ROOT / 'game/town/furnish/catalog.json').read_bytes())
    for key, path in SOURCES.items():
        slug, number = key.split('/')
        houses = json.loads(subprocess.check_output(
            ['git', 'show', '4e1b9fef:docs/design/world/codex/' + path], cwd=ROOT))
        house = next(h for h in houses if str(h['编号']) == number)
        layout = items(house)
        assert all(row[0] in catalog for row in layout[0])
        if slug == 'cloud':
            assert sum('小圆桌椅' in row[0] for row in layout[0]) == 3
        if slug == 'onsen':
            assert sum(row[0].startswith('厕所小间') for row in layout[0]) == 3
            assert house['里面'][0]['门'][0]['宽'] == 2.
        # No wall or floor changes to the tea room.
        raw = Home(house, slug).export()[0] if slug != 'cloud' else b''
        packed = zlib.compress(raw) if raw else b''
        directory[key] = [layout, len(data), len(packed), len(raw)]
        data.extend(packed)
    index = json.dumps(directory, ensure_ascii=False, separators=(',', ':')).encode()
    (ROOT/'game/terrain/rooms/answers22.bin').write_bytes(
        struct.pack('<I', len(index)) + index + data)


if __name__ == '__main__':
    build()
