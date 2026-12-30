"""Validate actual runtime packets against #740 station-specific heights."""
from pathlib import Path
import sys
sys.path.insert(0,'tools/country')
from maple38 import PAGES, TER, data, load, heads, np, zlib, struct

def stream(f):
    n,m=struct.unpack('<II',f.read(8))
    raw=zlib.decompress(f.read(m))
    assert len(raw)==n
    return np.frombuffer(raw,'<f')

with (TER/'tunnels/maple.bin').open('rb') as f:
    q=stream(f).reshape(-1,3,3)
    normals=stream(f).reshape(-1,3,3)
    t=stream(f)
    collision=stream(f).reshape(-1,3,3)
    assert not f.read(1)
lines=data('rails/lines.json')
print("line,rail_z,edge_z,edge_offset,door_gap,min_track,max_track,max_cant,max_grade_pct,max_gauge_error,headroom_min,wires")
for line,z,edge in [(31,10.,11.9),(10,22.4,20.5),(11,27.,28.9),(12,39.4,37.5)]:
    pts=[]
    wires=0
    for i,k in PAGES.items():
        if k!=line:continue
        row=lines[i]
        a=load(row)
        sel,l,r=heads(a,np.array(row[:3]))
        pts.extend(np.concatenate([l,r],axis=2).reshape(-1,6))
        c=a[5]
        wires+=int(np.sum(np.abs(c[:,3]+row[0]-24820)-np.abs(c[:,1])/2<60))
    p=np.unique(np.array(pts),axis=0)
    p=p[p[:,0].argsort()]
    x,y,v=((p[:,:3]+p[:,3:])/2).T
    span=(x>=24730)&(x<=24966)
    gauge=np.hypot(p[span,2]-p[span,5],p[span,0]-p[span,3])
    cant=np.abs(p[span,1]-p[span,4]).max()
    gauge_err=np.abs(gauge-1.44).max()
    grade=np.abs(np.diff(y[span])/np.maximum(np.diff(x[span]),.0001)).max()*100
    xs=np.linspace(-37,55,369)
    heights=np.interp(24820+xs,x,y)
    centres=np.interp(24820+xs,x,v)-7196
    gap=np.abs(centres-edge)
    for tri in [q,collision]:
        face=tri[(tri[:,:,1]==np.float32(12.35)).all(1)&((np.abs(tri[:,:,2]-edge)<.001).sum(1)>=2)]
        assert face[:,:,0].max()>=55 and face[:,:,0].min()<=-37
    lo=q.min(1)
    hi=q.max(1)
    ceiling=lo[(hi[:,2]>=z-1.801)&(lo[:,2]<=z+1.801)&(hi[:,1]>12.12)]
    right=hi[(hi[:,2]>=z-1.801)&(lo[:,2]<=z+1.801)&(hi[:,1]>12.12)]
    # Evaluate every intersecting triangle AABB against all rail knots and ends.
    minimum=100.
    for a,b in zip(ceiling,right):
        if b[0]<-60 or a[0]>60:continue
        x0,x1=max(-60,a[0])+24820,min(60,b[0])+24820
        height=np.interp([x0,x1,*x[(x>x0)&(x<x1)]],x,y).max()
        minimum=min(minimum,a[1]-height)
    assert minimum >=4.70 and grade<=6.3 and wires==0
    assert cant<.001 and gauge_err<.001 and abs(heights-11.3).max()<.003
    assert abs(gap-1.9).max()<.001
    print(','.join(str(round(float(i),6)) for i in [line,z+7196,edge+7196,gap.min(),gap.min()-1.8,heights.min(),heights.max(),cant,grade,gauge_err,minimum,wires]))
