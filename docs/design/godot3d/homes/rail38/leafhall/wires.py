"""Measure rebuilt contact wire against the actual track heads, in metres."""
import csv
import sys
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[6]/"tools/country"))
from rail36_envelope import segments
from rail36_wire import SITES
import json,struct,pathlib,zlib,numpy as np
root=pathlib.Path("game/terrain/rails")
db=json.loads((root/'lines.json').read_bytes())
def inspect(i):
 row=db[i];o=np.array(row[:3]);j,off,n,_=row[3:]
 with (root/('line_%02d.bin'%j)).open("rb") as f:
  f.seek(off);b=zlib.decompress(f.read(n))
 s=struct.unpack('<6I',b[:24]);rods=np.frombuffer(b[24+sum(s[:5]):],'<f4').reshape(-1,16);xyz=rods[:,[3,7,11]]+o
 return o,rods,xyz

rails = np.vstack([p for route,name,p in segments()])
centres = rails.mean(1)
data=[]
for name,x,z,tx,tz,half,width in SITES:
    near = (abs(centres[:,0]-x)<60.) & (abs(centres[:,2]-z)<60.)
    a = rails[near,0]
    d = rails[near,1]-a
    for i,r in enumerate(db):
        if abs(r[0]-x)>350 or abs(r[2]-z)>350:continue
        o,rods,p=inspect(i)
        keep=(abs(rods[:,12]-.09989873)<.0001)
        for pt,rod in zip(p[keep],rods[keep]):
            dx,dz=pt[[0,2]]-[x,z]
            dist=dx*tx+dz*tz
            if abs(dx*tz-dz*tx)>half+.55 or abs(dist)>width+4.6:continue
            axis=rod[[1,5,9]]
            u=np.clip(-dist/(tx*axis[0]+tz*axis[2]),-.5,.5)
            point=pt+u*axis
            if abs(dist+u*(tx*axis[0]+tz*axis[2]))>width:continue
            q=(point-a)[:,[0,2]]
            t=np.clip((q*d[:,[0,2]]).sum(1)/(d[:,[0,2]]**2).sum(1),0,1)
            samples=a+t[:,None]*d
            err=np.linalg.norm((samples-point)[:,[0,2]],axis=1)
            assert err.min()<.4
            track=samples[err.argmin(),1]
            data.append([name,i,*np.round(point,4),round(track,4),round(point[1]-track,4)])
with Path(__file__).with_name("wires.csv").open("w",encoding="utf8",newline="") as f:
    csv.writer(f).writerows([["site","page","x","wire","z","track","clearance"]]+data)
for name,*_ in SITES:
    heights=[d[-1] for d in data if d[0]==name]
    print(name,len(heights),min(heights),max(heights))
assert max(abs(d[-1]-5.10) for d in data)<.025
