"""Derive render-only index masks against the V14 game meshes. Python 3.14.
Run from the repository root. Never replace walking or support geometry.
"""
from functools import cache
from pathlib import Path
import io
import json
import struct
import subprocess
import zlib
from compression import zstd

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree

REV = '6914b995a20542df46cbb795fb4ae6f6d1db0cc4'
BASE = Path('game/terrain/elder')
REPORT = Path('docs/design/godot3d/homes/limbs/cut')
LIMBS = [('B2',980,2200), ('G10',860,1990)]


@cache
def source():
    ref = REV + ':docs/design/world/codex/精灵森林/古树/位置.json'
    return json.loads(subprocess.check_output(['git','-c','gc.auto=0','show',ref]))


def limb(name):
    return np.array(next(w['点'] for w in source()['木头'] if w['名']==name),float)


@cache
def domain():
    """Same 1 m axes and 40 cm walk samples as zhijin5b.py across both limbs."""
    axes, walks = [], []
    for name, start, end in LIMBS:
        p = limb(name)
        s = np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:3],axis=0),axis=1))]
        a = CubicSpline(s,p)(np.arange(start,end))
        xyz = a[:,:3]
        tangent = np.gradient(xyz,axis=0)
        tangent /= np.linalg.norm(tangent,axis=1,keepdims=True)
        down = np.array([0.,0.,-1.])+tangent*tangent[:,2:3]
        down /= np.linalg.norm(down,axis=1,keepdims=True)
        edge = np.minimum(np.arange(len(a)),np.arange(len(a))[::-1])
        axes.append((xyz,a[:,3],tangent,down,np.cross(tangent,down),edge))
        o = xyz[len(a)//2]
        rad = np.linalg.norm(xyz-o,axis=1).max()+a[:,3].max()+20
        for route in source()['走法']:
            m = np.array(route['中线'])
            if np.linalg.norm(m[:,1:]-o,axis=1).min() > rad*1.1:
                continue
            u = np.arange(0,m[-1,0]+.3,.4)
            walks.append(np.column_stack([np.interp(u,m[:,0],v) for v in m.T[1:]]))
    return tuple(map(np.concatenate,zip(*axes))), cKDTree(np.vstack(walks))


def leaf_cut(v,f):
    """Inputs in Godot xyz; True removes the old face without affecting physics."""
    center = v[np.asarray(f).reshape(-1,3)].mean(1)[:,[0,2,1]]
    return domain()[1].query(center,distance_upper_bound=20.)[0] < 17.


def replaced():
    """qiao5.py tests longitudinal samples against the radii of two corridors."""
    corridor = []
    for name,start,end in [('B2',.50,.86), ('G10',.52,.94)]:
        p = limb(name)
        u = np.linspace(start,end,60)*(len(p)-1)
        corridor.append(np.stack([np.interp(u,np.arange(len(p)),v) for v in p.T],1))
    axis = np.vstack(corridor)
    for i,path in enumerate(source()['走法']):
        if path['类'] == '侧路':
            m = np.array(path['中线'])[::4,1:]
            if (np.linalg.norm(m[:,None,:]-axis[None,:,:3],axis=2)-axis[:,3]).min() < 30:
                yield i


def as_keys(xyz):
    a = np.ascontiguousarray(xyz,dtype='<f4').reshape(-1,9)
    return a.view('V36').ravel()


def old_walk(kind):
    """Only original bridge and side-road primitives. Never classify by proximity
    at crossings shared by a door or a lift. The mesh emits stair lips and
    long fences beyond the reach of a nearest-centre heuristic.
    """
    import bough_paths as bp
    import bough_spans as bs
    d = bp.source('位置.json')
    assert source()['走法']==d['走法']
    pages = bp.Pages(kind)
    if kind == 'spans':
        bs.pages = pages
        bs.rng = np.random.default_rng(1515)
        routes = [r[0] for r in bs.bridges(d)]
        assert len(routes)==40
    else:
        runs = bp.local_paths(d)
        models = [bp.Route(p, np.array(d['中心'][:2]), []) for p in runs]
        bp.junctions(models)
        clear = bp.Crossings(models,d['屋'])
        routes = list(replaced())
        assert len(routes)==23 and all(runs[i]==d['走法'][i] for i in routes)
        for i in routes:
            r = models[i]
            assert r.kind=='侧路' and not r.ring
            bp.deck(pages,r)
            for side in [0,1]:
                bp.rails(pages,r,clear,i,side)
    pages.flush()
    batches = []
    for points,faces in pages.blocks:
        xyz = points[faces[:,:3],:3]
        a,b,c = xyz.transpose(1,0,2)
        good = np.linalg.norm(np.cross(b-a,c-a),axis=1)**2>1e-15
        batches.append(as_keys(xyz[good]))
    return np.concatenate(batches)


def cut_walk(kind):
    faces = old_walk(kind)
    spans = {}
    with (BASE/(kind+'.bin')).open('rb') as fp:
        while header := fp.read(44):
            nv, solid, nf, raw, packed = struct.unpack('<6f5I',header)[-5:]
            off = fp.tell()
            b = zlib.decompress(fp.read(packed))
            assert len(b)==raw
            v = np.frombuffer(b,'<f4',nv*3).reshape(-1,3)
            f = np.frombuffer(b,'<i4',nf,28*nv).reshape(-1,3)
            spans[off] = (f,as_keys(v[f]))
    keys = np.concatenate([x[1] for x in spans.values()])
    owned = np.isin(keys,faces)
    misses = (~np.isin(faces,keys)).sum()
    print(kind,len(faces),len(keys),owned.sum(),misses,flush=True)
    assert misses==0 and owned.sum()==len(faces)
    return {off: (f,m) for (off,(f,_)),m in zip(spans.items(),
            np.split(owned,np.cumsum([len(f) for f,_ in spans.values()])[:-1])) if m.any()}


def cut_bark():
    """put5.py on V14 bark faces, at each of the three paged detail levels.
    No proxy house, vine rod, lantern or board is part of this stream.
    """
    (axis,r,t,down,side,edge), walk = domain()
    spine = cKDTree(axis)
    doors = [(np.array(point[:3])+[0,0,h['高']*.5],max(h['宽'],h['高'])*.5+4.5)
             for h in source()['屋'] if h['凹处']!='枝下面'
             for point in (h['地板中心'],h['门前的点'])]
    portal = cKDTree([p for p,_ in doors])
    clearance = np.array([c for _,c in doors])
    clips = {}
    report = []
    with (BASE/'lod.bin').open('rb') as fp:
        count = struct.unpack('<I',fp.read(4))[0]
        base = 4+count*76
        pages = [struct.unpack('<I6f12I',fp.read(76)) for _ in range(count)]
        for page,row in enumerate(pages[:-2]):
            if row[0]:continue
            for lod in range(3):
                offset,packed,size,nf = row[7+4*lod:11+4*lod]
                pos = base+offset
                fp.seek(pos)
                b = io.BytesIO(zstd.decompress(fp.read(packed)))
                assert len(b.getbuffer())==size
                def raw(dtype,width):
                    return np.frombuffer(b.read(struct.unpack('<I',b.read(4))[0]),dtype).reshape(-1,width)
                v = raw('<f4',3)[:,[0,2,1]]
                raw('<f4',3)
                c = raw('<f4',4)
                f = raw('<i4',3)
                assert not b.read() and len(f)==nf and not (c[:,1]>c[:,0]).any()
                tri = v[f]
                m = tri.mean(1)
                dq,j = spine.query(m,distance_upper_bound=125.)
                j[~np.isfinite(dq)] = 0
                w = m-axis[j]
                angle = np.arctan2((w*side[j]).sum(1),(w*down[j]).sum(1))
                direction = np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
                radial = abs((direction*w).sum(1)) > (.25*np.linalg.norm(direction,axis=1)
                            *np.maximum(np.linalg.norm(w,axis=1),1e-6))
                mask = (dq>.75*r[j])&(dq<1.25*r[j])&radial&(edge[j]>150)&(abs(angle)<1.85)
                mask &= (abs((w*t[j]).sum(1))<4)&(np.ptp(tri,axis=1).max(1)>1.2)
                before = int(mask.sum())
                if not before:continue
                idx = np.flatnonzero(mask)
                dist,k = portal.query(m[idx])
                mask[idx] = dist>clearance[k]
                sheltered = before-int(mask.sum())
                mask[idx] &= walk.query(m[idx],distance_upper_bound=20.)[0]>1.5
                removed = int(mask.sum())
                report.append([page,lod,nf,before,sheltered,before-sheltered-removed,removed])
                if removed:
                    assert removed<nf
                    clips[pos] = (f,mask)
    print('bark candidates, protected by doors/walk, removed',np.sum(report,axis=0)[3:],flush=True)
    return clips,report


def write_clips(name, clips):
    # Sparse per-page replacements; addresses are absolute offsets, not page
    # numbers. The original vertex, colour and normal buffers stay in place.
    buf = bytearray()
    for pos,(f,mask) in clips.items():
        raw = f[~mask].tobytes()
        packed = zlib.compress(raw) if raw else b''
        buf.extend(struct.pack('<4I',pos,f.size,len(raw),len(packed))+packed)
    print(name,'bytes',len(buf),'pages',len(clips),'full',sum(m.all() for _,m in clips.values()))
    (BASE/(name+'_cut.bin')).write_bytes(buf)


def main():
    import csv
    REPORT.mkdir(parents=True,exist_ok=True)
    clips,report = cut_bark()
    write_clips('bark',clips)
    with (REPORT/'bark.csv').open('w',newline='',encoding='utf8') as fp:
        w = csv.writer(fp,lineterminator='\n')
        w.writerow('page tier faces candidates protected_by_door protected_by_walk removed'.split())
        w.writerows(report)
    for name in ['paths','spans']:
        write_clips(name,cut_walk(name))


def probes(out):
    """Dense samples for bough_probe.gd, keyed with its one-based numbering."""
    import bough_paths as bp
    data = source()
    selected = set(replaced())
    points = {}
    for i,p in enumerate(data['走法']):
        if p['类']!='木桥' and i not in selected:continue
        r = bp.Route(p,np.array(data['中心'][:2]),[])
        s = np.linspace(0,r.length,int(np.ceil(r.length/.2))+1)
        xyz = np.column_stack([bp.sample(s,r.x,r.xy),r.level(s)])[:,[0,2,1]]
        points[f'route{i+1}'] = xyz.tolist()
    assert len(points)==63
    out.mkdir(exist_ok=True,parents=True)
    (out/'probes.json').write_bytes(json.dumps(points).encode())


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--probes', type=Path)
    args = parser.parse_args()
    if args.probes:
        probes(args.probes)
    else:
        main()
