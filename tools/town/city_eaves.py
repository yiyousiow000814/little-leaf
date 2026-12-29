"""Bound neighbouring White Crane roofs without moving their walls or ridges."""
from math import atan2
import numpy as np
import shapely as sh
from facades5 import Local


def prepare(designs):
    """Find the widest separating axis of each pair of rectangular wall plans.

    Split the available gap there. The windward and leeward eaves still use
    the original curvature and pitch; trim the tiles after evaluating them.
    These cuts apply to the upper roof, not the lower shop awning.
    """
    parts=[]
    for h in designs.values():
        pos=h['位置']
        u,v=pos['往右']
        f=Local(*pos['门面正中'],0,atan2(v,u))
        e=h['外观']
        for r in [e['屋顶']]+e['块屋顶']:
            a,c,b,d=r.get('范围',(-h['宽']/2,0,h['宽']/2,h['深']))
            cross=r['脊'] in ('u','跟街平行')
            m,n=r.get('出檐',.4),r.get('山墙出檐',.2)
            if cross:m,n=n,m
            def corners(m,n):
                return np.array([f.at(i,j)[:2] for i,j in
                    ((a-m,c-n),(b+m,c-n),(b+m,d+n),(a-m,d+n))])
            body=corners(0,0)
            r['_cuts']=[]
            # Include pairs whose distinct edges can round onto each other
            # when map-space coordinates are converted to float32.
            parts.append((body,sh.Polygon(corners(m+.002,n+.002)),r,h['编号']))
    tree=sh.STRtree([shape for body,shape,r,k in parts])
    pairs=0
    for i,(body,shape,r,k) in enumerate(parts):
        for j in sorted(tree.query(shape,predicate='intersects')):
            if j<=i:continue
            other,plan,s,l=parts[j]
            if k==l or shape.intersection(plan).area<.000001:continue
            # Use both orientations. Two plots in the same street can be
            # slightly skew. A line along either facade is enough to separate.
            axes=np.vstack((np.diff(body[:3],axis=0),np.diff(other[:3],axis=0)))
            axes/=np.linalg.norm(axes,axis=1)[:,None]
            axes[(axes@(other.mean(axis=0)-body.mean(axis=0)))<0]*=-1
            left=(body@axes.T).max(axis=0)
            right=(other@axes.T).min(axis=0)
            ix=np.argmax(right-left)
            nx,ny=axes[ix].tolist()
            line=float((right[ix]+left[ix])/2)
            # Coordinates reach 26 km. Leave 3 mm for 32-bit storage.
            r['_cuts'].append((nx,ny,line-.0015))
            s['_cuts'].append((-nx,-ny,-line-.0015))
            pairs+=1
    return pairs


def clipped(points,cuts):
    for nx,ny,line in cuts:
        if not points:break
        poly=[]
        p=points[-1]
        a=nx*p[0]+ny*p[1]-line
        for q in points:
            b=nx*q[0]+ny*q[1]-line
            if (a<=0)!=(b<=0):
                t=a/(a-b)
                poly.append(tuple(u+t*(v-u) for u,v in zip(p,q)))
            if b<=0:poly.append(q)
            p,a=q,b
        points=poly
    return points


class Roof(Local):
    def __init__(self,g,cuts):
        super().__init__(g.x,g.y,g.h,g.a,g.key)
        self.cuts=[(x*self.c+y*self.s,x*self.s-y*self.c,c-x*g.x-y*g.y) for x,y,c in cuts]

    def tri(self,a,b,c,col,solid=False):
        points=clipped((a,b,c),self.cuts)
        for i in range(1,len(points)-1):
            super().tri(points[0],points[i],points[i+1],col,solid)

    def fascia(self,points,depth,col):
        # Seal the newly exposed edge of each clipped roof tile.
        ring=clipped(points,self.cuts)
        for nx,ny,line in self.cuts:
            for i,p in enumerate(ring):
                q=ring[i-1]
                if max(abs(nx*x+ny*y-line) for x,y,_ in (p,q))<1e-6:
                    self.q(p,q,(*q[:2],q[2]+depth),(*p[:2],p[2]+depth),col)
