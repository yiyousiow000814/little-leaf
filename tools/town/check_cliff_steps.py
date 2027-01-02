"""Test the actual game buffers at the requested stair centres and shoulder offsets.

Usage: python tools/town/check_cliff_steps.py MAP_DIR [snow] [bamboo] [leaf]
No folders defaults to all three. This tests ground support and local overhead
cover, not walking animation, player collision, or adjacency to other roads.
"""
from pathlib import Path
import sys

from check_walks import Surface,data,cross,ROOT
from mesh import Frame
import numpy as np
import shapely as sh


def support(t,xyz):
    """Probe the tread nearest the expected elevation on a stacked flight."""
    p=xyz[:,:2]
    a,b=t.idx.query(sh.points(p))
    tri=t.tri[b].astype(float)
    pts=tri[:,:,[0,2]]
    u,v,w=pts[:,1]-pts[:,0],pts[:,2]-pts[:,0],p[a]-pts[:,0]
    det=cross(u,v)
    s,r=cross(w,v)/det,cross(u,w)/det
    inside=(s>=-1e-6)&(r>=-1e-6)&(s+r<=1.000001)
    height=tri[:,0,1]*(1-s-r)+tri[:,1,1]*s+tri[:,2,1]*r
    delta=height-xyz[a,2]
    close=np.full(len(p),100.)
    np.minimum.at(close,a[inside],abs(delta[inside]))
    mask=inside&(delta>.32)
    clearance=np.full(len(p),100.)
    np.minimum.at(clearance,a[mask],delta[mask])
    return close,clearance


def line(f,n,rise,l):
    offsets=np.repeat(np.arange(n),3)
    x,y,h=f.at((offsets+.5)*(l/n),np.tile([-.29,0,.29],n),(offsets+1)*rise/n)
    return np.stack([x,y,h],axis=1)


def survey(d,name):
    folder=ROOT/'game'/'town'/name
    t=Surface(folder,data(folder/'earth.json'),data(folder/'houses.json')['anchors'],False)
    rows=data(d/'共用/新加的台阶.json')
    def test(key,pts):
        close,ceiling=support(t,pts)
        mask=(close>.012)|(ceiling<2.1)
        print(key,len(pts),'outliers',mask.sum(),'max error m',round(close.max(),4),
              'overhead m',round(ceiling.min(),3) if ceiling.min()<100 else 'clear')
        if mask.any():print('first',np.round(pts[mask][0],3))
        return int(mask.sum())
    def approaches(key,f,begin,end):
        x,y=np.meshgrid(np.arange(begin,end,.10),[-.29,0,.29])
        xy=np.stack(f.at(x,y)[:2],axis=-1)
        z=t.heights(xy)[0]
        jumps=abs(np.diff(z,axis=1))
        print(key,'largest rise m',round(jumps.max(),3))
        return int((jumps>.24).sum())
    if name!='snow':
        row=next(p for p in rows if p['地方']==('竹里村' if name=='bamboo' else '小叶镇'))
        a,b=np.array(row['下']),np.array(row['上'])
        f=Frame(*a,np.arctan2(*(b-a)[:2][::-1])).sub(.41 if name=='bamboo' else 1.50,0)
        n=row['级数']
        errors=test(name,line(f,n,b[2]-a[2],n*row['级深']))
        return errors+approaches(name,f,-1.,n*row['级深']+1.75)
    p=data(folder/'houses.json')['anchors']['8132']
    f=Frame(*p[7],p[1]-1.79,p[5]+np.pi/2).sub(3.75,0,0,np.pi)
    errors=test('8132',line(f,11,1.79,3.3))
    errors+=approaches('8132',f,-1.99,3.64)
    row=next(p for p in rows if p['地方']=='雪山村庄')
    base=Frame(*row['中心'],row['底高'],row['长边方向角'])
    dh=(row['顶高']-row['底高'])/row['几段']
    stairs=[]
    for i in range(row['几段']):
        s=1 if i%2 else -1
        f=base.sub(-s*1.65,s*.65,i*dh,0 if s>0 else np.pi)
        stairs.append(line(f,row['每段几级'],dh,3.30))
    errors+=test('cable',np.concatenate(stairs))
    plans=data(d/'雪山村庄/房子设计/街道台阶.json')
    route=row['路']
    axis=sh.LineString(data(d/'雪山村庄/地图/道路高度.json')['道路'][route]['线形'])
    runs=next(p['全宽'][0] for p in plans if p['路']==route)
    stations=runs['台阶']
    stairs=[]
    # Test the approach separately from the tower. The first riser uses
    # the corrected tower head in the latest survey.
    for i,st in enumerate(stations):
        a,b=[np.array(axis.interpolate(st[k]).coords[0][:2]) for k in ('从','到')]
        h=row['顶高'] if i==0 else st['下面平台海拔']
        z=stations[i+1]['下面平台海拔'] if i+1<len(stations) else runs['最上面平台海拔']
        f=Frame(*a,h,np.arctan2(*(b-a)[::-1]))
        stairs.append(line(f,st['级数'],z-h,np.linalg.norm(b-a)))
    errors+=test('approach',np.concatenate(stairs))
    runs=max(next(r for r in plans if r['路']==43)['之字石阶'],key=len)
    stairs=[]
    for item in runs:
        a,b=np.array(item['下']),np.array(item['上'])
        f=Frame(*a,np.arctan2(*(b-a)[:2][::-1]))
        stairs.append(line(f,item['级数'],b[2]-a[2],np.linalg.norm((b-a)[:2])))
    return errors+test('chain',np.concatenate(stairs))


if __name__=='__main__':
    errors=sum(survey(Path(sys.argv[1]),name) for name in (sys.argv[2:] or ['snow','bamboo','leaf']))
    sys.exit(bool(errors))
