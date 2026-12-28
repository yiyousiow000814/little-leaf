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

def seat_entries(houses,levels,xx,yy,surface,paved,plots,region,vehicles):
    """Blend the local bank below the entry, preserving paved street heights."""
    import numpy as np
    avoid=sh.union_all([paved.buffer(.36),*vehicles]+[g for p,g in plots if p['kind'] in
                       ('water','parking')])
    sh.prepare(avoid)
    changed=[]
    for p,g in houses:
        if not p.get('door') or p['kind'] not in ('house','cabin') or p['id'] in (11059,2001):
            continue
        door=sh.Point(p['door'])
        wall=list(sh.orient_polygons(g.simplify(.056)).exterior.coords)
        front=min((sh.LineString([b,a]) for a,b in zip(wall,wall[1:]) if dist(a,b)>1.69),key=door.distance)
        a,b=np.array(front.coords)
        u,v=(b-a)/front.length
        x,y=a+(b-a)*front.project(door)/front.length
        i,j=round(x-xx[0,0]),round(y-yy[0,0])
        if not (0<=i<xx.shape[1] and 0<=j<xx.shape[0]):continue
        sl=np.s_[max(0,j-7):j+8,max(0,i-7):i+8]
        dx,dy=xx[sl]-x,yy[sl]-y
        out=dy*u-dx*v
        side=abs(dx*u+dy*v)
        depth={4:2.06,5:1.86,6:1.55}.get(region,1.27)
        d=np.hypot(np.maximum(0.,side-.83),np.maximum(0.,out-depth))
        k=np.clip((d-.49)/3.55,0.,1.)
        weight=(1-k*k*(3-2*k))*(out>-.12)
        weight*=~sh.intersects_xy(avoid,xx[sl],yy[sl])
        bed=surface[sl]
        target=levels[p['id']][0]-.144
        # Do not disturb the levels of a nearby building under a shared eave.
        weight*=~sh.intersects_xy(sh.union_all([q for _,q in houses if q is not g and
                    door.distance(q)<6.5]),xx[sl],yy[sl])
        delta=(target-bed)*weight
        if abs(delta).max()>.01:
            bed+=delta
            changed.append(p['id'])
    return changed

def stone_landing(p,g,h,ground,avoid):
    """A reversible entrance element in the same local frame as the house."""
    if not p.get('door') or p['kind'] not in ('house','cabin'):return
    pt=sh.Point(p['door'])
    ring=list(sh.orient_polygons(g.simplify(.056)).exterior.coords)
    edge=min((sh.LineString([b,a]) for a,b in zip(ring,ring[1:]) if dist(a,b)>1.69),key=pt.distance)
    (x,y),(u,v)=edge.coords
    frame=Frame(x,y,h,atan2(v-y,u-x),'Stone').sub(edge.project(pt),0)
    def height(dx,dy):
        return ground(*frame.at(dx,dy)[:2])-h
    # A full entry pad, with at most seven stone treads in the yard. Avoid
    # floating treads on steep banks and never narrow a public sidewalk.
    for n in range(8):
        depth=1.2+.30*n
        pad=sh.Polygon([frame.at(i,j)[:2] for i,j in ((-.71,.09),(.71,.09),(.71,depth),(-.71,depth))])
        if avoid.intersects(pad):return
        edge=[height(dx,depth+.06) for dx in (-.38,0,.38)]
        bottom=-.055-n*.16
        if max(edge)>bottom+.08:return
        if min(edge)<bottom-.19:continue
        if n==0 and min(edge)>-.158:return
        for i in range(n+1):
            a,b=(.59,1.2) if not i else (.9+i*.30,1.2+i*.30)
            top=-.055-i*.16
            low=min(top-.19,min(height(dx,dy) for dx in (-.68,0,.68) for dy in (a,b))-.096)
            frame.b(0,(a+b)/2,(top+low)/2,1.39,b-a+.002,top-low,shade('ad9980',1-.03*(i%3)),True)
            frame.b(0,b-.019,top-.026,1.405,.052,.046,'d3c1a1')
        return n
