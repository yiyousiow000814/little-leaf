"""Measure finished mesh, including trim, across a 2.20m envelope from pad to road."""
from pathlib import Path
import json,math,os
import numpy as np
from paved_surface import heights

root=Path(__file__).resolve().parents[2]/'game/shell'
links=json.loads((root/'street_links.json').read_bytes())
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
