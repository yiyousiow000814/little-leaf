"""#740 design-edge check. This is independent of the live Godot triangle scan."""
import csv
import json
from pathlib import Path
import subprocess
import sys
import numpy as np
from scipy.spatial import cKDTree

from rail36_envelope import HOME, ROOT, segments


def nearest(sections, points):
    # Project each design node onto the original paired as-built railheads.
    a,b=sections[:,0],sections[:,1]
    d=b-a
    ds=points[:,None,[0,2]]-a[None,:,[0,2]]
    h=d[:,[0,2]]
    f=np.clip(np.einsum('ijk,jk->ij',ds,h)/np.maximum(1.e-10,(h*h).sum(axis=1)),0.,1.)
    delta=np.linalg.norm(ds-h*f[:,:,None],axis=2)
    best=delta.argmin(axis=1)
    src=np.arange(len(points))
    return delta[src,best], a[best,1]+f[src,best]*d[best,1]


def closest(center, points):
    # Closest signed side in the longitudinal footprint, clipping each true
    # polyline segment at both car ends. Height is checked separately.
    best=(float('inf'),0.,0.,0.)
    tree=cKDTree(center[:,[3,5]])
    for a,b in zip(points,points[1:]):
        mid=(a+b)*.5
        sample=tree.query_ball_point(mid[[0,2]],np.linalg.norm(a-b)*.5+12.)
        if not sample:continue
        q=center[sample]
        u,v=a-q[:,3:6],b-q[:,3:6]
        left=np.sum(u*q[:,12:15],axis=1)
        right=np.sum(v*q[:,12:15],axis=1)
        diff=right-left
        edge=np.where(abs(diff)>1.e-12,diff,1.e-12)
        s=(-9.8-left)/edge
        t=(9.8-left)/edge
        lo=np.maximum(np.minimum(s,t),0.)
        hi=np.minimum(np.maximum(s,t),1.)
        inside=lo<=hi
        if not inside.any():continue
        start=np.sum(u*q[:,6:9],axis=1)
        end=np.sum(v*q[:,6:9],axis=1)
        across=end-start
        crossing=np.clip(-start/np.where(abs(across)>1.e-12,across,1.e-12),lo,hi)
        for x in (lo,hi,crossing):
            margin=np.where(inside,abs(start+(end-start)*x)-1.8,np.inf)
            i=margin.argmin()
            p=a+(b-a)*x[i]
            if margin[i]<best[0]:best=(margin[i],p[0],p[2],q[i,2])
    return best


def stations(folder,rev):
    edge_file='docs/design/world/codex/共用/火车加宽/月台边.json'
    data=json.loads(subprocess.check_output(['git','-c','gc.auto=0','show',rev+':'+edge_file],cwd=ROOT))
    q=np.fromfile(folder/'poses.bin','<f8').reshape(-1,15)
    rows=[]
    points=[]
    lines={}
    for route, _, pairs in segments():lines.setdefault(route,[]).append(pairs)
    lines={k:np.vstack(v) for k,v in lines.items()}
    for row in data['月台边']:
        i=row['轨道编号']
        edge=np.array(row['边'])[:,[0,2,1]]
        center=q[q[:,0]==i]
        dist,rail=nearest(lines[i],edge)
        for pos,y in zip(edge,rail):
            points.append([row['站'],row['月台'],i,*pos[[0,2,1]],round(y,4),round(y+1.1,4),round(pos[1]-y-1.1,4)])
        gap,x,z,shift=closest(center,edge)
        residual=edge[:,1]-rail-1.1
        j=abs(residual).argmax()
        cols=[dist.min(),dist.max(),gap,x,z,shift,residual[j],*edge[j,[0,2,1]],rail[j]]
        assert np.isfinite(cols).all()
        rows.append([row['站'],row['月台'],i,len(edge)]+[round(v,4) for v in cols])
    assert len(rows)==65
    dest=HOME/'rail36/envelope'
    dest.mkdir(exist_ok=True,parents=True)
    with (dest/'edge-plan.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['车站','月台','轨道编号','节点数','最小中线距','最大中线距','最小横向缝','缝X','缝Z','带符号内移','最大顶高偏差带符号','偏差X','偏差Z','设计顶高','实轨高'])
        w.writerows(rows)
    with (dest/'edge-heights.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['车站','月台','轨道编号','X','Z','设计顶高','实轨高','实轨高加1.10','顶高差'])
        w.writerows(points)
    for row in sorted(rows,key=lambda r:-abs(r[10]))[:4]:print(row)
    print('min clearance',min(rows,key=lambda r:r[6]))


if __name__=='__main__':
    stations(Path(sys.argv[1]),sys.argv[2])
