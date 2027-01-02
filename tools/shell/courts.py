"""Hand-set pavers over the level drive surface. +u points to the street."""
import math
import shapely as sh
import random
from mesh import Frame, shade
from shapely.affinity import rotate, translate
from shapely.geometry import box

def lay(i, world_plot, profile):
    _,x,y,a,_,end,z=profile
    plot=rotate(translate(world_plot,-x,-y),-a,(0,0),use_radians=True)
    rng=random.Random(730+i)
    u=rng.uniform
    f=Frame(x,y,z+.042,a,'Setts'+str(i))
    def slab(cx,cy,length,width,color,gap=.016):
        b=length/2-gap/2
        d=width/2-gap/2
        if not plot.covers(box(cx-b,cy-d,cx+b,cy+d)):return
        radius=u(.007,.019)
        t=f.sub(cx,cy,0,u(-.012,.012))
        tone=shade(color,u(.917,1.043))
        corners=[]
        for sx,sy in [(1,1),(-1,1),(-1,-1),(1,-1)]:
            pair=[(sx*b,sy*(d-radius*u(.7,1.23))),(sx*(b-radius),sy*d)]
            corners.extend(pair if sx==sy else reversed(pair))
        h=u(.004,.008)
        for k,p in enumerate(corners):
            q=corners[k-1]
            v=(p[0]*.965,p[1]*.965,h)
            w=(q[0]*.965,q[1]*.965,h)
            t.tri((0,0,h),w,v,tone)
            t.q((*q,-.002),(*p,-.002),v,w,shade(tone,.91))
    # One stone size and bond. Cut end pieces against the actual walk,
    # rather than dropping a whole stone whenever it meets the boundary.
    start=plot.bounds[0]+.21
    depth=end-.075-start
    border=.168
    rows=max(1,round((depth-border)/.19))
    pitch=(depth-border)/rows
    half=1.465
    # A common header at the lawn. Continue two longitudinal restraints
    # towards the footway and close the running bond with half blocks.
    inner=half-border
    def cut(left,right,lo,hi,color):
        while right-left>.055 and not plot.covers(box(left,lo,right,hi)):
            right-=.007
        if right-left>.055:
            slab((left+right)*.5,(lo+hi)*.5,right-left,hi-lo,color,.011)
    edge_stone="b6a287"
    for k in range(9):
        cut(start,start+border,-half+k*2*half/9,-half+(k+1)*2*half/9,edge_stone)
    count=round((depth-border)/.328)
    for j in range(count):
        l=start+border+j*(depth-border)/count
        for lo in [-half,inner]:
            cut(l,l+(depth-border)/count,lo,lo+border,edge_stone)
    for j in range(rows):
        left=start+border+j*pitch
        width=inner*2/8
        edges=[-inner]+[(k+.5*(j%2))*width-inner for k in range(1-j%2,8)]+[inner]
        for lo,hi in zip(edges,edges[1:]):
            cut(left,left+pitch,lo,hi,"c3b298")
    return start

def bed(f, base, profile, back, ground):
    # Split at the last full bearing surface, then taper into the neighbouring
    # terrain. No vertical fascia or shadow line around the garden.
    _,x,y,a,_,end,h=profile
    c,s=math.cos(a),math.sin(a)
    core=translate(rotate(box(back-.035,-1.50,end+.5,1.50),a,(0,0),use_radians=True),x,y)
    def point(X,Y):
        side=abs((Y-y)*c-(X-x)*s)
        along=(X-x)*c+(Y-y)*s
        edge=max((side-1.5)/.164,(back-.035-along)/.132,0.)
        factor=min(1.,edge)
        return X,Y,h+.042+(ground(X,Y)-.017-h-.042)*factor
    for region in [base.intersection(core),base.difference(core)]:
        for triangle in sh.get_parts(sh.constrained_delaunay_triangles(region.segmentize(.175))):
            coords=list(sh.orient_polygons(triangle).exterior.coords)[:3]
            f.tri(*(point(*pt) for pt in coords),'c9b99d',True)
