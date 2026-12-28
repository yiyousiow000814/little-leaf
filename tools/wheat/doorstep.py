"""Dried mud, turned cuffs and hollow rubber boots left beside the door."""
from math import atan2,cos,sin,tau,dist
import shapely as sh
from mesh import Frame, shade

def boots(p,g,h):
    pt=sh.Point(p['door'])
    ring=list(sh.orient_polygons(g.simplify(.056)).exterior.coords)
    edge=min((sh.LineString([b,a]) for a,b in zip(ring,ring[1:]) if dist(a,b)>1.69),key=pt.distance)
    (x,y),(u,v)=edge.coords
    side=-1 if edge.project(pt)>edge.length/2 else 1
    frame=Frame(x,y,h,atan2(v-y,u-x),'Paint').sub(edge.project(pt)+.598*side,.384,-.001)
    color=['426c5b','aa6637','b79048'][p['id']%3]
    for j in range(2):
        b=frame.sub((j-.5)*.146,j*.048,0,-.24+j*.38)
        b.ball(0,.062,.026,.072,'42342b',2.01,.36,11)
        b.ball(0,.064,.071,.068,color,2.,.77,11)
        b.rod((0,0,.062),(0,.005,.282),.064,color,.069,12)
        b.rod((0,.005,.281),(0,.005,.309),.071,shade(color,1.32),.071,12)
        b.rod((0,.005,.307),(0,.005,.311),.059,'322c28',n=12)
        for k in range(8):
            b.ball(.066*sin(k),.062+.132*cos(k),.037+.009*sin(4*k),.009,'966741',1.,.71,5)
    def view(pt):
        x,y,z=frame.at(*pt)
        return [x,z,y]
    return [view((-.49*side,1.58,.91)),view((0,0,.225))]
