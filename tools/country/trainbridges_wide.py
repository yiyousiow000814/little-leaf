"""Migrate saved pages from the 4.4 m survey, preserving local abutment/terrain fixes.
python tools/country/trainbridges_wide.py MAP/城外/全图 PREVIOUS_BRIDGE_DIR DEST
PREVIOUS_BRIDGE_DIR is game/terrain/trainbridges at 123e272d; DEST is staging.
The full bake in trainbridges.py uses these dimensions as well.
"""
import csv
import json
from pathlib import Path
import sys
import zlib

import numpy as np

import trainbridges as b


def extract(surface, first):
    pts=np.asarray(surface.xyz[first:],'<f4').reshape(-1,3)[:,[0,2,1]]
    table=b''.join(bytes.fromhex(k if len(k)>6 else k+'00') for k in surface.palette)
    palette=np.frombuffer(table,'u1').reshape(-1,4).astype('<f4')/255
    paint=np.repeat(palette[surface.inks[first//6:]],6,axis=0)
    return np.concatenate((pts,paint),axis=1)


def stream(axis, span, width):
    b.PLATE_CLEAR=width
    m,d=b.Surface(),b.Surface()
    g=b.Span(axis,span,m,d)
    records=[[],[]]
    for part in ('deck','pier','rescue','heads'):
        start=[len(s.xyz) for s in (m,d)]
        if part=='heads':
            if span==0:g.head(g.a,-1)
            if span==len(axis.s)-2:g.head(g.b,1)
        else:
            getattr(g,part)()
        for r,s,k in zip(records,(m,d),start):r.append(extract(s,k))
    return records,g


def unpack(old,entry):
    if not entry:return np.empty((0,7),'<f4')
    i,offset,size,n,count=entry
    assert i==0 and size==84*count
    raw=zlib.decompress(old[offset:offset+n])
    assert len(raw)==size
    xyz=np.frombuffer(raw,'<f4',9*count).reshape(-1,3)
    paint=np.frombuffer(raw,'<f4',12*count,36*count).reshape(-1,4)
    return np.concatenate((xyz,paint),axis=1)


def repack(dst,arr):
    if not len(arr):return None
    buf=arr[:,:3].tobytes()+arr[:,3:].tobytes()
    out=zlib.compress(buf,5)
    row=[0,len(dst),len(buf),len(out),len(arr)//3]
    dst.extend(out)
    return row


def update(key,old,prev,next_):
    if np.array_equal(prev,next_):return old
    if np.array_equal(old,prev):return next_
    # The original piers already meet the final DEM, unlike early survey data.
    # Preserve every component unaffected by the change of bearing width.
    if key[3]==1 and len(next_)==len(prev)+36:
        # A stone spring receives one extra solid cap. The archived footing
        # remains keyed to the older local one-metre cut below the spring.
        cut=np.flatnonzero(np.any(prev!=next_[:len(prev)],axis=1))[0]
        assert not cut%36 and np.array_equal(next_[cut+36:],prev[cut:]),key
        return np.concatenate([old[:cut],next_[cut:cut+36],old[cut:]])
    assert len(prev)==len(next_),key
    changes=(prev!=next_)
    assert np.array_equal(old[changes],prev[changes]),key
    return np.where(changes,next_,old)


def plate_row(g,live,old):
    # Verify the actual vertex stream, not just the computed dimensions.
    m,d=b.Surface(),b.Surface()
    plate=b.Span(g.A,g.i,m,d)
    plate.plates()
    assert plate.lowered==g.lowered
    n=len(m.xyz)
    assert np.array_equal(live[-n:],extract(m,0))
    xyz=live[-n:,[0,2,1]].astype(float)
    samples=np.asarray(g.spine)
    centres=np.array([g.p(t) for t in samples])
    vecs=np.array([g.p(t,1) for t in samples])-centres
    # Flange corners are located at the strip station even in curves.
    which=b.cKDTree(centres[:,:2]).query(xyz[:,:2])[1]
    delta=xyz-centres[which]
    transverse=(delta*vecs[which]).sum(1)
    row=[g.A.key,g.i+1,g.A.line,*np.round(centres[0],4),*np.round(centres[-1],4)]
    for s in b.SIDES:
        offsets=transverse*s
        margin=offsets[offsets>0].min()
        top=delta[offsets>0,2].max()
        assert abs(margin-2.60)<.0025,(row,s,margin)
        assert abs(top-(-.71 if g.lowered[s] else 1.1))<.0025,(row,s,top)
        assert not old.lowered[s] or g.lowered[s]
        near=g.gaps[s]
        row.extend([round(margin,5),round(top,5),g.lowered[s] or 'up',
                    round(near,4) if near<8 else ''])
    return row


def migrate(folder,prev,dest,mapdir):
    records=b.read(prev,'index')
    old=(prev/'train0.bin').read_bytes()
    routes=b.read_routes(folder)
    b.dem=np.asarray(b.Image.open(folder/'高度图_16位.png'))
    b.network=b.cKDTree(np.concatenate([r.sample(np.arange(0,r.length+.5,.5)) for r in routes]))
    b.level=b.cKDTree([(q['x'],q['y'],q['轨面高']) for q in b.read(folder,'铁路高度')['铁路和道路交叉'] if '平交' in q['方式']])
    b.platforms=b.platform_zone(mapdir)
    rescue=b.read(mapdir,'跨海铁路救援')['跨海桥']
    devices=b.markers(mapdir)
    targets={r['编号']:r for r in b.read(folder,'铁路桥')['铁路桥']
             if any(i['样子']==b.PLATE for i in r['跨'])}
    assert len(targets)==98
    report=[]
    dst=bytearray()
    axes={}
    for page in records['pages']:
        key=page[0]
        if key not in targets:
            for entry in page[3:]:
                if entry:
                    offset=entry[1]
                    entry[1]=len(dst)
                    dst.extend(old[offset:offset+entry[3]])
            continue
        if key not in axes:
            axes[key]=[b.Axis(targets[key],routes,rescue,devices) for _ in range(2)]+[0]
        a0,a1,first=axes[key]
        onboard=[unpack(old,r) for r in page[3:]]
        rec=[[],[]]
        offsets=[0,0]
        for i in range(first,len(a1.s)-1):
            before,g0=stream(a0,i,4.4)
            after,g1=stream(a1,i,5.2)
            for channel in range(2):
                for section,(c0,c1) in enumerate(zip(before[channel],after[channel])):
                    k=offsets[channel]
                    piece=onboard[channel][k:k+len(c0)]
                    assert len(piece)==len(c0),(key,i,channel)
                    merged=update((key,i,channel,section),piece,c0,c1)
                    rec[channel].append(merged)
                    if g1.shape==b.PLATE and channel==section==0:
                        report.append(plate_row(g1,merged,g0))
                    offsets[channel]+=len(c0)
            if g1.b-a1.s[first]>=105:break
        axes[key][2]=i+1
        assert offsets==list(map(len,onboard)),(key,offsets)
        result=list(map(np.concatenate,rec))
        lo=result[0][:,:3].min(axis=0).astype(float)
        hi=result[0][:,:3].max(axis=0).astype(float)
        page[1]=((lo+hi)/2).round(3).tolist()
        page[2]=round(np.linalg.norm(hi-lo)/2+7,2)
        page[3:]=[repack(dst,r) for r in result]
        assert all(np.array_equal(unpack(dst,entry),r) for entry,r in zip(page[3:],result))
    assert len(report)==182 and len(axes)==98
    assert all(i==len(a.s)-1 for a,_,i in axes.values())
    dest.mkdir(exist_ok=True,parents=True)
    (dest/'train0.bin').write_bytes(dst)
    (dest/'index.json').write_bytes(json.dumps(records,ensure_ascii=False,separators=(',',':')).encode())
    with (dest/'plates.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow(['id','span','route','start_x','start_z','start_y','end_x','end_z','end_y',
                    'neg_inside','neg_top','neg_state','neg_track','pos_inside','pos_top','pos_state','pos_track'])
        w.writerows(report)
    # The skew road is measured against the moved parapet, not the original.
    from crossing56 import deck_and_refs, finish_rails
    finish_rails(deck_and_refs()[0],dest)
    print(len(report),'spans,',len(axes),'bridges,',len(dst),'bytes')


if __name__=='__main__':
    folder,prev,dest=map(Path,sys.argv[1:4])
    migrate(folder,prev,dest,Path(sys.argv[4]) if len(sys.argv)>4 else folder)
