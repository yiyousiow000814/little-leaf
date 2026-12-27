"""Measure finished mesh, including trim, across a 2.20m envelope from pad to road."""
from pathlib import Path
import json,struct,math,zlib,os
import numpy as np
import shapely as sh

root=Path(__file__).resolve().parents[2]/'game/shell'
meta=json.loads((root/'island.json').read_bytes())
links=json.loads((root/'street_links.json').read_bytes())
def chunk():
    size,n=struct.unpack('<II',f.read(8))
    return zlib.decompress(f.read(n))
with (root/'island.bin').open('rb') as f:
    for _ in range(3):chunk()
    blocks=[]
    for name,size in meta['groups']:
        pos=chunk()
        if name.startswith(('Lane_','Walk_','Drive','Trim_','Setts')):
            blocks.append(np.frombuffer(pos,'<f4').reshape(-1,3,3))
        chunk();chunk()
ts=np.concatenate(blocks).astype(float)
normal=np.cross(ts[:,1]-ts[:,0],ts[:,2]-ts[:,0])
ok=abs(normal[:,1])>1e-8
ts=ts[ok];normal=normal[ok]
ids=sh.STRtree(sh.polygons(ts[:,:,[0,2]]))
def heights(xy):
    sample=xy.reshape(-1,2)
    k,idx=ids.query(sh.points(sample),predicate='intersects')
    p=ts[idx,0];n=normal[idx]
    v=p[:,1]-((sample[k,0]-p[:,0])*n[:,0]+(sample[k,1]-p[:,2])*n[:,2])/n[:,1]
    z=np.full(len(sample),-np.inf)
    np.maximum.at(z,k,v)
    return z.reshape(xy.shape[:2])
def sweep(x,y,a,edge,end):
    along=np.arange(edge-.42,end+.71,.05)[:,None]
    side=np.linspace(-1.1,1.1,23)[None,:]
    c,t=math.cos(a),math.sin(a)
    xy=np.stack([x+along*c-side*t,y+along*t+side*c],axis=-1)
    z=heights(xy)
    gap=int(np.sum(~np.isfinite(z)))
    z[~np.isfinite(z)]=np.nan
    step=np.abs(np.diff(z,axis=0))
    slope=np.abs(z[10:]-z[:-10])/.50
    return dict(samples=z.size,missing=gap,step_mm=round(float(np.nanmax(step))*1000,2),grade_pct=round(float(np.nanmax(slope))*100,2))
stats={}
views=[]
for i,x,y,a,end,edge,h in links['profiles']:
    if i<6:continue
    k='B'+str(i-5)
    stats[k]=sweep(x,y,a,edge,end)
    print(k,stats[k])
    def cam(u,v,w):
        return [x+u*math.cos(a)-v*math.sin(a),h+w,y+u*math.sin(a)+v*math.cos(a)]
    for d,b,w,target,aim,fov in [(3.6,2.84,1.28,end-1.2,.24,53),(3.2,-2.9,1.9,end-1.42,.45,54),(3.75,0,2.14,end-1,.44,57),(2.1,4.34,2.2,end-.69,.22,44),(2,1.57,6.6,end-2,.2,52)]:
        eye=cam(end+d,b,w);to=cam(target,0,aim)
        views.append([1,eye,to,eye,to,fov])
rev=Path(os.environ['CAFE_OUT'])
(rev/'roadshots.json').write_text(json.dumps(views))
(rev/'access.json').write_text(json.dumps(stats,indent=2))
assert len(stats)==6 and all(v['missing']==0 and v['step_mm']<20 and v['grade_pct']<12 for v in stats.values())
