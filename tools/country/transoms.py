"""Raise only #740 B33 front entrances. Run on the original entries bake.

python tools/country/transoms.py <codex folder with the two towns>
Widths, anchors, hinges and unrelated rear leaves stay in the original banks.
"""
from collections import Counter
import json
from pathlib import Path
import sys
import numpy as np
from entry_corridor import GAME, PLACES, corrected, decode, dw, encode


def header(d, low, high, green):
    # Closed, square transom rail. Its underside is the actual clear height.
    c, s = d[4:6]
    ax = np.array([[c,0,-s],[0,1,0],[s,0,c]])
    rgb = [48,106,92] if green else [70,80,94]
    faces = []
    for axis in range(3):
        for side in (-1, 1):
            n = np.eye(3)[axis] * side
            u, v = np.roll(n, 1), np.roll(abs(n), 2)
            for idx in [(1,1),(1,-1),(-1,-1),(-1,-1),(-1,1),(1,1)]:
                q = n + u*idx[0] + v*idx[1]
                q = q * [.55, (high-low)*.5, .057] + [0,(high+low)*.5,-.088]
                faces.append(np.r_[q @ ax.T + d[1:4], n @ ax.T, np.array(rgb)/255., 1.])
    return np.array(faces, '<f4').reshape(-1,3,10)


def refit(d, label, fixed, moving, spec, green):
    top, leaf = spec
    c, s = d[4:6]
    ax = np.array([[c,0,-s],[0,1,0],[s,0,c]])
    origin = d[1:4]
    q = (fixed[:,:,:3]-origin) @ ax
    x,y,z = q.transpose(2,0,1)
    # The old cutter separated a 15 mm edge around each hinge, and left
    # the head and its wall returns in a different material from the leaf.
    close = (abs(x)<.685) & (z>-.414) & (z<.076)
    rim = (abs(x)<.558) & (z>-.154) & (z<-.027)
    head = close & (abs(y-2.15)<.003)
    if label in ('Timber','Walls'):
        head |= close & (abs(y-(2.27 if green else 2.25))<.003)
    if not head.any() and (moving is None or label=='Stone'):
        return None
    fixed = fixed.copy()
    fixed[:,:,1][head] += top-2.15
    glass = .34 if green else .30
    rail = top-glass
    if label=='Pane5':
        # Keep the glazed portion on the shop door. Detach the upper pane
        # from the hinge. Trim remnants from BOTH sides of the old cut.
        upper = (rim & (y>(1.79 if green else 1.66))).all(1)
        if green:
            upper &= (z>-.09).all(1)
            fixed[:,:,1][rim & (y>2.) & ~upper[:,None]] = origin[1]+leaf
        fixed = fixed[~upper]
    if label=='Timber':
        if green:
            fixed[:,:,1][rim & (y>2.10) & (y<2.16)] = origin[1]+leaf
        else:
            fixed[:,:,1][rim & (y>1.64) & (y<1.68)] += leaf-1.67
            fixed[:,:,1][rim & (y>2.10) & (y<2.12)] = origin[1]+top
            # The old central transom mullion also has a static end.
            fixed[:,:,1][rim & (abs(x)<.03) & (y>1.64) & (y<1.68)] = origin[1]+rail
    if moving is None:
        return fixed, None
    if label=='Timber' and green:
        # Five canopy ties were cut into both a rotating lower stub and a
        # stationary length across the door. Terminate them on the lintel.
        tie = np.array([74,81,72])
        stub = (np.rint(moving[:,0,6:9]*255)==tie).all(1)
        if stub.any():
            tie_faces = (np.rint(fixed[:,0,6:9]*255)==tie).all(1)
            tip = tie_faces[:,None] & (abs(x)<.55) & (abs(z)<.15) & (y<2.67)
            assert tip.any()
            fixed[:,:,1][tip] = d[2]+2.61
            moving = moving[~stub]
    moving = moving.copy()
    u = (moving[:,:,:3]-origin) @ ax
    x,y,z = u.transpose(2,0,1)
    # Two corridor returns at 10778 and its neighbour were rotating with the leaf.
    if label=='Timber' and not green:
        jamb = z.min(1)<-.4
        fixed = np.concatenate([fixed,moving[jamb]])
        moving = moving[~jamb]
        x,y,z = u[~jamb].transpose(2,0,1)
    if label=='Pane5':
        upper = (y>(1.79 if green else 1.66)).all(1)
        assert upper.sum()==4
        pane = moving[upper].copy()
        pane[:,:,1] = origin[1]+np.where(y[upper]>2.,top,rail)
        # Fill out to the jamb including the old cutter's margins.
        corners = [[-.55,rail],[.55,rail],[.55,top],[-.55,top]]
        for j,tri in enumerate(pane):
            nx = np.dot(tri[0,3:6],ax[:,2])
            order = (0,2,1,0,3,2) if nx>0 else (0,1,2,0,2,3)
            for k in range(3):
                px,py = corners[order[j%2*3+k]]
                tri[k,:3] = np.array([px,py,-.085]) @ ax.T + origin
        fixed = np.concatenate([fixed,pane])
        moving = moving[~upper]
        moving[:,:,1][y[~upper]>2.] = origin[1]+leaf
    elif label=='Timber':
        if green:
            moving[:,:,1][y>2.10] = origin[1]+leaf
        else:
            mullion = (y>1.66).all(1) & (y.max(1)>2.1)
            bar = moving[mullion].copy()
            bar[:,:,1] = origin[1]+np.where(y[mullion]>2.,top,rail)
            fixed = np.concatenate([fixed,bar])
            moving[:,:,1][(y>1.64)&(z>-.16)] += leaf-1.67
            moving = moving[~mullion]
        fixed = np.concatenate([fixed,header(d,leaf+.004,rail,green)])
    return fixed,moving


def bake(path, name, slug, expected):
    files = (path/name/'房子设计/房子').glob('*.json')
    specs = {str(h['编号']):(door['高'],door['门扇高']) for file in files
             for h in json.loads(file.read_bytes()) for door in h.get('外观',{}).get('门',[]) if '门扇高' in door}
    assert len(specs)==expected
    dest = PLACES/'entries'/(slug+'.bin')
    gates,patch = decode(dest,True)
    ids = {d[0]:i for i,d in enumerate(gates) if d[0] in specs and d[6]==1.1}
    assert ids.keys()==specs.keys()
    if all(gates[i][7]==specs[key][1] for key,i in ids.items()):
        print(slug,'already applied')
        return
    assert all(gates[i][7]==2.15 for i in ids.values())
    folder = GAME/'town'/slug
    seen = set()
    for page,stream in enumerate(json.loads((folder/'houses.json').read_bytes())['streams']):
        path = folder/f'houses{page:02d}.bin'
        with path.open('rb') as file:
            for label,owner in stream:
                addr = path.relative_to(GAME).as_posix(),file.tell()
                key = str(owner)
                if key not in ids or label not in ('Timber','Stone','Pane5','Walls'):
                    for _ in range(4):
                        file.seek(int.from_bytes(file.read(8)[4:],'little'),1)
                    continue
                raw = np.concatenate([np.frombuffer(dw.packet(file),'<f4').reshape(-1,3,n)
                                      for n in (3,3,4)],axis=2)
                assert not dw.packet(file)
                ops = patch.get(addr,([],[]))
                fixed = corrected(raw,ops)
                idx = ids[key]
                parts = [(i,v) for i,v in ops[1] if i>=0 and i!=idx]
                moving = dict(ops[1]).get(idx)
                result = refit(gates[idx],label,fixed,moving,specs[key],slug=='viaduct')
                if result is None:
                    continue
                static, leaf = result
                if leaf is not None and len(leaf):
                    parts.append((idx,leaf))
                    if label=='Timber':
                        height = float(leaf[:,:,1].max())-gates[idx][2]
                        assert abs(height-specs[key][1])<.002,(key,height)
                        seen.add(key)
                # Keep untouched facade triangles in their native stream. Only
                # store the changed region, so the patch stays small at load.
                # Preserve multiplicity for coincident double faces.
                left = Counter(t.tobytes() for t in static)
                keep = np.ones(len(raw), dtype=bool)
                for j in range(len(raw)):
                    b = raw[j].tobytes()
                    if not left[b]:
                        keep[j] = False
                    else:
                        left[b] -= 1
                delta = []
                for tri in static:
                    b = tri.tobytes()
                    if left[b]:
                        delta.append(tri)
                        left[b] -= 1
                if delta:
                    parts.append((-1,np.array(delta,dtype='<f4')))
                spans = np.flatnonzero(np.diff(np.r_[False,~keep,False])).tolist()
                patch[addr]=(spans,parts)
    assert seen==ids.keys()
    for key,i in ids.items():
        gates[i][7] = specs[key][1]
    dest.write_bytes(encode(gates,patch))
    print(slug,len(seen))


if __name__=='__main__':
    for name,slug,count in [('灯河港','fogport',319),('长桥镇','viaduct',114)]:
        bake(Path(sys.argv[1]),name,slug,count)
