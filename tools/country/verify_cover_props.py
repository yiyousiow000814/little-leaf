"""Check packed A8 poses against near LOD, evaluate the previous region list."""
import sys
import numpy as np
import shapely as sh
import csv, zlib, json, math
from pathlib import Path
from collections import Counter
import cover_props as cp


def read(base):
    index=json.loads(base.with_suffix('.json').read_bytes())
    placed={}
    with base.with_suffix('.bin').open('rb') as f:
        for x,z,offset,n,size in index['pages']:
            f.seek(offset)
            block=zlib.decompress(f.read(n))
            assert len(block)==size
            for key,rows in json.loads(block).items():
                for r in rows:
                    assert int(r[0]//128)==x and int(r[2]//128)==z
                    assert (r[0],r[2]) not in placed
                    placed[r[0],r[2]]=key,r
    assert len(placed)==sum(index['placed'].values())
    return placed,index


def check(base,design,prev):
    placed,info=read(base)
    older,oldinfo=read(prev)
    old={(r[1],r[2]):r[4] for r in oldinfo['skipped'] if r[4]!='duplicate'}
    reason={(r[1],r[2]):r[4] for r in info['skipped'] if r[4]!='duplicate'}
    rows=list(cp.read_rows())
    shapes=cp.models(rows,design)
    samples=[]
    center=[]
    for key,(name,(x,h,z,a,s,dx,dz)) in placed.items():
        pts=shapes[name]*s
        c,t=math.cos(a),math.sin(a)
        flat=pts[:,[0,2]] @ np.array([[c,t],[-t,c]])
        slope=np.array([dx,dz])
        n=np.sqrt(1+slope@slope)
        projected=flat-((pts[:,1]+flat@slope/(n+1))/n)[:,None]*slope
        hull=sh.convex_hull(sh.multipoints(projected+[x,z]))
        samples.append(cp.support_samples(hull))
        center.append([x,z])
    levels=cp.mesh_grade(np.vstack(samples))
    grade=np.array([np.ptp(t) for t in np.split(levels,np.cumsum([len(p) for p in samples])[:-1])])
    err=np.array([p[1] for name,p in placed.values()])-cp.mesh_grade(np.array(center))
    print('Placed',len(placed),'max relief',max(grade),'center error cm (50/95/max)',np.percentile(abs(err)*100,[50,95,100]))
    print('Above threshold',sum(grade>.25),'lost',len(older.keys()-placed.keys()),'new',len(placed.keys()-older.keys()))
    print('Added from',Counter(old[k] for k in placed.keys()-older.keys()))
    print('Removed for',Counter(reason[k] for k in older.keys()-placed.keys()))
    print('Worst',[(n,r[0],r[2],round(e,3)) for e,(n,r) in zip(err,placed.values()) if abs(e)>.04][:10])
    print('from grade',Counter(reason.get(k,'placed') for k,r in old.items() if r=='grade'))
    report=Path('docs/design/godot3d/homes/propnext')
    report.mkdir(parents=True,exist_ok=True)
    with (report/'poses.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(['x','z','model','y_m','old','new','range_m','pivot_delta_m'])
        for (k,(name,r)),g,e in zip(placed.items(),grade,err):
            out.writerow([*k,name,r[1],old.get(k,'placed'),'placed',round(g,5),round(e,5)])
        for k in sorted(older.keys()-placed.keys()):
            out.writerow([*k,older[k][0],'','placed',reason[k],'',''])
    assert max(grade)<=.25


if __name__=='__main__':
    check(cp.OUT/'props',Path(sys.argv[1]),Path(sys.argv[2]))
