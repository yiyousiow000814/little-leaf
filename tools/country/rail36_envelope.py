"""Reconstruct paired rail heads from gameplay archives. Writes QA only."""
import csv
import json
import math
import struct
import sys
import zlib
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / 'game/terrain'
HOME = ROOT / 'docs/design/godot3d/homes'
PILOTS = [(9323, 7125, 175), (25777, 10358, 251)]
RECHECK = [(9338,7101,130),(24468,13470,120),(8312,8356,83),(4990,7776,87),
           (13375,7430,89),(26185,11400,94)]


def segments():
    with open(HOME / 'rails/crosslevel.csv', encoding='utf-8-sig') as stream:
        rows = list(csv.reader(stream))[1:]
    names = [(int(r[0]), r[1], int(r[3])) for r in rows]
    tables = json.loads((GAME/'rails/lines.json').read_bytes())
    index, left = 0, names[0][2]
    for x, y, z, group, offset, length, size in tables:
        with open(GAME / f'rails/line_{group:02d}.bin', 'rb') as f:
            f.seek(offset)
            data = zlib.decompress(f.read(length))
        assert len(data) == size
        a, b, c = struct.unpack_from('<3I', data)
        verts = np.frombuffer(data, '<f4', a//4, 24).reshape(-1, 4, 3)
        color = np.frombuffer(data, '<f4', c//4, 24+a+b).reshape(-1, 4, 4)
        route, name, _ = names[index]
        mine = route == 121
        srgb = np.array([115, 87, 74] if mine else [185, 188, 192])/255
        targets = ((srgb+.055)/1.055)**2.4
        mask = np.all(abs(color[:, 0, :3]-targets)<1.e-6, axis=1)
        v = verts[mask].astype(float)
        assert len(v)%2 == 0
        n = len(v)//2
        left -= n
        mid = (v[:, [0, 1]]+v[:, [3, 2]])*.5
        pairs = []
        for k in ([84, 117, n-201] if mine else [n]):
            assert np.max(abs(np.linalg.norm(mid[k:2*k]-mid[:k], axis=-1)-(.9 if mine else 1.44))) < .002,(route,n,k,x,y,z,mid[:1],mid[k:k+1])
            pairs.append((mid[:k]+mid[k:2*k])*.5+[x, y, z])
            mid = mid[2*k:]
        yield route, name, np.vstack(pairs)
        assert left >= 0
        if left == 0:
            index += 1
            if index<len(names):
                left = names[index][2]
    assert index == len(names)


def poses(path, step):
    # Effective bogie chord is 14 m, equivalent to 24.5/R inward offset.
    arc = np.r_[0, np.linalg.norm(np.diff(path[:, [0,2]], axis=0), axis=-1).cumsum()]
    s = np.linspace(0, arc[-1], int(math.ceil(arc[-1]/step))+1)
    def at(u):
        return np.column_stack([np.interp(u, arc, a) for a in path.T])
    p = at(s)
    back, front = at(s-7.), at(s+7.)
    tangent = front-back
    forward = tangent/np.linalg.norm(tangent, axis=1)[:, None]
    side = np.column_stack((-forward[:,2], np.zeros(len(p)), forward[:,0]))
    side /= np.linalg.norm(side, axis=1)[:,None]
    up = np.cross(side, forward)
    q, r = (p-back)[:,[0,2]], (front-p)[:,[0,2]]
    denom = np.linalg.norm(q, axis=1)*np.linalg.norm(r, axis=1)*np.linalg.norm(q+r, axis=1)
    signed = 2*(q[:,0]*r[:,1]-q[:,1]*r[:,0])/np.maximum(denom, 1.e-8)
    offset = 24.5*signed
    p += side*offset[:,None]
    # Keep the axles on the running surface at grade changes.
    inner = (s>=7.) & (s<=arc[-1]-7.)
    p[inner, 1] = ((front+back)*.5)[inner, 1]
    return np.column_stack([s, offset, p, side, up, forward])


def main(folder, area, step=.5):
    if area not in ("pilot", "full", "recheck") or not (0 < step <= .5):
        raise ValueError("Use pilot, full or recheck, step in (0, 0.5]")
    folder.mkdir(exist_ok=True, parents=True)
    groups, names = {}, {}
    for route, name, pairs in segments():
        groups.setdefault(route, []).append(pairs)
        names[route]=name
    focus = {}
    rows = []
    lengths = {}
    for route, pieces in groups.items():
        seg = np.vstack(pieces)
        gap = np.linalg.norm(seg[1:,0]-seg[:-1,1],axis=1)
        lengths[route]=0.
        for run in np.split(seg, np.flatnonzero(gap>.002)+1):
            path = np.vstack([run[:,0],run[-1,1]])
            array = poses(path,step)
            length = array[-1,0]
            if area != 'full':
                locations = PILOTS if area == 'pilot' else RECHECK
                array = array[np.logical_or.reduce([np.hypot(array[:,2]-x, array[:,4]-z)<d for x,z,d in locations])]
            for sample in array[::max(1,int(65/step))]:
                u = sample[2:5]
                focus.setdefault(tuple(np.floor(u/85).astype(int)), u.round(4).tolist())
            array[:,0]+=lengths[route]
            lengths[route]+=length
            if len(array):rows.append(np.column_stack([np.full(len(array),route),array]))
    arr = np.vstack(rows)
    # Add missing cell corners and short siding ends. Even on streets with
    # a reduced streaming radius, full near geometry must load at least once.
    check=arr[:,3:6]
    while True:
        d,_=cKDTree(np.array(list(focus.values()))).query(check)
        if d.max()<=59.:break
        extra={}
        for p in check[d>59.]:
            extra[tuple(np.floor(p/30).astype(int))]=p.round(4).tolist()
        for k,v in extra.items():focus[('extra',*k)]=v
    assert np.isfinite(arr).all() and arr.shape[1] == 15
    np.asarray(arr, '<f8').tofile(folder/'poses.bin')
    cells = np.unique(np.floor(arr[:,[3,5]]/24).astype(int),axis=0)
    meta = dict(views=list(focus.values()), cells=cells.tolist(), names=names, lengths=lengths,
                step=step, area=area, poses=len(arr))
    (folder/'route.json').write_text(json.dumps(meta, ensure_ascii=False),encoding='utf-8')
    print(area, 'views',len(focus),'length',sum(lengths.values()), 'poses',len(arr),
          'routes',len(np.unique(arr[:,0])), 'max shift', np.max(abs(arr[:,2])))


if __name__ == '__main__':
    main(Path(sys.argv[1]),sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else .5)
