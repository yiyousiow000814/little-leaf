"""Read the street batches of a town, for snow_paint.py and snow_film.py."""
from pathlib import Path
import json, struct, zlib

ROOT = Path(__file__).resolve().parents[2] / 'game'


def chunk(f):
    size, packed = struct.unpack('<II', f.read(8))
    return zlib.decompress(f.read(packed)) if packed else b''


def batches(slug):
    for layer in ('streets', 'earth'):
        info = json.loads((ROOT / f'town/{slug}/{layer}.json').read_text())
        for j, stream in enumerate(info['streams']):
            path = f'town/{slug}/{layer}{j:02d}.bin'
            with open(ROOT / path, 'rb') as f:
                for row in stream:
                    at = f.tell()
                    raw = [chunk(f) for _ in range(4)]
                    yield row[0], path, at, raw
