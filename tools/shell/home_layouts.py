"""Fit furniture to surveyed floor outlines without scaling individual pieces."""
import json
from pathlib import Path
from math import pi,cos,sin
import numpy as np
import shapely as sh
from shapely.geometry import Point,Polygon,box

folder=Path(__file__).parent/'plans'
def read(name):return json.loads((folder/(name+'.json')).read_bytes())
fronts={row[0]:row[1:] for row in read('fronts')}
families={row[0]:row[1:] for row in read('families')}
footprints=read('footprints')
profiles=read('anchors')

def _ladder_side(reach,x,y,axis,w,d):
    # Stand clear of the ladder on the same connected floor as the entrance.
    # A bed can be close at its head yet have both sides completely blocked.
    ca,sa=round(cos(axis*pi/2)),round(sin(axis*pi/2))
    for side in (1,-1,0):
        dx,dy=(side*(w/2+.55),.53) if side else (0,d/2+.55)
        if reach.covers(Point(x+ca*dx-sa*dy,y+sa*dx+ca*dy)):
            return side
    return None

def ladder(p,items,x,y,axis,w,d,k,straw,wood):
    # Check the final arrangement again, including optional desks and cabinets.
    floor=Polygon(footprints[str(k)]).buffer(-.19,join_style='mitre')
    boxes=[]
    for _,cx,cy,a,W,D in items:
        if a%2:W,D=D,W
        boxes.append(box(cx-W/2,cy-D/2,cx+W/2,cy+D/2))
    safe=floor.difference(sh.union_all(boxes)).buffer(-.502,quad_segs=4)
    room=next(t for t in sh.get_parts(safe) if t.distance(Point(0,-.69))<.14)
    side=_ladder_side(room,x,y,axis,w,d)
    if side is None:
        raise ValueError((k,'unreachable bunk ladder',x,y))
    if side:
        # Split the upper guard at the ladder. The caller builds the other side.
        line=side*(w/2-.05)
        for lo,hi in ((-d/2+.05,.31),(.75,d/2-.05)):
            p.b(line,(lo+hi)/2,1.94,.06,hi-lo,.056,wood)
            count=max(1,round((hi-lo)/.16))
            for i in range(count):
                p.b(line,lo+(i+.5)*(hi-lo)/count,1.775,.022,.027,.33,straw)
        q=p.sub(side*(w/2-.021),.53)
    else:
        q=p.sub(0,d/2-.021,0,pi/2)
    for sg in (-1,1):
        q.b(0,sg*.22,.986,.042,.049,1.944,wood)
    for j in range(6):
        q.b(0,0,.231+.236*j,.042,.433,.039,straw)
    return side

def layout(k):
    kind,mirror,*_=fronts[k]
    people=families[k][0]
    source=profiles[kind]
    floor=Polygon(footprints[str(k)]).buffer(-.19,join_style='mitre')
    sh.prepare(floor)
    a,b,c,d=floor.bounds
    occupied=[]
    result=[]
    entry=box(-.87,-2.28,.87,0.)
    start=Point(0,-.69)
    def target(slot,x,y):
        if slot in source:
            u,v=source[slot]
            return u*(c-a)*mirror,v*b
        return x*mirror,y
    def locate(label,w,h,aim,wall=True,margin=.09,optional=False):
        # Inward-facing blocks. The bathroom and cabinets have a free landing.
        options=[]
        for j in range(4):
            ca,sa=round(cos(j*pi/2)),round(sin(j*pi/2))
            W,H=(w,h) if j%2==0 else (h,w)
            x,y=np.meshgrid(np.arange(a+W/2+.005,c-W/2,.16),np.arange(b+H/2+.005,d-H/2,.16))
            x,y=x.ravel(),y.ravel()
            valid=(np.abs(x)>W/2+.87)|(y+H/2< -2.28)
            for block in occupied:
                l,t,r,u=block.bounds
                valid &= (x+W/2<l-margin)|(x-W/2>r+margin)|(y+H/2<t-margin)|(y-H/2>u+margin)
            valid &= (np.abs(x)>W/2+min(2.1,1.18+.29*((people-1)//2)))|(y+H/2<-.56)
            if occupied:
                _,bx,by,axis,_,bh=result[0]
                ax=bx-sin(axis*pi/2)*(bh/2+.82)
                ay=by+cos(axis*pi/2)*(bh/2+.82)
                valid &= (np.abs(x-ax)>W/2+.51)|(np.abs(y-ay)>H/2+.51)
            x,y=x[valid],y[valid]
            shapes=sh.box(x-W/2,y-H/2,x+W/2,y+H/2)
            valid=sh.covers(floor,shapes)
            if wall:
                valid&=~sh.contains_xy(floor,x+sa*(h/2+.22),y-ca*(h/2+.22))
            score=np.hypot(x-aim[0],y-aim[1])+.05*j
            for i in np.argsort(score[valid])[:130]:
                idx=np.flatnonzero(valid)[i]
                options.append((score[idx],x[idx],y[idx],j,shapes[idx]))
        for _,x,y,j,rect in sorted(options,key=lambda z:z[0]):
            safe=floor.difference(sh.union_all(occupied+[rect])).buffer(-.502,quad_segs=4)
            reach=next((p for p in sh.get_parts(safe) if p.distance(start)<.14),None)
            if reach is None:continue
            def accessible(tag,px,py,axis,width,depth,block):
                if tag=='bunk':
                    return _ladder_side(reach,px,py,axis,width,depth) is not None
                if tag in ('bath','kitchen','chest','wardrobe'):
                    pt=Point(px-sin(axis*pi/2)*(depth/2+.55),py+cos(axis*pi/2)*(depth/2+.55))
                    return reach.distance(pt)<.09
                return reach.distance(block)<.68
            if not all(accessible(*q,r)for q,r in zip(result+[(label,x,y,j,w,h)],occupied+[rect])):continue
            result.append((label,float(x),float(y),j,w,h))
            occupied.append(rect)
            return True
        if optional:return False
        raise ValueError((k,label,len(options)))
    locate('bath',2.42,2.26,target('bath',c-1.3,b+1.2))
    locate('kitchen',2.38,.68,target('kitchen',a+.4,b*.55))
    n=people
    if k==12118 or k==12128 or k==12131 or k==12148:
        for _ in range(2 if k==12128 else 1):
            locate('crib',.79,1.32,(1.93,-6.4))
            n-=1
    if k==12104:
        locate('hammock',2.51,1.,(-.3,-8.3))
        n-=1
    if n>=2 and kind not in ('mates','weave') and k not in [12129,12105,12132,12150]:
        locate('double',1.55,2.07,target('double',-2.45,b+1.13))
        n-=2
    i=0
    while n:
        bunk=n>=2 and (people>=4 or (kind=='mates' and k!=12104 and floor.area<57))
        aim=target('single',-2.6,b+1.16) if not i else ((a+.7 if i%2 else c-.7),b+1.5+i)
        if k==12104 and i:aim=(-3.3,-5.1)
        locate('bunk' if bunk else 'single',1.,2.02,aim)
        n-=2 if bunk else 1
        i+=1
    aim=target('work',.36,b*.47)
    if k==12167:aim=(c-.58,-3)
    for w,h in [(2.32,2.05),(1.8,1.89),(1.55,1.62),(1.31,1.37)]:
        if locate('work',w,h,aim,False,optional=True):break
    else:locate('work',1.16,1.21,aim,False)
    locate('chest',1.49,.51,(-2.3*mirror,-.5),optional=True)
    locate('wardrobe',1.22,.57,(1.2*mirror,b+1.5),optional=True)
    if floor.area>56:locate('desk',1.97,1.37,(-2.86*mirror,-2.56),optional=True)
    return result
