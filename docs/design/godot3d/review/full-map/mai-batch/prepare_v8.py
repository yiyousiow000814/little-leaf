"""Prepare A12 v8 walk routes outside the game and check author file identities."""
import argparse
import json
import math
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
SOURCE = 'docs/design/world/codex/麦丘村/'
FILES = {
    '整平/麦丘村/整平.glb': '整平的地/Godot/',
    '整平/麦丘村/整平.json': '整平的地/Godot/',
    '整平/麦丘村/重复件.bin': '整平的地/Godot/',
    '整平/共用/整平场景.gd': '整平的地/Godot/',
    'rooms/place_rooms.gd': '三家里面/模型/',
}


def git(*args):
    return subprocess.check_output(['git', '-C', HERE, *args], text=True, encoding='utf8').strip()


def prepare():
    paths = json.loads((HERE/'v7/walk80.json').read_text(encoding='utf8'))
    if len(paths) != 80:
        raise ValueError('Review the new A16 route set')
    street = paths['沿街_8']
    a, b = street[2:4]
    if math.dist(a, (7487.6373, 8537.8491)) > .001 or math.dist(b, (7489.9153, 8536.8192)) > .001:
        raise ValueError('A16 corner moved')
    # Same world-space shift on both passes. Taper to the two original neighbours.
    # v7/bypass.gd uses tangent.cross(UP), so positive is (-dz, dx) in XZ.
    distance = math.dist(a, b)
    dx, dz = (a[1]-b[1])*.20/distance, (b[0]-a[0])*.20/distance
    street[2:4] = [[x+dx, z+dz] for x, z in (a,b)]
    return paths


def check(source, candidate):
    errors = []
    for target, prefix in FILES.items():
        expected = git('rev-parse', '--verify', f'{source}:{SOURCE}{prefix}{target}')
        current = git('rev-parse', '--verify', f'{candidate}:game/{target}')
        print(target, expected, current, 'OK' if expected == current else 'MISMATCH')
        if expected != current:
            errors.append(target)
    if errors:
        raise SystemExit('Stop before native review: ' + ', '.join(errors))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('candidate', help='Full isolated candidate revision')
    ap.add_argument('--source', default='origin/audit740')
    args = ap.parse_args()
    check(args.source, args.candidate)
    print(len(prepare()), 'routes prepared. Input check only, no native results.')
