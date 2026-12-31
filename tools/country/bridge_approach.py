"""Re-seat the modified approaches on the existing paving bake.

Run from the repository root. The base and each new height control are
immutable. Leave all unrelated page records, including E5, untouched.
"""
import json
import subprocess
import struct
from pathlib import Path
import zlib

import numpy as np
from scipy.spatial import cKDTree
from pavegrade import smooth

BASE = '3c06156ad4a49422c8a6976bf5ba73fe72da700b'
SURVEY = 'e3ac664ec3fbb3d96a22d63b2249e707f51d8e19'
ROW = struct.Struct('<4s4f4I')
ROOT = Path('game/terrain/paving')


def source(name):
    return subprocess.check_output(['git', 'show', f'{BASE}:{(ROOT/name).as_posix()}'])


def update(p, m, bridge):
    # Deal in the local coordinates of the two surveyed cross sections.
    # Distance is positive beyond the end of the span on either bank.
    name = bridge['编号']
    a, z = np.array(bridge['两头'])
    wood = name == '路177'
    if wood:
        d = np.linalg.norm(p[:, :2]-z[:2], axis=1)
        blend = smooth((4.-d)/2.3)
        p[:, 2] += blend*.03
        return blend > 0.
    crest = np.array(bridge['墩'][0][:2])
    shift = np.zeros(len(p))
    nearest = np.full(len(p), np.inf)
    for end in (a,z):
        axis = end[:2]-crest
        axis /= np.linalg.norm(axis)
        along = (p[:, :2]-end[:2]) @ axis
        across = np.abs((p[:, :2]-end[:2]) @ np.array([-axis[1], axis[0]]))
        reach = 50. if name == '路130' else 9.8
        grade = .12 if name == '路130' else .15 if end is a else .116
        active = (along > -.09) & (along < reach) & (across < 8.6)
        if not active.any():
            continue
        weight = smooth((reach-along)/(reach*.39)) * smooth((8.6-across)/1.85)
        target = end[2]-grade*np.maximum(along,0.)
        change = (target-p[:,2])*weight
        use = active & (m==3)
        shift[use] = change[use]
        nearest = np.minimum(nearest, np.where(active, across, np.inf))
    base = np.flatnonzero(m==3)
    active=nearest<8.6
    if name=='路130':
        active |= (m==16)&(np.linalg.norm(p[:,:2]-a[:2],axis=1)<7.)
    other = np.flatnonzero(active & (m!=3))
    # The skirt's lower edge stays below the original terrain; the raised
    # shoulder has a retaining face, not a second road under the new one.
    for kind in np.unique(m[other]):
        ids = other[m[other]==kind]
        distance,ix = cKDTree(p[base,:2]).query(p[ids,:2],k=4)
        weights = 1./np.maximum(.001, distance)**2
        delta = np.average(shift[base[ix]],axis=1,weights=weights)
        if kind==9:
            # Lift the complete lip over the track. Leaving its bottom
            # embedded here stretched it through the moving carriage.
            bottom=p[ids,2]-p[base[ix[:,0]],2]<-.17
            if name=='路130':
                across=np.abs((p[ids,:2]-[12847.303,8684.392])@[.435,.900])
                bottom &= across>4.8
            delta[bottom] = 0.
        if kind==16 and name=='路130':
            # The curved end includes shoulder vertices beyond the straight
            # approach mask. Follow the deck edge instead of the old bank.
            near=np.linalg.norm(p[ids,:2]-a[:2],axis=1)<7.
            raised=base[(shift[base]>0.) & (p[base,2]+shift[base]>a[2]-1.)]
            if len(raised) and near.any():
                _,edge=cKDTree(p[raised,:2]).query(p[ids[near],:2])
                h=p[raised[edge],2]+shift[raised[edge]]
                delta[near]=np.maximum(delta[near],h-.145-p[ids[near],2])
        shift[ids] = delta
    p[:,2] += shift
    return shift!=0.


def wire_grade(p,m,bridge):
    """Raise the second bank only. Blend at common chainage so markings,
    kerbs, and shared tile vertices stay on the same grade."""
    from roadbridges import WIRE_END
    name=bridge['编号']
    a,z=np.array(bridge['两头'])
    u=z[:2]-a[:2]
    u/=np.linalg.norm(u)
    t=(p[:,:2]-z[:2])@u
    across=np.abs((p[:,:2]-z[:2])@np.array([-u[1],u[0]]))
    lift=WIRE_END[name]-z[2]
    if name=='路101':
        # A footbridge. The original far path drops into a sharp V at the
        # abutment, then climbs 2.6 m again. Replace the V with a gentle fall.
        weight=smooth((18.-t)/11.)*smooth((3.-across)/1.25)*(t>-.55)
        surface=np.flatnonzero((m==8)&(weight>0.))
        use=np.flatnonzero((weight>0.)&np.isin(m,[8,9]))
        if not len(surface):return np.zeros(len(p),dtype=bool)
        _,nearest=cKDTree(p[surface,:2]).query(p[use,:2])
        delta=(WIRE_END[name]-.045*np.maximum(t[use],0.)-p[surface[nearest],2])*weight[use]
        p[use,2]+=delta
        return (weight>0.)&np.isin(m,[8,9])
    reach=14. if name=='路145' else 36.
    weight=smooth((reach-t)/reach)*smooth((11.5-across)/1.5)*(t>-.1)
    shift=weight*lift
    if name=='路145':
        # An oblique wire clips the shoulder about 10 m before the near bank.
        before=t+np.linalg.norm(z[:2]-a[:2])
        shift+=.55*smooth(1.-np.abs(before+11.)/11.)*smooth((8.5-across)/1.4)
    move=np.isin(m,[3,9,10,16])&(shift>0.)
    p[move,2]+=shift[move]
    return move


def level_crossing(p, mat):
    # L8. Keep the crossing clear of the carriage sill. Follow both the
    # slope and the position of the rail, blending out on the two banks.
    local=p[:,:2]-[23456.8,14232.9]
    along=local@[-.961,.277]
    lateral=local@[.277,.961]
    weight=smooth((6.-np.abs(lateral))/3.)*smooth((14.-np.abs(along))/5.)
    top=40.077-.054*along
    height=top-np.where(mat==16,.15,0.)
    delta=(height-p[:,2])*weight*(mat!=9)
    delta[mat==9]=np.minimum(0.,height[mat==9]-p[mat==9,2])*weight[mat==9]
    p[:,2]+=delta
    return delta!=0.


def bake():
    records = json.loads(subprocess.check_output([
        'git','show', f'{SURVEY}:docs/design/world/codex/城外/全图/城外公路桥.json']))['桥']
    index = list(ROW.iter_unpack((ROOT/'index.bin').read_bytes()))
    orig = list(ROW.iter_unpack(source('index.bin')))
    for name, code in [('L8',0),('G5',130),('E3',137),('D4',177),('I4',145),('C6',101),('I7',126),('M7',70)]:
        target = name+'.bin'
        raw = source(target)
        out = bytearray()
        for original in orig:
            key,x,z,X,Z,offset,size,count,n = original
            if key.rstrip(b'\0').decode()!=name:
                continue
            data = raw[offset:offset+size]
            bridge = records[code-1] if code else None
            anchors = bridge['两头'] if bridge else [(23456.8,14232.9,40.112)]
            if any(x<=u<=X and z<=v<=Z for u,v,h in anchors):
                buf = bytearray(zlib.decompress(data))
                xyz = np.frombuffer(buf,'<f4',n*3).reshape(-1,3)
                p = xyz[:,[0,2,1]].astype(float)
                mat = np.frombuffer(buf,'<f4',n*2,n*12).reshape(-1,2)[:,0]
                if not code:
                    changed = level_crossing(p,mat)
                elif code==70:
                    changed = np.zeros(len(p),dtype=bool)
                else:
                    method = wire_grade if code in (145,101,126) else update
                    changed = method(p,mat,bridge)
                print(code,name,changed.sum(), np.unique(mat[changed]))
                assert np.isfinite(p).all()
                xyz[:,1] = p[:,2]
                if code in (101,70):
                    # Old roadside skirts crossed under the new edge beam.
                    faces = np.frombuffer(buf,'<i4',offset=n*20).reshape(-1,3)
                    a,z=np.array(bridge['两头'])
                    u=z[:2]-a[:2]
                    distance=np.linalg.norm(u)
                    u/=distance
                    v=p[faces,:2].mean(axis=1)-a[:2]
                    along=v@u
                    across=np.abs(v@np.array([-u[1],u[0]]))
                    strip=np.isin(mat[faces[:,0]],[8,9] if code==101 else [9])
                    inside=strip&(along>.22)&(along<distance-.22)&(across<bridge['宽']/2+.38)
                    buf=buf[:n*20]+faces[~inside].tobytes()
                    count=len(buf)
                if code in (130,137):
                    # Paving left a thin strip of loose gravel between the
                    # curved survey and the former straight deck footprint.
                    faces = np.frombuffer(buf, '<i4', offset=n*20).reshape(-1,3)
                    q = p[faces,:2].mean(axis=1)
                    centerline = np.array(bridge['墩'][0][:2])
                    inside = np.linalg.norm(q-centerline,axis=1)<21.
                    for end in np.array(bridge['两头'])[:,:2]:
                        direction = end-centerline
                        inside &= (q-end) @ direction < -.001*np.linalg.norm(direction)
                        inside &= np.abs((q-end) @ np.array([-direction[1],direction[0]])) < 9.*np.linalg.norm(direction)
                    assert set(mat[faces[inside,0]]) <= {3,9,16}
                    buf = buf[:n*20]+faces[~inside].tobytes()
                    count = len(buf)
                data = zlib.compress(buf,2)
            i, = [j for j,r in enumerate(index) if r[:5]==original[:5]]
            index[i] = (*original[:5],len(out),len(data),count,n)
            out.extend(data)
        (ROOT/target).write_bytes(out)
    (ROOT/'index.bin').write_bytes(b''.join(ROW.pack(*r) for r in index))


if __name__ == '__main__':
    bake()
